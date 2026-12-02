(() => {
  const notes = window.reviewNotes;
  if (!notes) return;
  const changes = [...notes.featured, ...notes.more];
  if (!changes.length) return;

  const trigger = document.getElementById("review-trigger");
  const inkControl = '<button type="button" class="review-ink-toggle" aria-label="Design markup" aria-pressed="true"><svg aria-hidden="true" viewBox="0 0 16 16"><path d="m3.1 10.3 6.9-7 2.1 2.1-7 7-2.8.7zM8.8 4.6l2 2M8 13h5"/></svg>Markup</button>';
  const sheet = document.createElement("dialog");
  sheet.id = "review-sheet";
  sheet.setAttribute("aria-labelledby", "review-heading");
  sheet.innerHTML = `
    <div class="review-scrim" aria-hidden="true"></div>
    <section class="review-panel">
      <header class="review-bar">
        <h2 id="review-heading" tabindex="-1" autofocus><span class="review-symbol" aria-hidden="true"></span>Design review<span class="review-project"></span></h2>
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
            <span class="review-indicator" aria-hidden="true"></span>
            <h3 class="review-nav-heading">Changes</h3>
            <div class="review-featured-rows"></div>
            <div class="review-other-rows"></div>
          </div>
        </nav>
        <div class="review-reader">
          <div class="review-scroll" tabindex="0" role="region" aria-label="Change details">
            <article id="review-detail" class="review-feature" aria-labelledby="review-feature-title">
              <header class="review-intro">
                <div class="review-intro-copy">
                  <h3 id="review-feature-title" class="review-feature-title" aria-live="polite" aria-atomic="true"></h3>
                  <p class="review-strategy"></p>
                </div>
              </header>
              <div class="review-pair"></div>
            </article>
          </div>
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
        <div class="review-zoom-stage">
          <div class="review-zoom-image" tabindex="0" role="region" aria-label="Screenshot"></div>
        </div>
        <figcaption class="review-zoom-caption"><span></span></figcaption>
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

  function sizeCrop(frame, crop) {
    frame.style.setProperty("--crop-width", crop.width + "px");
    frame.style.setProperty("--crop-ratio", crop.width / crop.height);
  }

  function markedCrop(crop) {
    const frame = element("span", "review-crop");
    sizeCrop(frame, crop);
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
  const indicator = list.querySelector(".review-indicator");
  const readerFrame = sheet.querySelector(".review-reader");
  const reader = sheet.querySelector(".review-scroll");
  const compact = matchMedia("(max-width: 860px)");
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const feature = sheet.querySelector(".review-feature");
  const featureIntro = feature.querySelector(".review-intro");
  const featureTitle = featureIntro.querySelector("h3");
  const featureStrategy = featureIntro.querySelector(".review-strategy");
  const pair = feature.querySelector(".review-pair");
  const zoomPanel = zoom.querySelector(".review-zoom-panel");
  const zoomSwitch = zoom.querySelector(".review-switch");
  const zoomStage = zoom.querySelector(".review-zoom-stage");
  const zoomImage = zoom.querySelector(".review-zoom-image");
  const zoomCaption = zoom.querySelector(".review-zoom-caption");
  const actualSize = zoom.querySelector(".review-actual");
  const toggles = [sheet, zoom].map(dialog => dialog.querySelector(".review-ink-toggle"));
  const sides = ["before", "after"];
  const preparedPairs = new Map();
  let selected = -1;
  let inspectedButton;
  let leaving;
  let zoomFlight;
  const ease = "cubic-bezier(.24,.74,.25,1)";

  function introCopy(note) {
    const copy = element("div", "review-intro-copy");
    copy.append(element("div", "review-feature-title", note.title),
      element("p", "review-strategy", note.strategy));
    return copy;
  }

  for (const note of changes) {
    const copy = introCopy(note);
    copy.classList.add("review-measure");
    copy.setAttribute("aria-hidden", "true");
    featureIntro.append(copy);
  }

  function zoomOrigin() {
    const from = inspectedButton.querySelector(".review-crop").getBoundingClientRect();
    const to = zoomImage.querySelector(".review-crop").getBoundingClientRect();
    const box = zoomPanel.getBoundingClientRect();
    const scale = from.width / to.width;
    const x = from.x - box.x - (to.x - box.x) * scale;
    const y = from.y - box.y - (to.y - box.y) * scale;
    return `translate(${x}px, ${y}px) scale(${scale})`;
  }

  sheet.querySelector(".review-project").textContent = notes.title;

  for (const toggle of toggles) {
    toggle.addEventListener("click", () => {
      const visible = toggle.getAttribute("aria-pressed") !== "true";
      document.body.toggleAttribute("data-hide-ink", !visible);
      for (const button of toggles) button.setAttribute("aria-pressed", String(visible));
    });
  }

  function showSide(side) {
    if (zoom.hasAttribute("data-closing") || (zoom.open && zoomImage.dataset.side === side)) return;
    const crop = changes[selected][side];
    const frame = markedCrop(crop);
    zoomImage.dataset.side = side;
    zoomSwitch.dataset.side = side;
    zoomImage.replaceChildren(frame);
    if (zoom.open && !still.matches) {
      frame.animate([
        { opacity: .85, transform: side === "after" ? "translateX(32px)" : "translateX(-32px)" },
        { opacity: 1, transform: "translateX(0)" }
      ], { duration: 315, easing: ease });
    }
    zoomImage.scrollTo(0, 0);
    zoomCaption.firstElementChild.textContent = crop.caption;
    for (const option of zoomSwitch.querySelectorAll("button")) {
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

  function sizeZoom(note) {
    zoomStage.replaceChildren(zoomImage);
    zoomCaption.replaceChildren(zoomCaption.firstElementChild);
    for (const side of sides) {
      const crop = note[side];
      const size = element("span", "review-zoom-size review-measure");
      const caption = element("span", "review-measure", crop.caption);
      size.setAttribute("aria-hidden", "true");
      caption.setAttribute("aria-hidden", "true");
      sizeCrop(size, crop);
      zoomStage.append(size);
      zoomCaption.append(caption);
    }
  }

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
      sizeZoom(note);
      showSide(side);
      zoomPanel.style.setProperty("--zoom-width", widest + "px");
      zoom.showModal();
      if (!still.matches) {
        zoomFlight = zoomPanel.animate([
          { transform: zoomOrigin(), opacity: .12 }, { transform: "none", opacity: 1 }
        ], { duration: 290, easing: ease });
      }
    });
    figure.append(button, element("figcaption", "review-margin-note", crop.markup.label));
    return figure;
  }

  function evidenceFor(note) {
    if (!preparedPairs.has(note)) {
      preparedPairs.set(note, sides.map(side => evidence(note, side)));
    }
    return preparedPairs.get(note);
  }

  const rows = changes.map((note, index) => {
    const label = note.navLabel || note.title;
    const row = element("button", "review-change");
    row.type = "button";
    row.setAttribute("aria-controls", "review-detail");
    const featured = index < notes.featured.length;
    row.append(element("span", "review-row-label", label));
    list.querySelector(featured ? ".review-featured-rows" : ".review-other-rows").append(row);
    row.addEventListener("click", () => {
      selectChange(index);
      if (compact.matches) closeChooser(true);
    });
    return row;
  });

  function positionIndicator(animate) {
    const row = rows[selected];
    if (!row?.offsetWidth || list.inert) return;
    const start = getComputedStyle(indicator).transform;
    const end = `translateY(${row.offsetTop}px)`;
    indicator.getAnimations().forEach(animation => animation.cancel());
    indicator.style.height = row.offsetHeight + "px";
    indicator.style.transform = end;
    if (animate && !still.matches) indicator.animate([{ transform: start }, { transform: end }], { duration: 300, easing: ease });
  }

  function leaveNote(direction) {
    leaving?.remove();
    const old = element("div", "review-feature review-leaving");
    old.inert = true;
    old.setAttribute("aria-hidden", "true");
    old.style.top = -reader.scrollTop + "px";
    old.style.width = feature.getBoundingClientRect().width + "px";
    const intro = element("header", "review-intro");
    intro.style.minHeight = featureIntro.getBoundingClientRect().height + "px";
    intro.append(introCopy(changes[selected]));
    const evidence = element("div", "review-pair");
    evidence.append(...pair.children);
    old.append(intro, evidence);
    readerFrame.append(old);
    leaving = old;
    const style = getComputedStyle(feature);
    const offset = style.transform === "none" ? 0 : new DOMMatrixReadOnly(style.transform).m42;
    const exit = old.animate([
      { opacity: style.opacity, transform: `translateY(${offset}px)` },
      { opacity: 0, transform: `translateY(${offset - direction * 10}px)` }
    ], { duration: 185, easing: "ease-out", fill: "forwards" });
    exit.onfinish = () => {
      old.remove();
      if (leaving === old) leaving = null;
    };
  }

  function selectChange(index) {
    const note = changes[index];
    if (!note || index === selected) return;
    const animate = sheet.hasAttribute("data-visible") && !still.matches;
    const direction = Math.sign(index - selected);
    if (animate) leaveNote(direction);
    feature.getAnimations().forEach(animation => animation.cancel());
    selected = index;
    positionIndicator(animate);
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
    featureTitle.textContent = note.title;
    featureStrategy.textContent = note.strategy;
    pair.replaceChildren(...evidenceFor(note));
    reader.scrollTop = 0;
    if (animate) {
      feature.animate([
        { opacity: .15, transform: `translateY(${direction * 14}px)` },
        { opacity: 1, transform: "translateY(0)" }
      ], { duration: 315, easing: ease });
    }
  }

  function closeChooser(restoreFocus) {
    chooser.setAttribute("aria-expanded", "false");
    navigation.removeAttribute("data-expanded");
    list.inert = compact.matches;
    if (restoreFocus) chooser.focus({ preventScroll: true });
  }

  function openChooser() {
    navigation.setAttribute("data-expanded", "");
    list.inert = false;
    positionIndicator(false);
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
  window.addEventListener("resize", () => positionIndicator(false));
  still.addEventListener("change", () => {
    if (!still.matches) return;
    zoomFlight?.cancel();
    leaving?.remove();
    leaving = null;
    for (const view of [feature, indicator, zoomImage.firstElementChild]) {
      view?.getAnimations().forEach(animation => animation.cancel());
    }
  });
  compact.addEventListener("change", () => {
    const hadFocus = navigation.contains(document.activeElement);
    closeChooser(false);
    positionIndicator(false);
    if (hadFocus) (compact.matches ? chooser : rows[selected]).focus({ preventScroll: true });
  });
  selectChange(0);

  closeChooser(false);

  let motion = 0;
  function openSheet() {
    motion++;
    if (!sheet.open) {
      sheet.showModal();
      changes.forEach(evidenceFor);
      positionIndicator(false);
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

  async function closeZoom() {
    if (!zoom.open || zoom.hasAttribute("data-closing")) return;
    zoom.setAttribute("data-closing", "");
    if (!still.matches) {
      const style = getComputedStyle(zoomPanel);
      const start = { transform: style.transform, opacity: style.opacity };
      zoomFlight?.cancel();
      zoomFlight = zoomPanel.animate([start, { transform: zoomOrigin(), opacity: 0 }], { duration: 200, easing: "ease-in" });
      await Promise.allSettled([zoomFlight.finished]);
    }
    zoom.close();
    zoom.removeAttribute("data-closing");
    inspectedButton?.focus({ preventScroll: true });
  }

  function containTab(event) {
    if (event.key !== "Tab") return;
    const controls = [...event.currentTarget.querySelectorAll("button, [tabindex='0']")]
      .filter(control => !control.disabled && control.tabIndex >= 0 && !control.closest("[inert]") && control.getClientRects().length);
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
