const versions = ["before", "after"];
for (const version of versions) {
  document.querySelector(`[data-version="${version}"]`).href = "#" + version;
}
function showVersion() {
  const selected = location.hash === "#before" ? "before" : "after";
  for (const version of versions) {
    const frame = document.getElementById(version + "-app");
    const link = document.querySelector(`[data-version="${version}"]`);
    frame.hidden = version !== selected;
    if (version === selected) {
      link.setAttribute("aria-current", "page");
      if (!frame.hasAttribute("src")) frame.src = version + ".html";
    } else {
      link.removeAttribute("aria-current");
    }
  }
}
window.addEventListener("hashchange", showVersion);
showVersion();
