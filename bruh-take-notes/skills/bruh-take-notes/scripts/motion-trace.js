// Pass to page.evaluate, then operate the real control while frames are sampled.
async ({ layer, signal = "opacity", duration = 700 }) => {
  const start = performance.now();
  const samples = [];
  let target;
  while (performance.now() - start < duration) {
    const elements = document.querySelectorAll(layer);
    if (!target && elements.length === 1 && elements[0].getClientRects().length) target = elements[0];
    if (target?.isConnected && target.getClientRects().length) {
      const { x, y } = target.getBoundingClientRect();
      const value = signal.startsWith("aria-")
        ? target.getAttribute(signal)
        : getComputedStyle(target).getPropertyValue(signal).trim();
      samples.push([performance.now() - start, x, y, value || null]);
    }
    await new Promise(requestAnimationFrame);
  }
  return { layer, signal, samples };
}
