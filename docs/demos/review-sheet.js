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
        <div class="review-zoom-image"><img alt=""></div>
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

  function annotationLayer(surface, getCrops) {
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.classList.add("review-ink-layer");
    svg.setAttribute("aria-hidden", "true");
    surface.append(svg);
    const images = [...surface.querySelectorAll("img")];
    const plates = [...surface.querySelectorAll(".review-plate, .review-zoom-image")];

    function stroke(className, d) {
      const path = document.createElementNS(ns, "path");
      path.classList.add(className);
      path.setAttribute("d", d);
      svg.append(path);
    }

    function draw() {
      const base = surface.getBoundingClientRect();
      const crops = getCrops();
      if (!base.width || !base.height || !crops.every(crop => crop?.markup)) return;
      svg.setAttribute("viewBox", `0 0 ${base.width} ${base.height}`);
      svg.replaceChildren();
      const routes = crops.map((crop, index) => {
        const img = images[index].getBoundingClientRect();
        const left = img.left - base.left, top = img.top - base.top;
        const right = left + img.width, bottom = top + img.height;
        const x = percent => left + img.width * percent / 100;
        const y = percent => top + img.height * percent / 100;
        const mark = crop.markup;
        const [tx, ty, tw, th] = mark.target;
        const l = x(tx), r = x(tx + tw), t = y(ty), b = y(ty + th);
        const ax = x(mark.anchor[0]), ay = y(mark.anchor[1]);
        const clamp = (value, lo, hi) => Math.min(hi, Math.max(lo, value));
        let endX = clamp(ax, l, r), endY = clamp(ay, t, b);
        const nearLeft = ax < (l + r) / 2;
        if (mark.shape === "bracket") {
          const edge = nearLeft ? l - 1 : r + 1;
          const hook = nearLeft ? 1 : -1;
          const len = Math.min(7, (r - l) * .2) * hook;
          stroke("review-ink-mark", `M${edge+len},${t} Q${edge},${t-1.2} ${edge},${t+1} Q${edge-hook},${(t+b)/2} ${edge},${b} l${len},-.6`);
          endX = edge;
        } else if (mark.shape === "oval") {
          const cx = (l + r) / 2, cy = (t + b) / 2;
          const rx = (r - l) / 2 + 2, ry = (b - t) / 2 + 1;
          const angle = Math.atan2((ay - cy) / ry, (ax - cx) / rx);
          endX = cx + Math.cos(angle) * rx;
          endY = cy + Math.sin(angle) * ry;
          stroke("review-ink-mark", `M${cx+rx*.22},${cy-ry} C${cx+rx*1.25},${cy-ry*.94} ${cx+rx*1.18},${cy+ry*.7} ${cx+rx*.17},${cy+ry} S${cx-rx*1.28},${cy+ry*.47} ${cx-rx},${cy-ry*.2} S${cx-rx*.28},${cy-ry*1.12} ${cx+rx*.33},${cy-ry*.95}`);
        } else {
          underline(l, r, b);
          endY = b + 1;
        }
        function underline(start, stop, baseline) {
          stroke("review-ink-mark", `M${start},${baseline+1} Q${(start+stop)/2},${baseline+2.6} ${stop},${baseline+.5}`);
        }
        if (mark.echo) {
          const [ex, ey, ew, eh] = mark.echo;
          underline(x(ex), x(ex + ew), y(ey + eh));
        }

        // Go through the nearest free margin, so the long part of the leader
        // travels around the evidence. Only its short pen tip enters the UI.
        const exits = [[left, ay], [right, ay], [ax, top], [ax, bottom]];
        const [exitX, exitY] = exits.reduce((nearest, cur) =>
          Math.hypot(cur[0]-ax, cur[1]-ay) < Math.hypot(nearest[0]-ax, nearest[1]-ay) ? cur : nearest
        );
        const shoulderX = ax - (endY - ay) * .13;
        const shoulderY = ay + (endX - ax) * .13;
        const angle = Math.atan2(endY - shoulderY, endX - shoulderX);
        const tip = Math.max(2, Math.min(5.5, Math.hypot(endX - ax, endY - ay) * .24));
        const barb = a => [endX-tip*Math.cos(a), endY-tip*Math.sin(a)].join(",");
        stroke("review-ink-arrow", `M${exitX},${exitY} Q${ax},${ay} ${shoulderX},${shoulderY} T${endX},${endY} M${barb(angle-.5)} L${endX},${endY} ${barb(angle+.5)}`);

        const plate = plates[index].getBoundingClientRect();
        const header = plates[index].querySelector(".review-plate-bar");
        const upperLimit = (header?.getBoundingClientRect().bottom ?? plate.top) - base.top;
        const plateBottom = plate.bottom - base.top;
        const upper = top - Math.max(2, Math.min(30, (top - upperLimit) * .52));
        const lower = bottom + Math.max(2, Math.min(30, (plateBottom - bottom) * .52));
        const gutterX = index ? plate.left - base.left - 1 : plate.right - base.left + 1;
        const edge = [exitX, exitY];
        const curves = [];
        if (crops.length === 1) {
          const noteY = surface.hasAttribute("data-note-above") ? plate.top - base.top + 1 : plateBottom - 1;
          const lane = exitX === left ? left - 3 : exitX === right ? right + 3 : exitX;
          curves.push([edge, [lane, exitY], [lane, noteY], [exitX, noteY]]);
        } else if ((index === 0 && exitX === right) || (index === 1 && exitX === left)) {
          curves.push([edge, [exitX, exitY], [gutterX, exitY + 1], [gutterX, exitY]]);
        } else {
          const above = exitY === top || (exitY !== bottom && ay < (top + bottom) / 2);
          const band = above ? upper : lower;
          let start = edge;
          if (exitX === left || exitX === right) {
            const lane = exitX === left ? left - 4 : right + 4;
            start = [exitX, band];
            curves.push([edge, [lane, exitY], [lane, band], start]);
          }
          const direction = gutterX > exitX ? 1 : -1;
          curves.push([start, [exitX + direction * 3, band], [(exitX + gutterX) / 2, band], [gutterX, band]]);
        }
        return curves;
      });
      const curves = routes[0];
      if (routes.length === 2) {
        const a = curves.at(-1)[3], b = routes[1].at(-1)[3];
        const middle = (a[0] + b[0]) / 2;
        curves.push([a, [middle, a[1]], [middle, b[1]], b]);
        for (const segment of routes[1].reverse()) curves.push(segment.reverse());
      }
      let bridge = "M" + curves[0][0].join(",");
      for (const [, a, b, end] of curves) bridge += ` C${a} ${b} ${end}`;
      stroke("review-ink-bridge", bridge);
    }

    const observer = new ResizeObserver(draw);
    for (const node of [surface, ...images, ...plates]) observer.observe(node);
    return draw;
  }

  let inspected;
  let inspectedSide;
  let inspectedButton;
  const zoomFigure = zoom.querySelector(".review-zoom-figure");
  const redrawZoom = annotationLayer(zoomFigure, () => [inspected?.[inspectedSide]]);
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
    inspectedSide = side;
    const crop = inspected[side];
    setImage(zoom.querySelector("img"), crop);
    zoom.querySelector("figcaption").textContent = crop.caption;
    zoom.querySelector(".review-margin-note").textContent = crop.markup.label;
    zoomFigure.toggleAttribute("data-note-above", crop.markup.anchor[1] < 50);
    zoomFigure.toggleAttribute("data-note-right", crop.markup.anchor[0] > 50);
    redrawZoom();
    zoom.querySelector(".review-zoom-image").dataset.side = side;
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
      const img = document.createElement("img");
      img.loading = eager ? "eager" : "lazy";
      setImage(img, crop);
      mat.append(img);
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
    annotationLayer(pair, () => [note.before, note.after]);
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
