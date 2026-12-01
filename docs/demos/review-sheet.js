(() => {
  const notes = window.reviewNotes;
  if (!notes) return;

  const trigger = document.getElementById("review-trigger");
  const inkControl = '<button type="button" class="review-ink-toggle" aria-label="Design markup" aria-pressed="true"><span aria-hidden="true"></span>Markup</button>';
  const sheet = document.createElement("dialog");
  sheet.id = "review-sheet";
  sheet.setAttribute("aria-labelledby", "review-heading");
  sheet.innerHTML = `
    <div class="review-scrim" aria-hidden="true"></div>
    <section class="review-panel">
      <div class="review-edge" aria-hidden="true"></div>
      <div class="review-lightwell" aria-hidden="true"></div>
      <header class="review-bar">
        <h2 id="review-heading"><span class="review-folder" aria-hidden="true"></span>Design review<span class="review-project"></span></h2>
        <div class="review-tools">${inkControl}<button class="review-close review-x" type="button" aria-label="Close design review" autofocus></button></div>
      </header>
      <div class="review-scroll" tabindex="0" role="region" aria-label="Design changes">
        <div class="review-pages"></div>
      </div>
    </section>`;
  document.body.append(sheet);

  const zoom = document.createElement("dialog");
  zoom.id = "review-zoom";
  zoom.setAttribute("aria-labelledby", "review-zoom-title");
  zoom.innerHTML = `
    <section class="review-zoom-panel">
      <header class="review-zoom-header">
        <h2 id="review-zoom-title"></h2>
        <button type="button" class="review-zoom-close review-x" aria-label="Close full-size screenshot" autofocus></button>
      </header>
      <div class="review-zoom-controls"><div class="review-switch" role="group" aria-label="Screenshot version">
        <button type="button" data-side="before">Before</button>
        <button type="button" data-side="after">After</button>
      </div>${inkControl}</div>
      <figure class="review-zoom-figure">
        <div class="review-zoom-image"></div>
        <span class="review-margin-note"></span>
        <figcaption></figcaption>
      </figure>
    </section>`;
  document.body.append(zoom);

  const panel = sheet.querySelector(".review-panel");
  const pages = sheet.querySelector(".review-pages");
  sheet.querySelector(".review-project").textContent = notes.title;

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

  function markedCrop(crop, eager) {
    const frame = element("span", "review-crop");
    frame.style.setProperty("--crop-width", crop.width + "px");
    frame.style.setProperty("--crop-ratio", crop.width / crop.height);
    const img = document.createElement("img");
    img.loading = eager ? "eager" : "lazy";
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

  let inspected;
  let inspectedButton;
  for (const toggle of document.querySelectorAll(".review-ink-toggle")) {
    toggle.addEventListener("click", () => {
      const visible = toggle.getAttribute("aria-pressed") !== "true";
      document.body.toggleAttribute("data-hide-ink", !visible);
      for (const button of document.querySelectorAll(".review-ink-toggle")) {
        button.setAttribute("aria-pressed", String(visible));
      }
    });
  }
  function showSide(side) {
    const crop = inspected[side];
    const image = zoom.querySelector(".review-zoom-image");
    image.dataset.side = side;
    image.replaceChildren(markedCrop(crop, true));
    zoom.querySelector("figcaption").textContent = crop.caption;
    zoom.querySelector(".review-margin-note").textContent = crop.markup.label;
    for (const option of zoom.querySelectorAll(".review-switch button")) {
      option.setAttribute("aria-pressed", String(option.dataset.side === side));
    }
  }

  for (const option of zoom.querySelectorAll(".review-switch button")) {
    option.addEventListener("click", () => showSide(option.dataset.side));
  }

  function evidence(note, eager) {
    const pair = element("div", "review-pair");
    for (const side of ["before", "after"]) {
      const crop = note[side];
      const label = side === "before" ? "Before" : "After";
      const figure = element("figure", "review-figure");
      const button = element("button", "review-plate");
      button.type = "button";
      button.dataset.side = side;
      button.setAttribute("aria-haspopup", "dialog");
      button.setAttribute("aria-label", `Inspect ${label.toLowerCase()} screenshot for ${note.title}`);
      const bar = element("span", "review-plate-bar", label);
      const magnifier = element("span", "review-magnifier");
      magnifier.setAttribute("aria-hidden", "true");
      bar.append(magnifier);
      const mat = element("span", "review-mat");
      mat.append(markedCrop(crop, eager));
      button.append(bar, mat);
      button.addEventListener("click", () => {
        inspected = note;
        inspectedButton = button;
        zoom.querySelector("h2").textContent = note.title;
        showSide(side);
        zoom.showModal();
      });
      figure.append(button, element("span", "review-margin-note", crop.markup.label), element("figcaption", "review-caption", crop.caption));
      pair.append(figure);
    }
    return pair;
  }

  notes.featured.forEach((note, index) => {
    const feature = element("article", "review-feature");
    feature.dataset.note = note.id;
    const intro = element("header", "review-intro");
    intro.append(
      element("h3", "review-feature-title", note.title),
      element("p", "review-strategy", note.strategy)
    );
    feature.append(intro, evidence(note, index === 0));
    pages.append(feature);
  });

  if (notes.more.length) {
    const more = element("section", "review-more");
    more.append(element("h3", "review-more-title", "More changes"));
    for (const note of notes.more) {
      const detail = document.createElement("details");
      detail.dataset.note = note.id;
      const summary = element("summary", "review-summary", note.title);
      detail.append(summary, element("p", "review-strategy", note.strategy), evidence(note, false));
      more.append(detail);
    }
    pages.append(more);
  }

  for (const folder of document.querySelectorAll(".review-folder")) {
    for (let leaf = 0; leaf < 3; leaf++) folder.append(element("i", "review-leaf"));
  }

  // Keep the reflections on the glass. The screenshots stay in their original plane.
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  for (const surface of document.querySelectorAll(".review-lens, .review-bar, .review-plate")) {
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
        const y = Math.max(0, Math.min(1, (latest.clientY - box.top) / box.height));
        surface.style.setProperty("--light-x", (100 * x).toFixed(1) + "%");
        surface.style.setProperty("--light-y", (100 * y).toFixed(1) + "%");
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
      // Establish the offscreen position before starting the first transition.
      getComputedStyle(panel).transform;
    }
    sheet.toggleAttribute("data-visible", true);
    trigger.toggleAttribute("data-open", true);
  }

  async function closeSheet() {
    if (!sheet.hasAttribute("data-visible")) return;
    const current = ++motion;
    sheet.removeAttribute("data-visible");
    trigger.removeAttribute("data-open");
    const transitions = panel.getAnimations().map(animation => animation.finished);
    await Promise.allSettled(transitions);
    if (motion === current) {
      sheet.close();
      trigger.focus({ preventScroll: true });
    }
  }

  function closeZoom() {
    zoom.close();
    inspectedButton.focus({ preventScroll: true });
  }

  // Native modality makes the background inert. Keep Tab cycling within the
  // current sheet even in browsers that include their own chrome in the loop.
  function containTab(event) {
    if (event.key !== "Tab") return;
    const controls = [...event.currentTarget.querySelectorAll("button, summary, [tabindex='0']")]
      .filter(control => control.checkVisibility());
    const first = controls[0];
    const last = controls[controls.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  }

  for (const [dialog, close] of [[sheet, closeSheet], [zoom, closeZoom]]) {
    dialog.addEventListener("keydown", containTab);
    dialog.addEventListener("cancel", event => {
      event.preventDefault();
      close();
    });
  }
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
