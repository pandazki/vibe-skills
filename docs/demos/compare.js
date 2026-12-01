const modeNames = ["before", "compare", "after"];
const root = document.documentElement;

function readMode() {
  const hash = location.hash.slice(1);
  return modeNames.includes(hash) ? hash : "compare";
}

// Set the requested mode before the parser inserts either frame.
root.dataset.mode = readMode();

document.addEventListener("DOMContentLoaded", () => {
  const viewport = document.querySelector(".compare-viewport");
  const handle = document.querySelector(".wipe-handle");
  const modes = [...document.querySelectorAll("[data-version]")];
  const frames = [document.getElementById("before-app"), document.getElementById("after-app")];
  let split = 50;
  let drag;

  function setSplit(value) {
    split = Math.min(100, Math.max(0, value));
    viewport.style.setProperty("--split", `${split}%`);

    const before = Math.round(split);
    if (Number(handle.getAttribute("aria-valuenow")) !== before) {
      handle.setAttribute("aria-valuenow", before);
      handle.setAttribute("aria-valuetext", `${before}% Before, ${100 - before}% After`);
    }
  }

  function stopDrag() {
    if (!drag) return;
    const { pointerId } = drag;
    drag = undefined;
    if (handle.hasPointerCapture(pointerId)) handle.releasePointerCapture(pointerId);
    handle.classList.remove("is-dragging");
  }

  function showMode() {
    const mode = readMode();
    const focused = document.activeElement;
    const selected = modes.find(link => link.dataset.version === mode);

    if (mode !== "compare") stopDrag();
    root.dataset.mode = mode;
    for (const link of modes) {
      if (link === selected) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }

    for (const frame of frames) {
      const active = frame.id === `${mode}-app`;
      if (!active && focused === frame) selected.focus({ preventScroll: true });
      frame.inert = !active;
      if (active) {
        frame.removeAttribute("tabindex");
        frame.removeAttribute("aria-hidden");
      } else {
        frame.tabIndex = -1;
        frame.setAttribute("aria-hidden", "true");
      }
    }

    if (mode !== "compare" && focused === handle) selected.focus({ preventScroll: true });
  }

  handle.addEventListener("pointerdown", event => {
    if (drag || !event.isPrimary || event.button !== 0) return;
    const { left, width } = viewport.getBoundingClientRect();
    const offset = event.clientX - (left + width * split / 100);
    drag = { pointerId: event.pointerId, offset };
    handle.setPointerCapture(event.pointerId);
    handle.focus({ preventScroll: true });
    handle.classList.add("is-dragging");
    event.preventDefault();
  });

  function moveDrag(event) {
    if (event.pointerId !== drag?.pointerId) return;
    const { left, width } = viewport.getBoundingClientRect();
    if (width > 0) setSplit((event.clientX - left - drag.offset) / width * 100);
  }

  handle.addEventListener("pointermove", moveDrag);
  handle.addEventListener("pointerup", event => {
    if (event.pointerId !== drag?.pointerId) return;
    moveDrag(event);
    stopDrag();
  });
  handle.addEventListener("lostpointercapture", event => {
    if (event.pointerId === drag?.pointerId) stopDrag();
  });

  handle.addEventListener("keydown", event => {
    const step = event.shiftKey ? 10 : 1;
    switch (event.key) {
      case "ArrowLeft":
      case "ArrowDown":
        setSplit(split - step);
        break;
      case "ArrowRight":
      case "ArrowUp":
        setSplit(split + step);
        break;
      case "Home":
        setSplit(0);
        break;
      case "End":
        setSplit(100);
        break;
      default:
        return;
    }
    event.preventDefault();
  });

  window.addEventListener("hashchange", showMode);
  showMode();
});
