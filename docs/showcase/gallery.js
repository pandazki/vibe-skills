const notebook = document.querySelector(".notebook");
const switcher = notebook.querySelector(".case-switch");
const links = Array.from(switcher.querySelectorAll("a"));
const studies = links.map(link => document.getElementById(link.hash.slice(1)));

function showStudy(index) {
  links.forEach((link, position) => {
    const selected = index === position;
    link.setAttribute("aria-selected", String(selected));
    link.tabIndex = selected ? 0 : -1;
    studies[position].hidden = !selected;
  });
}

function selectStudy(index) {
  notebook.dataset.switched = "";
  if (location.hash !== links[index].hash) history.pushState(null, "", links[index].hash);
  showStudy(index);
  links[index].focus({ preventScroll: true });
}

function syncLocation() {
  const index = links.findIndex(link => link.hash === location.hash);
  if (index !== -1 || !location.hash) showStudy(Math.max(0, index));
}

switcher.setAttribute("role", "tablist");
links.forEach((link, index) => {
  const study = studies[index];
  link.id = study.id + "-tab";
  link.setAttribute("role", "tab");
  link.setAttribute("aria-controls", study.id);
  study.setAttribute("role", "tabpanel");
  study.setAttribute("aria-labelledby", link.id);
  link.addEventListener("click", event => {
    if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    selectStudy(index);
  });
  link.addEventListener("keydown", event => {
    const next = {
      ArrowLeft: (index + links.length - 1) % links.length,
      ArrowRight: (index + 1) % links.length,
      Home: 0,
      End: links.length - 1,
      " ": index
    }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    selectStudy(next);
  });
});
showStudy(0);
syncLocation();
notebook.dataset.ready = "";
window.addEventListener("hashchange", syncLocation);
window.addEventListener("popstate", syncLocation);

const command = document.getElementById("install-command");
const copyButton = document.querySelector(".command button");
const status = document.querySelector(".command [role=status]");
copyButton.hidden = false;
let resetFeedback;

copyButton.addEventListener("click", async () => {
  clearTimeout(resetFeedback);
  try {
    await navigator.clipboard.writeText(command.textContent);
    copyButton.dataset.copied = "";
    copyButton.querySelector("use").setAttribute("href", "#check");
    status.textContent = "Install command copied.";
  } catch {
    const selection = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents(command);
    selection.removeAllRanges();
    selection.addRange(range);
    status.textContent = "Install command selected. Use your device’s Copy command.";
  }
  resetFeedback = setTimeout(() => {
    delete copyButton.dataset.copied;
    copyButton.querySelector("use").setAttribute("href", "#copy");
    status.textContent = "";
  }, 2200);
});
