(() => {
  const zoom = document.createElement("dialog");
  zoom.className = "walk-dialog";
  zoom.innerHTML = '<div><span></span><button type="button">×</button></div>';
  zoom.querySelector("button").ariaLabel = document.documentElement.lang.startsWith("zh") ? "关闭实拍" : "Close screenshot";
  zoom.addEventListener("click", e => {
    if (e.target === zoom || e.target.closest("button")) zoom.close();
  });
  zoom.addEventListener("close", () => zoom.querySelector("img")?.remove());
  document.body.append(zoom);
  document.querySelectorAll(".walk").forEach(walk => {
    walk.addEventListener("click", e => {
      const button = e.target.closest("[data-moment]");
      if (button) {
        walk.dataset.activeVersion = button.dataset.moment;
        walk.querySelectorAll("[data-moment]").forEach(b => b.setAttribute("aria-pressed", String(b === button)));
      }
      const link = e.target.closest(".walk-shot");
      if (!link || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      const caption = link.querySelector("img").alt;
      zoom.querySelector("span").textContent = caption;
      zoom.setAttribute("aria-label", caption);
      const full = new Image();
      full.alt = caption;
      full.src = link.href;
      zoom.append(full);
      zoom.showModal();
    });
  });
  function reveal() {
    if (!location.hash.startsWith("#walk-")) return;
    const target = document.getElementById(location.hash.slice(1));
    const branch = target?.closest("details");
    if (branch) {
      branch.open = true;
      target.scrollIntoView({block: "center"});
    }
  }
  addEventListener("hashchange", reveal);
  reveal();
})();
