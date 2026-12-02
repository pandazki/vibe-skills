(() => {
  const notes = window.reviewNotes;
  if (!notes) return;
  const changes = [...notes.featured, ...notes.more];
  if (!changes.length) return;

  const trigger = document.getElementById("review-trigger");
  const inkControl = '<button type="button" class="review-ink-toggle" aria-label="Design markup" aria-pressed="true"><span aria-hidden="true"></span>Markup</button>';
  const sheet = document.createElement("dialog");
  sheet.id = "review-sheet";
  sheet.setAttribute("aria-labelledby", "review-heading");
  sheet.innerHTML = `
    <div class="review-scrim" aria-hidden="true"></div>
    <section class="review-panel">
      <div class="review-edge" aria-hidden="true"></div>
      <header class="review-bar">
        <h2 id="review-heading" tabindex="-1" autofocus><span class="review-folder" aria-hidden="true"></span>Design review<span class="review-project"></span></h2>
        <div class="review-tools">${inkControl}<button class="review-close review-x" type="button" aria-label="Close design review"></button></div>
      </header>
      <div class="review-workspace">
        <nav class="review-navigation" aria-label="Design changes">
          <div class="review-mobile-nav">
            <button type="button" class="review-chooser" aria-expanded="false" aria-controls="review-change-list">
              <span class="review-chooser-label">Changes</span><span class="review-current-label"></span>
            </button>
            <div class="review-steps">
              <button type="button" class="review-step review-previous" aria-label="Previous change" title="Previous change"></button>
              <button type="button" class="review-step review-next" aria-label="Next change" title="Next change"></button>
            </div>
          </div>
          <div class="review-change-list" id="review-change-list">
            <h3 class="review-nav-heading">Changes</h3>
            <div class="review-featured-rows"></div>
            <div class="review-other-rows"></div>
          </div>
        </nav>
        <div class="review-scroll">
          <article id="review-detail" class="review-feature" aria-labelledby="review-feature-title">
            <header class="review-intro">
              <h3 id="review-feature-title" class="review-feature-title" aria-live="polite" aria-atomic="true"></h3>
              <p class="review-strategy"></p>
            </header>
            <div class="review-pair"></div>
          </article>
        </div>
      </div>
    </section>`;
  document.body.append(sheet);

  const zoom = document.createElement("dialog");
  zoom.id = "review-zoom";
  zoom.setAttribute("aria-labelledby", "review-zoom-title");
  zoom.innerHTML = `
    <section class="review-zoom-panel">
      <header class="review-zoom-header">
        <h2 id="review-zoom-title" tabindex="-1" autofocus></h2>
        <button type="button" class="review-zoom-close review-x" aria-label="Close full-size screenshot"></button>
      </header>
      <div class="review-zoom-controls">
        <div class="review-switch" role="group" aria-label="Screenshot version">
          <button type="button" data-side="before">Before</button>
          <button type="button" data-side="after">After</button>
        </div>
        <div class="review-tools">
          <button type="button" class="review-actual" aria-label="Actual size" aria-pressed="false" title="View at original size">100%</button>
          ${inkControl}
        </div>
      </div>
      <figure class="review-zoom-figure">
        <div class="review-zoom-image" tabindex="0" role="region" aria-label="Screenshot"></div>
        <figcaption></figcaption>
      </figure>
    </section>`;
  document.body.append(zoom);

  function element(tag, className, content) {
    const node = document.createElement(tag);
    node.className = className;
    if (content) node.textContent = content;
    return node;
  }

  function setImage(img, crop) {
    img.alt = crop.alt;
    img.width = crop.width;
    img.height = crop.height;
    img.src = crop.src;
  }

  function markedCrop(crop) {
    const frame = element("span", "review-crop");
    frame.style.setProperty("--crop-width", crop.width + "px");
    frame.style.setProperty("--crop-ratio", crop.width / crop.height);
    const img = document.createElement("img");
    setImage(img, crop);
    const ns = "http://www.w3.org/2000/svg";
    const ink = document.createElementNS(ns, "svg");
    ink.classList.add("review-ink-layer");
    if (crop.markup.onDark) ink.classList.add("on-dark");
    ink.setAttribute("aria-hidden", "true");
    ink.setAttribute("viewBox", `0 0 ${crop.width} ${crop.height}`);
    for (const stroke of crop.markup.strokes) {
      const x1 = stroke.from[0] * crop.width / 100;
      const y1 = stroke.from[1] * crop.height / 100;
      const x2 = stroke.to[0] * crop.width / 100;
      const y2 = stroke.to[1] * crop.height / 100;
      let d = `M ${x1} ${y1}`;
      if (stroke.kind === "arrow") {
        const angle = Math.atan2(y2 - y1, x2 - x1);
        const nib = Math.min(14, Math.hypot(x2 - x1, y2 - y1) * .3);
        const wing = a => `${x2 - nib * Math.cos(a)} ${y2 - nib * Math.sin(a)}`;
        d += ` L ${x2} ${y2} M ${wing(angle - .52)} L ${x2} ${y2} ${wing(angle + .52)}`;
      } else {
        const midX = (x1 + x2) / 2;
        const midY = (y1 + y2) / 2 + Math.min(3, Math.abs(x2 - x1) * .025);
        d += ` Q ${midX} ${midY} ${x2} ${y2}`;
      }
      const path = document.createElementNS(ns, "path");
      path.classList.add("review-ink-mark");
      path.setAttribute("d", d);
      ink.append(path);
    }
    frame.append(img, ink);
    return frame;
  }

  const panel = sheet.querySelector(".review-panel");
  const navigation = sheet.querySelector(".review-navigation");
  const chooser = navigation.querySelector(".review-chooser");
  const previous = navigation.querySelector(".review-previous");
  const next = navigation.querySelector(".review-next");
  const list = navigation.querySelector(".review-change-list");
  const compact = matchMedia("(max-width: 860px)");
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const feature = sheet.querySelector(".review-feature");
  const pair = feature.querySelector(".review-pair");
  const zoomImage = zoom.querySelector(".review-zoom-image");
  const actualSize = zoom.querySelector(".review-actual");
  const toggles = [sheet, zoom].map(dialog => dialog.querySelector(".review-ink-toggle"));
  const sides = ["before", "after"];
  let selected = -1;
  let panelResize;
  let inspectedButton;

  sheet.querySelector(".review-project").textContent = notes.title;

  for (const toggle of toggles) {
    toggle.addEventListener("click", () => {
      const visible = toggle.getAttribute("aria-pressed") !== "true";
      document.body.toggleAttribute("data-hide-ink", !visible);
      for (const button of toggles) button.setAttribute("aria-pressed", String(visible));
    });
  }

  function showSide(side) {
    const crop = changes[selected][side];
    zoomImage.dataset.side = side;
    zoomImage.replaceChildren(markedCrop(crop));
    zoomImage.scrollTo(0, 0);
    zoom.querySelector("figcaption").textContent = crop.caption;
    for (const option of zoom.querySelectorAll(".review-switch button")) {
      option.setAttribute("aria-pressed", String(option.dataset.side === side));
    }
  }

  for (const option of zoom.querySelectorAll(".review-switch button")) {
    option.addEventListener("click", () => showSide(option.dataset.side));
  }

  actualSize.addEventListener("click", () => {
    const actual = zoomImage.toggleAttribute("data-actual");
    actualSize.setAttribute("aria-pressed", String(actual));
    zoomImage.scrollTo(0, 0);
  });

  function evidence(note, side) {
    const crop = note[side];
    const label = side === "before" ? "Before" : "After";
    const figure = element("figure", "review-figure");
    const button = element("button", "review-plate");
    button.type = "button";
    button.dataset.side = side;
    button.setAttribute("aria-haspopup", "dialog");
    button.setAttribute("aria-label", `Inspect ${side} screenshot for ${note.title}`);
    const bar = element("span", "review-plate-bar", label);
    const expand = element("span", "review-expand");
    expand.setAttribute("aria-hidden", "true");
    bar.append(expand);

    const frame = markedCrop(crop);
    const widest = Math.max(note.before.width, note.after.width);
    frame.style.setProperty("--pair-width", `${100 * crop.width / widest}%`);
    button.append(bar, frame);
    button.addEventListener("click", () => {
      inspectedButton = button;
      zoom.querySelector("h2").textContent = note.title;
      zoomImage.removeAttribute("data-actual");
      actualSize.setAttribute("aria-pressed", "false");
      showSide(side);
      zoom.showModal();
    });
    figure.append(button, element("figcaption", "review-margin-note", crop.markup.label));
    return figure;
  }

  const rows = changes.map((note, index) => {
    const label = note.navLabel || note.title;
    const row = element("button", "review-change");
    row.type = "button";
    row.setAttribute("aria-controls", "review-detail");
    const featured = index < notes.featured.length;
    if (featured) {
      const thumb = document.createElement("img");
      thumb.src = note.after.src;
      thumb.alt = "";
      thumb.className = "review-thumb";
      row.append(thumb);
    }
    row.append(element("span", "review-row-label", label));
    list.querySelector(featured ? ".review-featured-rows" : ".review-other-rows").append(row);
    row.addEventListener("click", () => {
      selectChange(index);
      if (compact.matches) closeChooser(true);
    });
    return row;
  });

  function selectChange(index) {
    const note = changes[index];
    if (!note || index === selected) return;
    const animateHeight = sheet.hasAttribute("data-visible") && !compact.matches && !still.matches;
    const startHeight = animateHeight ? panel.offsetHeight : 0;
    panelResize?.cancel();
    selected = index;
    const label = note.navLabel || note.title;
    rows.forEach((row, position) => {
      row.tabIndex = position === selected ? 0 : -1;
      if (position === selected) row.setAttribute("aria-current", "true");
      else row.removeAttribute("aria-current");
    });
    chooser.setAttribute("aria-label", `Choose change: ${label}`);
    chooser.querySelector(".review-current-label").textContent = label;
    previous.disabled = index === 0;
    next.disabled = index === changes.length - 1;
    feature.dataset.note = note.id;
    feature.querySelector("h3").textContent = note.title;
    feature.querySelector(".review-strategy").textContent = note.strategy;
    pair.replaceChildren(...sides.map(side => evidence(note, side)));
    sheet.querySelector(".review-scroll").scrollTop = 0;
    if (animateHeight) {
      const endHeight = panel.offsetHeight;
      if (startHeight !== endHeight) {
        panelResize = panel.animate(
          [{ height: startHeight + "px" }, { height: endHeight + "px" }],
          { duration: 185, easing: "cubic-bezier(.22, .7, .24, 1)" }
        );
      }
    }
  }

  function closeChooser(restoreFocus) {
    chooser.setAttribute("aria-expanded", "false");
    navigation.removeAttribute("data-expanded");
    if (restoreFocus) chooser.focus({ preventScroll: true });
  }

  function openChooser() {
    navigation.setAttribute("data-expanded", "");
    chooser.setAttribute("aria-expanded", "true");
    rows[selected].focus({ preventScroll: true });
    rows[selected].scrollIntoView({ block: "nearest" });
  }

  chooser.addEventListener("click", () => {
    if (navigation.hasAttribute("data-expanded")) closeChooser(true);
    else openChooser();
  });

  chooser.addEventListener("keydown", event => {
    if (event.key === "ArrowDown") {
      event.preventDefault();
      openChooser();
    }
  });

  list.addEventListener("keydown", event => {
    const index = rows.indexOf(event.target);
    if (index < 0) return;
    const destination = {
      ArrowDown: Math.min(index + 1, rows.length - 1),
      ArrowUp: Math.max(index - 1, 0),
      Home: 0,
      End: rows.length - 1
    }[event.key];
    if (destination === undefined) return;
    event.preventDefault();
    if (!compact.matches) selectChange(destination);
    rows[destination].focus();
  });

  for (const [button, offset] of [[previous, -1], [next, 1]]) {
    button.addEventListener("click", () => {
      closeChooser(false);
      selectChange(selected + offset);
      if (button.disabled) chooser.focus({ preventScroll: true });
    });
  }

  sheet.addEventListener("pointerdown", event => {
    if (navigation.hasAttribute("data-expanded") && !navigation.contains(event.target)) closeChooser(false);
  });
  navigation.addEventListener("focusout", event => {
    if (navigation.hasAttribute("data-expanded") && !navigation.contains(event.relatedTarget)) closeChooser(false);
  });
  window.addEventListener("resize", () => panelResize?.cancel());
  still.addEventListener("change", () => panelResize?.cancel());
  compact.addEventListener("change", () => {
    const hadFocus = navigation.contains(document.activeElement);
    closeChooser(false);
    if (hadFocus) (compact.matches ? chooser : rows[selected]).focus({ preventScroll: true });
  });
  selectChange(0);

  for (const folder of document.querySelectorAll(".review-folder")) {
    for (let leaf = 0; leaf < 3; leaf++) folder.append(element("i", "review-leaf"));
  }

  // Keep the reflections on the glass. The screenshots stay in their original plane.
  for (const surface of document.querySelectorAll(".review-lens, .review-bar")) {
    let frame = 0;
    let latest;
    surface.addEventListener("pointermove", event => {
      if (event.pointerType === "touch" || still.matches) return;
      latest = event;
      if (frame) return;
      frame = requestAnimationFrame(() => {
        frame = 0;
        const box = surface.getBoundingClientRect();
        const x = Math.max(0, Math.min(1, (latest.clientX - box.left) / box.width));
        surface.style.setProperty("--light-x", (100 * x).toFixed(1) + "%");
        surface.style.setProperty("--tip", (6 * x - 3).toFixed(2) + "deg");
        surface.toggleAttribute("data-lit", true);
      });
    });
    function releaseLight() {
      cancelAnimationFrame(frame);
      frame = 0;
      surface.removeAttribute("data-lit");
      surface.style.removeProperty("--tip");
    }
    surface.addEventListener("pointerleave", releaseLight);
    surface.addEventListener("pointercancel", releaseLight);
  }

  let motion = 0;
  function openSheet() {
    motion++;
    if (!sheet.open) {
      sheet.showModal();
      getComputedStyle(panel).transform;
    }
    sheet.setAttribute("data-visible", "");
    trigger.setAttribute("data-open", "");
  }

  async function closeSheet() {
    if (!sheet.hasAttribute("data-visible")) return;
    const current = ++motion;
    closeChooser(false);
    sheet.removeAttribute("data-visible");
    trigger.removeAttribute("data-open");
    await Promise.allSettled(panel.getAnimations().map(animation => animation.finished));
    if (motion === current && sheet.open) {
      sheet.close();
      trigger.focus({ preventScroll: true });
    }
  }

  function closeZoom() {
    if (!zoom.open) return;
    zoom.close();
    inspectedButton?.focus({ preventScroll: true });
  }

  function containTab(event) {
    if (event.key !== "Tab") return;
    const controls = [...event.currentTarget.querySelectorAll("button, [tabindex='0']")]
      .filter(control => !control.disabled && control.tabIndex >= 0 && control.getClientRects().length);
    const first = controls[0];
    const last = controls[controls.length - 1];
    if (event.shiftKey && (document.activeElement === first || document.activeElement.hasAttribute("autofocus"))) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  }

  sheet.addEventListener("keydown", containTab);
  zoom.addEventListener("keydown", containTab);
  sheet.addEventListener("cancel", event => {
    event.preventDefault();
    if (navigation.hasAttribute("data-expanded")) closeChooser(true);
    else closeSheet();
  });
  zoom.addEventListener("cancel", event => {
    event.preventDefault();
    closeZoom();
  });
  sheet.querySelector(".review-close").addEventListener("click", closeSheet);
  sheet.querySelector(".review-scrim").addEventListener("click", closeSheet);
  zoom.querySelector(".review-zoom-close").addEventListener("click", closeZoom);
  zoom.addEventListener("click", event => {
    if (event.target === zoom) closeZoom();
  });
  trigger.addEventListener("click", openSheet);
  trigger.hidden = false;
  if (new URLSearchParams(location.search).get("review") === "1") {
    requestAnimationFrame(openSheet);
  }
})();
