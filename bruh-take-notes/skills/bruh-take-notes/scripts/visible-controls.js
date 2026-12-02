// Evaluate inside the target page or frame, once per reachable UI state.
(() => {
  const controls = [];
  const switchers = [];
  const roles = {
    textbox: "text", searchbox: "text", spinbutton: "text", combobox: "choice",
    listbox: "choice", slider: "drag", scrollbar: "drag", checkbox: "toggle",
    radio: "toggle", switch: "toggle"
  };
  const selector = "input,textarea,select,[contenteditable],[role],[aria-haspopup]";
  function kind(el) {
    if (el.isContentEditable && !el.parentElement?.isContentEditable) return "text";
    if (roles[el.getAttribute("role")]) return roles[el.getAttribute("role")];
    if (["menu","listbox","true"].includes(el.getAttribute("aria-haspopup"))) return "choice";
    if (el.matches("select")) return "choice";
    if (el.matches("textarea")) return "text";
    if (!el.matches("input")) return null;
    if (["hidden","image","submit","reset","button"].includes(el.type)) return null;
    if (["radio","checkbox"].includes(el.type)) return "toggle";
    if (el.type === "range") return "drag";
    if (["date","datetime-local","month","week","time","color","file"].includes(el.type)) return "choice";
    return "text";
  }
  function location(el, root) {
    if (el.id) {
      const id = "#" + CSS.escape(el.id);
      if (root.querySelectorAll(id).length === 1) return id;
    }
    const parts = [];
    for (let current = el; current; current = current.parentElement) {
      if (current.id) {
        const id = "#" + CSS.escape(current.id);
        if (root.querySelectorAll(id).length === 1) { parts.unshift(id); break; }
      }
      const siblings = [...(current.parentNode?.children || [])].filter(sibling => sibling.localName === current.localName);
      parts.unshift(current.localName + (siblings.length > 1 ? ":nth-of-type(" + (siblings.indexOf(current) + 1) + ")" : ""));
    }
    return parts.join(" > ");
  }
  function visible(el) {
    return el.getClientRects().length && !el.closest("[inert]") &&
      (!el.checkVisibility || el.checkVisibility({opacityProperty: true, visibilityProperty: true}));
  }
  function scan(root, prefix) {
    for (const el of root.querySelectorAll("*")) {
      if (el.shadowRoot) scan(el.shadowRoot, prefix + location(el, root) + " >>> ");
      if (el.matches('[role="tablist"]')) {
        const tabs = [...el.querySelectorAll('[role="tab"]')].filter(tab =>
          tab.closest('[role="tablist"]') === el && !tab.matches('[disabled],[aria-disabled="true"]') && visible(tab));
        if (tabs.length > 1) switchers.push(prefix + location(el, root));
      }
      if (!el.matches(selector)) continue;
      const type = kind(el);
      if (!type || !visible(el)) continue;
      const css = getComputedStyle(el);
      if (css.visibility !== "visible" || Number(css.opacity) === 0) continue;
      controls.push({locator: prefix + location(el, root), kind: type,
        tag: el.localName, appearance: css.appearance, borderStyle: css.borderTopStyle, resize: css.resize});
    }
  }
  scan(document, "");
  return {schema: 1, controls, switchers};
})()
