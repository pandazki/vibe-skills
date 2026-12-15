config => {
  // Runs inside each embedded Relay page. __PROBE__ is the skill's gap-probe.js, unchanged.
  const probe = (__PROBE__);
  const wait = ms => new Promise(done => setTimeout(done, ms));
  const find = (selector, root = document) => root.querySelector(selector);
  const text = (selector, root = document) => find(selector, root)?.textContent.trim().replace(/\s+/g, " ") ?? null;
  const fill = element => getComputedStyle(element).backgroundColor;

  // Links to sibling pages have nowhere to go inside the lesson.
  addEventListener("click", event => {
    const link = event.target.closest?.("a[href]");
    if (link && !link.getAttribute("href").startsWith("#")) event.preventDefault();
  }, true);
  // A page that moves focus must not scroll the lesson around it.
  const focus = HTMLElement.prototype.focus;
  HTMLElement.prototype.focus = function () { return focus.call(this, { preventScroll: true }); };

  // One step of a state: [verb, selector, value]. Everything but "wait" happens at once.
  function act([verb, target, value]) {
    const element = find(target);
    if (!element) throw new Error("页面里找不到 " + target);
    if (verb === "click") element.click();
    else if (verb === "focus") element.focus();
    else if (verb === "key") element.dispatchEvent(new KeyboardEvent("keydown", { key: value, bubbles: true, cancelable: true }));
    else if (verb === "type") { element.value = value; element.dispatchEvent(new Event("input", { bubbles: true })); }
  }

  // Each check redoes the action a prediction names and reports what the page shows right afterwards.
  // Nothing here waits: the page updates in the same task, so a reading cannot race the page's own timers.
  const openRuns = () => [...document.querySelectorAll(".run-panel[data-expanded]")].map(panel => panel.closest(".run-row").dataset.run);
  const checks = {
    // What a visitor can read without doing anything: the three first-screen questions.
    questions() {
      const first = find("#run-list .run-row, #rows .run-row");
      const open = find(".run-panel[data-expanded] .detail-description");
      return {
        failed: text("#failed"), failedNote: text(".metric:nth-child(3) .metric-note"),
        latest: first && [text(".name, .run-name", first), text(".run-id", first), text(".started, .run-started", first), text(".status-label", first)],
        cause: open ? open.textContent.trim() : null,
      };
    },
    arrival() {
      const panel = find(".run-panel[data-expanded]");
      const primary = panel && find(".action.primary", panel);
      const toggles = [...document.querySelectorAll(".run-toggle")];
      const result = { open: openRuns(), cause: panel && text(".detail-description", panel), primary: primary && primary.textContent.trim(), primaryFill: primary && fill(primary) };
      if (toggles.length > 1) {
        toggles[1].click();
        result.afterSecond = openRuns();
        toggles[0].click();
      }
      return result;
    },
    labels() {
      const rows = [...document.querySelectorAll("#run-list .run-row")];
      const filled = rows.filter(row => fill(find(".status-label", row)) !== "rgba(0, 0, 0, 0)");
      return { rows: rows.length, filled: filled.length, names: [...new Set(filled.map(row => text(".status-text", row)))] };
    },
    range() {
      const range = find("#range");
      range.focus();
      range.click();
      const options = [...document.querySelectorAll("#periods [role=option]")].map(option => [text("strong", option), text("small", option), option.getAttribute("aria-selected") === "true"]);
      range.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true, cancelable: true }));
      const result = { options, closed: find("#periods").hidden, focusOnButton: document.activeElement === range };
      range.blur();
      return result;
    },
    retry() {
      const row = find(".run-panel[data-expanded]").closest(".run-row");
      const before = text(".open-count");
      find("[data-action=retry]", row).click();
      const retried = { receipt: text(".receipt:not([hidden])", row), undo: text("[data-action=undo]:not([hidden])", row), label: text(".status-text", row),
        count: text(".open-count"), focusOnUndo: document.activeElement === find("[data-action=undo]", row) };
      find("[data-action=undo]", row).click();
      const undone = { label: text(".status-text", row), count: text(".open-count"), retryBack: !find("[data-action=retry]", row).hidden };
      if (document.activeElement instanceof HTMLElement) document.activeElement.blur();
      return { before, retried, undone };
    },
  };

  const actions = {
    // Preserve both readings before the original toast disappears.
    walk() {
      act(["click", "#rows .view"]);
      const cause = text("#detail-error");
      const id = text("#detail-id");
      act(["click", "#retry"]);
      const receipt = text("#toast").replace("✓", "");
      const status = text("#rows .run-state");
      act(["click", "#rows .view"]);
      const canUndo = Boolean(find("dialog[open] [data-action=undo]"));
      return { cause, id, receipt, status, canUndo };
    },
    // Bring the page to a state for someone to look at; the waits let its own motion finish.
    async run({ steps }) {
      for (const step of steps) {
        if (step[0] === "wait") await wait(step[1]);
        else act(step);
      }
      return true;
    },
    // Reach a state and read it in one go, with motion switched off so the reading is of the settled page.
    measure({ steps, parts, frame }) {
      const still = document.createElement("style");
      still.textContent = "*,*::before,*::after{transition:none!important;animation:none!important}";
      document.head.append(still);
      steps.forEach(act);
      return probe({ parts, frame });
    },
    check: ({ names }) => Object.fromEntries(names.map(name => [name, checks[name]()])),
  };
  addEventListener("message", async event => {
    const message = event.data;
    if (event.source !== parent || !message || message.key !== config.key
        || !Object.prototype.hasOwnProperty.call(actions, message.action)) return;
    let result = null, error = null;
    try { result = await actions[message.action](message.payload || {}); } catch (problem) { error = String(problem && problem.message || problem); }
    parent.postMessage({ key: config.key, id: message.id, result, error }, "*");
  });
  // The lesson switches storage off before this page's own script runs; say whether that held.
  let storageOff = false;
  try { void window.localStorage; } catch (refused) { storageOff = true; }
  parent.postMessage({ key: config.key, ready: config.name, generation: config.generation, storageOff }, "*");
}
