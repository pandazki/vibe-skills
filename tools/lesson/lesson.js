(() => {
  "use strict";
  document.documentElement.classList.remove("no-js");
  const DATA = JSON.parse(document.getElementById("lesson-data").textContent);
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const esc = value => String(value).replace(/[&<>"']/g, char => (
    { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char]));

  // ---- Embedded pages: each runs in its own frame and answers over postMessage ----
  const KEY = "bruh-lesson";
  const frames = new Map(), waiting = new Map();
  let serial = 0;
  addEventListener("message", event => {
    const message = event.data;
    if (!message || message.key !== KEY) return;
    const frame = [...frames.values()].find(item => item.iframe.contentWindow === event.source);
    if (!frame) return;
    if (message.ready) {
      if (message.ready !== frame.name || message.generation !== frame.generation) return;
      if (message.storageOff) frame.arrived(); else frame.refused(new Error("内嵌页面仍然能写入存储"));
      return;
    }
    const call = waiting.get(message.id);
    if (!call) return;
    waiting.delete(message.id);
    if (message.error) call.reject(new Error(message.error));
    else call.resolve(message.result);
  });

  class Frame {
    constructor(name, iframe) {
      this.name = name;
      this.iframe = iframe;
      this.generation = 0;
      frames.set(name, this);
    }
    load(source) {
      this.generation += 1;
      const config = JSON.stringify({ key: KEY, name: this.name, generation: this.generation });
      const boot = "<script>(" + DATA.pageAgent + ")(" + config + ");<\/script>";
      // What a page saves must not reach the site's own demos, or the next reading: storage is switched off
      // before the page's own script runs. The pages already cope with a browser that refuses storage.
      const quiet = "<script>for (const name of ['localStorage', 'sessionStorage']) Object.defineProperty(window, name, "
        + "{ configurable: true, get() { throw new DOMException('Storage is off for pages embedded in the lesson.', 'SecurityError'); } });<\/script>";
      this.ready = new Promise((resolve, reject) => {
        this.arrived = resolve;
        this.refused = reject;
        setTimeout(() => reject(new Error("内嵌页面没有启动")), 8000);
      });
      this.ready.catch(() => {});
      const start = source.indexOf("<head>") + 6, end = source.lastIndexOf("</body>");
      this.iframe.srcdoc = source.slice(0, start) + quiet + source.slice(start, end) + boot + source.slice(end);
      return this.ready;
    }
    async call(action, payload = {}) {
      await this.ready;
      const id = ++serial;
      return new Promise((resolve, reject) => {
        waiting.set(id, { resolve, reject });
        this.iframe.contentWindow.postMessage({ key: KEY, id, action, payload }, "*");
        setTimeout(() => { if (waiting.delete(id)) reject(new Error("内嵌页面没有回应")); }, 8000);
      });
    }
    drop() {
      frames.delete(this.name);
      this.iframe.remove();
    }
  }

  // ---- A row of pages, drawn as 1440 × 900 windows scaled to fit. Side by side, or one at a time.
  // A page can also be shown closer: one region of its window, given as [x, y, width] in the page's own pixels ----
  function makeStrip(root, order, bar = null) {
    root.classList.add("strip-wrap");
    const tabs = document.createElement("div"), strip = document.createElement("div"), slots = {};
    tabs.className = "seg segmented";
    tabs.setAttribute("role", "group");
    tabs.setAttribute("aria-label", "切换要看的页面");
    strip.className = "strip";
    strip.style.setProperty("--n", order.length);
    // The view switch sits where the card keeps its tabs when a place is given, otherwise above the pages.
    if (bar) bar.append(tabs); else root.append(tabs);
    root.append(strip);
    const both = document.createElement("button");
    both.type = "button";
    both.textContent = "并排";
    tabs.append(both);
    let shown = "both", fallback = order[order.length - 1];
    const sync = () => {
      const narrow = root.clientWidth < 640, style = getComputedStyle(root);
      // The styles decide both: a phone shows each page at its own width; where there is room to put one page
      // above the other, both stay in view and nothing needs choosing.
      root.toggleAttribute("data-native", style.getPropertyValue("--native").trim() === "1");
      const stacked = style.getPropertyValue("--stack").trim() === "1";
      const solo = stacked ? null : shown === "both" ? (narrow ? fallback : null) : shown;
      root.dataset.mode = stacked ? "stack" : solo ? "solo" : "both";
      both.hidden = narrow;
      both.setAttribute("aria-pressed", String(solo === null));
      for (const [id, slot] of Object.entries(slots)) {
        slot.figure.toggleAttribute("data-off", solo !== null && id !== solo);
        slot.tab.setAttribute("aria-pressed", String(id === solo));
        const [x, y, width] = slot.region || [0, 0, 1440];
        slot.box.style.setProperty("--k", slot.box.clientWidth / width);
        slot.box.style.setProperty("--x", x);
        slot.box.style.setProperty("--y", y);
      }
    };
    both.addEventListener("click", () => { shown = "both"; sync(); });
    for (const id of order) {
      const figure = document.createElement("figure"), caption = document.createElement("figcaption");
      const box = document.createElement("div"), tab = document.createElement("button");
      figure.className = "frame";
      box.className = "page-box";
      // Where clipping is not supported the box could still be scrolled from inside; keep it at its origin.
      box.addEventListener("scroll", () => { box.scrollTop = 0; box.scrollLeft = 0; });
      figure.append(caption, box);
      strip.append(figure);
      tab.type = "button";
      tab.addEventListener("click", () => { shown = fallback = id; sync(); });
      tabs.append(tab);
      slots[id] = { figure, caption, box, tab, region: null };
    }
    new ResizeObserver(sync).observe(root);
    sync();
    return {
      show(id) { shown = id; if (id !== "both") fallback = id; sync(); },
      zoom(id, region) { slots[id].region = region || null; sync(); },
      label(id, role, text, tab, target = false) {
        slots[id].caption.innerHTML = `<strong>${esc(role)}</strong><span>${esc(text)}</span>`;
        slots[id].tab.textContent = tab;
        slots[id].figure.classList.toggle("is-target", target);
      },
      empty(id, title, text) {
        slots[id].box.innerHTML = `<div class="slot-empty"><div><b>${esc(title)}</b>${esc(text)}</div></div>`;
      },
      page(id, name, title) {
        const iframe = document.createElement("iframe");
        iframe.className = "page-host";
        iframe.title = title;
        slots[id].box.replaceChildren(iframe);
        return new Frame(name, iframe);
      },
    };
  }

  // ---- Measuring: the same parts, in the same state, in the same 1440 × 900 window, on both pages ----
  const PROBE = DATA.probe, PAGES = DATA.pages;
  const ROWS = DATA.rows, CHANGED = ROWS.filter(row => row.status !== "keep"), KEPT = ROWS.find(row => row.status === "keep");
  const FIRST_BUILD = PAGES.after.replace(DATA.variant.from, () => DATA.variant.to);
  const INK = "rgb(32, 33, 36)";
  const gapLines = result => result.differences.map(gap => `${gap.part} · ${gap.property} · 对象 ${gap.reference} · 现状 ${gap.host}`);
  const gapReport = result => [`比较 ${result.shared.length} 个部件：${result.shared.join("、")}`, ...gapLines(result),
    `共 ${result.differences.length} 处不同。` + (result.differences.length ? "属于对齐面的写进 alignment，其余注明保留。" : "")].join("\n");

  // Readings are taken in windows of their own, out of sight, so that what the learner is doing in the pages
  // above is left alone and every reading uses the viewport of the real run.
  const bay = document.createElement("div");
  bay.className = "probe-bay";
  bay.setAttribute("aria-hidden", "true");
  document.body.append(bay);
  let bayed = 0;
  async function inBay(source, action, payload) {
    const iframe = document.createElement("iframe");
    iframe.tabIndex = -1;
    bay.append(iframe);
    const frame = new Frame("probe-" + (++bayed), iframe);
    try {
      await frame.load(source);
      return await frame.call(action, payload);
    } finally {
      frame.drop();
    }
  }
  const readState = (source, side, state) => inBay(source, "measure",
    { steps: PROBE.steps[side][state], parts: PROBE.parts[side][state], frame: PROBE.frame });
  const targetReadings = {};
  const readTarget = state => targetReadings[state] || (targetReadings[state] = readState(PAGES.target, "target", state)
    .catch(problem => { delete targetReadings[state]; throw problem; }));
  async function measureRows(source, side) {
    const states = [...new Set(CHANGED.map(row => row.state))];
    const readings = Object.fromEntries(await Promise.all(states.map(async state =>
      [state, await Promise.all([readTarget(state), readState(source, side, state)])])));
    const rows = {};
    for (const row of CHANGED) {
      const [reference, current] = readings[row.state];
      rows[row.id] = gapCompare(reference, current, row.only || GAP_DEFAULT, 0.5, row.parts);
    }
    return { rows, states: states.length, parts: CHANGED.reduce((sum, row) => sum + row.parts.length, 0) };
  }
  async function measureSkeleton(source, side) {
    const [reference, current] = await Promise.all([readTarget("default"), readState(source, side, "default")]);
    return gapCompare(reference, current, GAP_DEFAULT, 0.5, PROBE.skeleton);
  }
  const redo = (source, names) => inBay(source, "check", { names });

  const term = (command, output) => `<pre class="term">${command ? `<span class="cmd">$ ${esc(command)}</span>\n` : ""}${esc(output)}</pre>`;
  const BLOCKED = `<p class="note">这个查看器没有让内嵌的页面运行起来，实验区用不了。换一个浏览器直接打开这一页就可以。</p>`;
  // Keep the keyboard where the learner left it while pages out of sight are being driven.
  async function holdingFocus(work) {
    const held = document.activeElement;
    try {
      return await work();
    } finally {
      if (held && held.isConnected && document.activeElement !== held && bay.contains(document.activeElement)) held.focus({ preventScroll: true });
    }
  }

  // ---- 01 · Walk the task before selecting a reference ----
  (() => {
    const strip = makeStrip($("#try-strip"), ["target", "host"], $("#try-bar")), card = $("#try-card");
    const state = { route: null, answer: null, placed: false, busy: false, result: null, blocked: false };
    strip.label("target", "对象", "走完再找参考", "对象 · 待选");
    strip.empty("target", "先走当前任务", "你可以只看现状，暂时不选参考。");
    strip.show("host");
    strip.label("host", "现状", "Run activity 页 · 还是老样子", "现状 · Run activity");
    const host = strip.page("host", "try-host", "Run activity 页，改之前的样子");
    host.load(PAGES.before).catch(() => { state.blocked = true; paint(); });

    function paint(key = null) {
      const active = key || (card.contains(document.activeElement) ? document.activeElement.dataset.key : null);
      const parts = [];
      if (state.blocked) parts.push(BLOCKED);
      if (!state.route) {
        parts.push(`<p class="q">值班员要重试 #49177。点过 Retry run，能确定它跑成功了吗？</p>
          <p class="note">下面的按钮会从初始状态重走一次。打开第一条失败记录，点重试，再打开详情检查能否撤销。</p>
          <div class="btn-row"><button class="btn primary" type="button" data-do="trace" data-key="trace"${state.busy ? " disabled" : ""}>${state.busy ? "正在走…" : "重走这条路径 →"}</button></div>`);
      } else if (!state.placed) {
        const t = state.route;
        parts.push(`<div class="answer" role="status"><p>${esc(t.id)} · ${esc(t.cause)}</p>
          <p>重试提示写着「${esc(t.receipt)}」，列表写着「${esc(t.status)}」。再次打开详情，${t.canUndo ? "有" : "没找到"}撤销入口。</p></div>
          <p class="q">根据刚才实走的结果，可以确定什么？</p>
          <div class="choices inline">${[["done","运行成功了"],["queued","重试已排队"]].map(([value,label]) =>
            `<button type="button" class="choice" data-do="interpret" data-key="${value}" data-value="${value}" aria-pressed="${state.answer === value}">${label}</button>`).join("")}</div>`);
        if (state.answer) {
          parts.push(`<div class="answer" role="status"><p>${state.answer === "queued" ? "对。" : "再看看列表。"}只能确认已排队。用户可能误以为运行成功，这是待验证的推测。只读走查到这里就能交付。</p>
            <p>要继续改进，先找谁把操作结果说清楚了。团队认可过的 Overview 就把回执和撤销放在原行。</p></div>
            <div class="btn-row"><button type="button" class="btn primary" data-do="place" data-key="place">继续改进，看看 Overview →</button>
            <a class="btn" href="../demos/run-activity/audit/index.html#walks">只看旅程图 ↗</a></div>`);
        }
      } else {
        parts.push(`<p class="small muted">刚刚走到的疑点 · 已排队与已成功</p>`, `<p class="q">Run activity 和 Overview 差在哪？</p>`);
        if (!state.result) {
          parts.push(`<p class="answer">这是团队说过「这版对了」的 Overview 仪表盘，和 Run activity 在同一个侧栏里。两页都可以直接点。探针会在两个 1440 × 900 的窗口里各读一遍。</p>`,
            `<div class="btn-row"><button type="button" class="btn primary" data-do="count" data-key="count"${state.busy ? " disabled" : ""}>${state.busy ? "探针正在读两页…" : "让探针数一数"}</button></div>`);
        } else {
          const lines = gapReport(state.result).split("\n");
          // What was read on the left, what it means beside it.
          parts.push(`<div class="found"><div><div class="answer" role="status" tabindex="-1" data-key="count"><p><span class="big-number">${state.result.differences.length}</span> 处不同。探针在两页的默认状态读了 ${state.result.shared.length} 个同名部件：侧栏、标题块、日期范围、数字卡和列表的表头。开头几条是这样的：</p></div>`,
            `<pre class="term">${esc(lines.slice(0, 9).join("\n"))}\n…</pre>`,
            `<details class="more"><summary>全部 ${state.result.differences.length} 条读数</summary><pre class="term">${esc(lines.join("\n"))}</pre></details></div>`,
            `<div class="answer take"><p>这个问题有答案。每一处都带着两边的读数，换个人再量一次，还是这些。</p><p>从「好不好看」换成「和你认可的那一页差多少」，优化就有了方向，改完也知道有没有变好。这些数只描述外观。是否还会把排队当作成功，要回到原任务验证。它不评 Overview 本身好不好，那是团队的决定。</p></div></div>`);
        }
      }
      card.innerHTML = parts.join("");
      const again = active ? card.querySelector(`[data-key="${active}"]`) : null;
      if (again) again.focus({ preventScroll: true });
    }
    card.addEventListener("click", async event => {
      const button = event.target.closest("[data-do]");
      if (!button || button.disabled) return;
      if (button.dataset.do === "trace") {
        state.busy = true;
        paint();
        try {
          await host.load(PAGES.before);
          state.route = await holdingFocus(() => host.call("walk"));
        } catch (error) {
          state.blocked = true;
        }
        state.busy = false;
        paint(state.route ? "done" : "trace");
      } else if (button.dataset.do === "interpret") {
        state.answer = button.dataset.value;
        paint();
      } else if (button.dataset.do === "place") {
        state.placed = true;
        host.load(PAGES.before).catch(() => { state.blocked = true; paint(); });
        strip.label("target", "对象", "Overview 仪表盘 · 团队说过「这版对了」", "对象 · Overview", true);
        strip.page("target", "try-target", "Overview 仪表盘，团队认可过的版本").load(PAGES.target).catch(() => { state.blocked = true; paint(); });
        strip.show("both");
        paint();
        const next = card.querySelector('[data-key="count"]');
        if (next) next.focus({ preventScroll: true });
      } else if (button.dataset.do === "count") {
        state.busy = true;
        paint();
        try {
          state.result = await holdingFocus(() => measureSkeleton(PAGES.before, "before"));
        } catch (problem) {
          state.blocked = true;
        }
        state.busy = false;
        paint("count");
      }
    });
    paint();
  })();

  // ---- 03 · one loop on the live pages ----
  (() => {
    const strip = makeStrip($("#lab-strip"), ["target", "host"]);
    const panel = $("#lab-panel"), steps = $("#lab-steps"), nextLine = $("#lab-next"), foot = $("#lab-foot"), bench = $("#lab-bench");
    const STEPS = [["定", "对着什么"], ["量", "差在哪"], ["改", "先写预测"], ["评", "再量一次"]];
    const opened = new Set();
    let target = null, host = null, state = null;

    const fresh = () => ({
      view: 0, reached: 0, source: null, placed: false, face: null, busy: false, blocked: false,
      before: null, questionsBefore: null, picks: {}, prediction: null, briefed: false,
      revision: 1, build: 0, review: null, decision: null, accepted: false, staged: false,
    });
    const hostSource = () => state.build === 0 ? PAGES.before : state.build === 1 ? FIRST_BUILD : PAGES.after;
    const hostSide = () => state.build === 0 ? "before" : "after";
    const picksRight = () => ROWS.every(row => state.picks[row.id] === (row.status === "keep" ? "keep" : "change"));
    const fold = (key, summary, body) => `<details class="more" data-key="${key}"${opened.has(key) ? " open" : ""}><summary>${esc(summary)}</summary>${body}</details>`;
    const forward = (label, key = "forward") => `<div class="btn-row"><button type="button" class="btn primary" data-do="forward" data-key="${key}">${esc(label)}</button></div>`;
    const peek = `<button type="button" class="link peek" data-do="peek" data-key="peek">↑ 回页面看一眼</button>`;
    const reply = text => `<div class="answer" role="status"><p>${text}</p></div>`;
    const choiceList = (name, options, picked, right) => `<div class="choices">${options.map(([value, label]) => {
      const mine = picked === value, verdict = mine ? (value === right ? "yes" : "no") : "";
      return `<button type="button" class="choice" data-do="${name}" data-value="${value}" data-key="${name}-${value}" aria-pressed="${mine}"${verdict ? ` data-verdict="${verdict}"` : ""}>`
        + (verdict ? `<span class="mark">${verdict === "yes" ? "对" : "再想想"}</span>` : "") + esc(label) + "</button>";
    }).join("")}</div>`;

    function setHostLabel() {
      const text = state.build === 0 ? "Run activity 页 · 改之前" : `Run activity 页 · 改后，第 ${state.build} 版`;
      strip.label("host", "现状 H", text, state.build === 0 ? "现状 · 改前" : "现状 · 改后");
    }
    // Put the pages above into the moment a row is about; with no row, back to how they open.
    async function stage(row) {
      setHostLabel();
      const scene = row && (row.scene || row.state);
      const jobs = [host.load(hostSource()).then(() => row && host.call("run", { steps: PROBE.stage[hostSide()][scene] }))];
      if (target) jobs.push(target.load(PAGES.target).then(() => row && target.call("run", { steps: PROBE.stage.target[scene] })));
      state.staged = row ? row.id : null;
      try {
        await Promise.all(jobs);
      } catch (problem) {
        state.blocked = true;
      }
      // Look closer at the part of each page the row is about.
      strip.zoom("host", row ? PROBE.regions[hostSide()][row.id] : null);
      strip.zoom("target", row && target ? PROBE.regions.target[row.id] : null);
    }
    function start() {
      state = fresh();
      opened.clear();
      if (target) target.drop();
      target = null;
      strip.label("target", "对象 T", "还没定", "对象 · 还没定");
      strip.empty("target", "对象还没定", "没有它，量什么都没有依据。");
      if (!host) host = strip.page("host", "lab-host", "Run activity 页，要改的那一页");
      strip.show("host");
      stage(null).then(() => paint());
      paint();
    }

    // -- 定 --
    function viewSet() {
      const parts = [`<h3 tabindex="-1">定：对着什么，借哪一面</h3>`,
        `<p class="why">没有对象，后面量什么都没有依据。这个空位由谁来补，决定了改完以后团队还认不认得出自己的产品。</p>`,
        `<p class="q">团队没给参考。对象从哪里来？</p>`,
        choiceList("source", [["taste", "按我的经验，改成更现代的样子"], ["outside", "找一个口碑好的同类产品，照着它的运行列表改"],
          ["project", "先在这个项目里找：有没有规范，有没有团队认可过的页面"]], state.source, "project")];
      if (state.source === "taste") parts.push(reply("这样方向就成了你自己的口味。团队没见过它，也没法同意或反对。"));
      if (state.source === "outside") parts.push(reply("外部产品做得再好，也是别人的取舍，带着另一套密度、语气和节奏。团队得先判断「这像不像我们」，才轮得到看改得好不好。项目里已经有答案时，往外找只增加噪音。"));
      if (state.source !== "project") return parts.join("");
      parts.push(reply("没给参考时，「人家」就是项目里已经做对的那一页。那些地方都花过团队的判断。skill 给这一步配了一个脚本："),
        term(DATA.real.search.command, DATA.real.search.output),
        `<p>它在项目里找到了 Overview 的页面文件。要改的 runs.html 用 <code>--exclude</code> 排除了，它不能当自己的对象。</p>`,
        `<p>脚本列得出文件，列不出「团队认可过哪一页」，这要从人那里来。Overview 是上一轮改版的成品，团队看过，已经上线。项目里没有成文的规范，这一页就是事实上的规范。</p>`);
      if (!state.placed) {
        parts.push(`<div class="btn-row"><button type="button" class="btn primary" data-do="place" data-key="place">就对着它：把 Overview 放上来</button></div>`);
        return parts.join("");
      }
      parts.push(`<p class="q">向 Overview 借哪一面？</p>`,
        choiceList("face", [["copy", "整页照搬：趋势图和事故队列也放进来"], ["colour", "只换颜色：把紫色换成墨色"],
          ["way", "外壳、标题块、数字卡、状态标签，以及「在行内处理一件事」的做法"]], state.face, "way"));
      if (state.face === "copy") parts.push(reply("这就滑向照抄了。Run activity 的任务是看运行记录，改完团队得还认得出这一页。对齐面以外的归这一页自己。"));
      if (state.face === "colour") parts.push(reply("颜色只是其中一面。读失败原因要进弹窗，回执三秒就消失，这些差距换了颜色还在。"));
      if (state.face !== "way") return parts.join("");
      parts.push(reply("借的是做法。运行列表里有什么内容，仍然由这一页自己定。"),
        `<dl class="facts"><dt>范围</dt><dd>局部 · Run activity 页</dd><dt>改动深度</dt><dd>Refine，沿用 Relay 现在的风格</dd>`
        + `<dt>对齐对象 T</dt><dd>团队没指定，本轮选定：Overview 仪表盘</dd>`
        + `<dt>对齐面 A</dt><dd>外壳、标题块、数字卡、状态标签，在行内处理一件事的做法</dd>`
        + `<dt>A 以外</dt><dd>运行列表自己的内容：四列、时间的写法、翻页的结构</dd></dl>`,
        `<p>范围、深度、对象，是动手前要有的三个答案。对象是这一轮在项目里选定的，所以要写明出处，团队才指得出选错了没有。</p>`,
        peek, forward("对象定了，去量 →"));
      return parts.join("");
    }

    // -- 量 --
    function rowCard(row) {
      const kept = row.status === "keep", pick = state.picks[row.id], right = kept ? "keep" : "change";
      const found = kept ? null : state.before.rows[row.id];
      const badge = kept ? `<span class="tag">走一遍时看到</span>` : `<span class="tag">探针 ${found.differences.length} 处</span>`;
      const detail = kept ? `<p class="small muted">探针读不出这一条。它是内容，不是样式。</p>`
        : fold("lines-" + row.id, "读数", `<pre class="term">${esc(gapLines(found).join("\n"))}</pre>`)
          + `<button type="button" class="link scene" data-do="scene" data-row="${row.id}" data-key="scene-${row.id}">↑ 把两页带到这一幕</button>`;
      const button = (value, label) => `<button type="button" data-do="pick" data-row="${row.id}" data-value="${value}" data-key="pick-${row.id}-${value}" aria-pressed="${pick === value}"${pick === value && value !== right ? ' data-fit="no"' : ""}>${label}</button>`;
      return `<li><h4><span>${esc(row.label)}</span>${badge}</h4><p>${esc(row.gap)}</p>${detail}`
        + `<div class="pick" role="group" aria-label="${esc(row.label)}：怎么处理">${button("change", "在对齐面里，改")}${button("keep", "在对齐面以外，保留")}</div>`
        + (pick ? `<p class="small" role="status">${esc(pick === right ? row.agree : row.disagree)}</p>` : "") + "</li>";
    }
    function viewMeasure() {
      const parts = [`<h3 tabindex="-1">量：同一个动作，两边各做一次</h3>`,
        `<p class="why">两张图并排，眼睛很容易把 540 和 650 的字重、5px 和 999px 的圆角看成「差不多」。能读数的差距交给探针，它不会把「差不多」算成相同。</p>`];
      if (!state.before) {
        parts.push(`<p>量之前，先把两边带到同一个状态，否则量出来的是状态的不同。这里跟四条差距，用到三个状态：点开日期范围；看第一条等着处理的那一行；处理完它以后。</p>`,
          `<p class="small muted">真实那次走查一共 ${DATA.real.entries} 行。另外几行（外壳、数字卡、搜索和筛选、翻页）是同样的做法，在后面的走查网页里都能看到。</p>`,
          `<div class="btn-row"><button type="button" class="btn primary" data-do="measure" data-key="measure"${state.busy ? " disabled" : ""}>${state.busy ? "探针正在读两页…" : "在两个页面上运行探针"}</button></div>`);
        return parts.join("");
      }
      parts.push(`<p tabindex="-1" data-key="measure">探针在 ${state.before.states} 个状态读了 ${state.before.parts} 个部件。它列出的是全部不同。哪些在对齐面里、哪些该保留，要你来判断。</p>`,
        `<ul class="rows">${ROWS.map(rowCard).join("")}</ul>`);
      if (picksRight()) {
        parts.push(reply("四条在对齐面里，一条在对齐面以外。它们是台账里的五行，接下来每一行各走各的一圈。"), forward("差距写好了，去改 →"));
      } else {
        parts.push(`<p class="small muted">五条都判断完，再往下走。</p>`);
      }
      return parts.join("");
    }

    // -- 改 --
    function viewChange() {
      const detail = ROWS.find(row => row.id === "run-detail"), again = state.revision > 1;
      const parts = [`<h3 tabindex="-1">改：先写预测，再动手</h3>`,
        `<p class="why">没有预测，改成什么样都能说成功。预测要写到实测能推翻它。</p>`];
      if (again) parts.push(`<p class="note">修订 ${state.revision}。上一圈再量时，「状态标签」还有不该留的差距，这一圈带着它回来。另外三行已经对上，不用再动。</p>`);
      parts.push(`<p class="q">给「失败详情」这一行选一句预测。</p>`,
        choiceList("predict", [["vague", "改完以后，查看失败原因更顺手。"], ["method", "把详情弹窗去掉，改成在行内展开。"], ["action", detail.prediction]], state.prediction, "action"));
      if (state.prediction === "vague") parts.push(reply("改完以后拿什么推翻它？「更顺手」怎么改都能说成立。"));
      if (state.prediction === "method") parts.push(reply("这是做法，说的是改什么。预测要说的是改完以后重做哪个动作、会看到什么。"));
      if (state.prediction !== "action") return parts.join("");
      parts.push(reply("它说了要重做的动作和会看到的结果，哪一样没出现都算落空。"),
        `<p>每一行动手前写两句。一句取舍：对象的做法在这个项目里怎么实现，哪些继续由项目决定。一句预测。这四行在台账里是这样写的：</p>`,
        `<ul class="rows">${CHANGED.map(row => `<li><h4><span>${esc(row.label)}</span></h4><p><b>取舍</b>　${esc(row.translation)}</p><p><b>预测</b>　${esc(row.prediction)}</p></li>`).join("")}</ul>`,
        `<p class="small muted">保留的那一行不用回执，但要写依据：「${esc(KEPT.translation)}」</p>`);
      if (!state.briefed) {
        parts.push(`<div class="btn-row"><button type="button" class="btn primary" data-do="brief" data-key="brief">运行 brief，锁成回执</button></div>`);
        return parts.join("");
      }
      const locking = again ? CHANGED.filter(row => row.id === "status-label") : CHANGED;
      parts.push(term("python3 scripts/ledger.py brief 走查目录 --entry <行号>", locking.map(row => DATA.real.briefs[row.id]).join("\n")),
        `<p>回执把一行的对象、差距、预测和改前实拍锁在一起。之后谁改了其中一样，检查都会发现。${again ? "提高了修订号的行要重新锁。" : ""}</p>`,
        fold("refused", "没写预测就运行 brief 会怎样", term("python3 scripts/ledger.py brief 走查目录 --entry run-detail", DATA.real.briefRefused) + `<p class="small muted">退出码 1，不发回执。</p>`),
        `<p class="q">交给执行器。</p>`,
        `<p>真实使用时，协调者把回执交给执行器。执行器拿到的是已经定好的对象、差距和预测，它负责实现，不重新选对象。</p>`,
        `<div class="btn-row"><button type="button" class="btn primary" data-do="hand" data-key="hand"${state.busy ? " disabled" : ""}>${again ? "把「状态标签」交回去重做" : "把四行交出去"}</button></div>`);
      return parts.join("");
    }

    // -- 评 --
    function judge(row) {
      const review = state.review, left = review.gaps.rows[row.id].differences.length, seen = review.seen;
      if (row.id === "date-range") {
        const range = seen.range, dates = range.options.map(option => option[1]);
        return {
          left, holds: left === 0 && dates.join("|") === "Nov 24–30, 2026|Nov 1–30, 2026" && range.options[0][2] && range.closed && range.focusOnButton,
          seen: `点开以后有 ${range.options.length} 个选项，名字下面是 ${dates.join(" 和 ")}，已选的一项${range.options[0][2] ? "带勾" : "没有勾"}；按 Esc 后列表${range.closed ? "收起" : "还开着"}，焦点${range.focusOnButton ? "在按钮上" : "不在按钮上"}。探针 ${left} 处不同。`,
        };
      }
      if (row.id === "status-label") {
        const labels = seen.labels;
        return {
          left, holds: left === 0 && labels.filled === 5 && labels.names.join() === "Failed",
          seen: `首屏 ${labels.rows} 行里，带底色的标签有 ${labels.filled} 枚${labels.filled ? "（" + labels.names.join("、") + "）" : ""}。探针在 status 上 ${left} 处不同。`,
        };
      }
      if (row.id === "run-detail") {
        const arrival = seen.arrival, second = arrival.afterSecond || [];
        return {
          left, holds: left === 0 && arrival.open.length === 1 && /^Timed out/.test(arrival.cause || "") && arrival.primaryFill === INK && second.length === 1 && second[0] !== arrival.open[0],
          seen: `进页面时第一行${arrival.open.length ? "已经展开" : "没有展开"}，下面写着「${arrival.cause}」，${arrival.primary} 的底色${arrival.primaryFill === INK ? "是墨色" : "是 " + arrival.primaryFill}；点第二条失败以后，展开的只有 #${second.join("、#")}。探针 ${left} 处不同。`,
        };
      }
      const retry = seen.retry;
      return {
        left, holds: left === 0 && retry.retried.receipt === "Retry queued" && retry.retried.undo === "Undo retry" && retry.retried.label === "Queued"
          && retry.before === "8 failed" && retry.retried.count === "7 failed" && retry.retried.focusOnUndo
          && retry.undone.label === "Failed" && retry.undone.count === "8 failed" && retry.undone.retryBack,
        seen: `点 Retry 以后，同一行里是「${retry.retried.receipt}」和「${retry.retried.undo}」，标签变成 ${retry.retried.label}，计数从 ${retry.before} 变成 ${retry.retried.count}，焦点${retry.retried.focusOnUndo ? "在 Undo retry 上" : "不在 Undo retry 上"}；点 Undo retry 以后回到 ${retry.undone.label} 和 ${retry.undone.count}。探针 ${left} 处不同。`,
      };
    }
    function questionRows() {
      const now = state.review.seen.questions, then = state.questionsBefore;
      const live = {
        failed: [then.failed, `${now.failed}，下面写着 ${now.failedNote}`, now.failed === then.failed],
        latest: [then.latest.slice(0, 3).join(" · "), now.latest.slice(0, 3).join(" · "), now.latest.slice(0, 3).join() === then.latest.slice(0, 3).join()],
        cause: [then.cause || "要点这一行的 View，进弹窗才读得到", now.cause || "读不到", Boolean(now.cause)],
      };
      return DATA.questions.map(question => {
        const [before, after, kept] = live[question.id], taps = kept ? question.actionsAfter : "—";
        return { ...question, liveBefore: before, liveAfter: after, kept, taps };
      });
    }
    function viewReview() {
      const parts = [`<h3 tabindex="-1">评：回到同一个对象，再量一次</h3>`,
        `<p class="why">执行器报告完成，说的是它改了什么。差距有没有变小，要有人回到同一个对象再量一次才知道，条件要和改前一样。</p>`];
      if (!state.review) {
        parts.push(`<p>执行器交回了第 ${state.build} 版，说${state.build === 1 ? "四行都改完了" : "「状态标签」补上了"}。上面的 Run activity 已经换成这一版。Overview 没有动，窗口没有动，要读的部件和状态也没有动。</p>`, peek,
          `<div class="btn-row"><button type="button" class="btn primary" data-do="review" data-key="review"${state.busy ? " disabled" : ""}>${state.busy ? "正在重做预测里的动作…" : "回到 Overview，再量一次"}</button></div>`);
        return parts.join("");
      }
      const verdicts = CHANGED.map(row => ({ row, ...judge(row) })), failed = verdicts.filter(item => !item.holds);
      const asked = questionRows(), lost = asked.filter(item => !item.kept);
      parts.push(`<h4 tabindex="-1" data-key="review">一、先对预测</h4>`,
        `<ul class="rows">${verdicts.map(({ row, holds, seen }) => `<li><h4><span>${esc(row.label)}</span><span class="tag ${holds ? "ok" : "no"}">${holds ? "成立" : "落空"}</span></h4><p><b>预测</b>　${esc(row.prediction)}</p><p><b>实测</b>　${esc(seen)}</p>`
          + `<button type="button" class="link scene" data-do="scene" data-row="${row.id}" data-key="scene-${row.id}">↑ 在两页上看这一行</button></li>`).join("")}</ul>`,
        `<h4>二、再量差距</h4>`,
        `<div class="table-wrap"><table><thead><tr><th scope="col">行</th><th scope="col">改前</th><th scope="col">再量</th></tr></thead><tbody>${verdicts.map(({ row, left }) => `<tr><th scope="row">${esc(row.label)}</th><td class="num">${state.before.rows[row.id].differences.length} 处</td><td class="num">${left} 处</td></tr>`).join("")}</tbody></table></div>`,
        `<h4>三、查有没有退步</h4>`,
        `<p>改前不用操作就能答的问题，改完要逐个找回；原来要点一下才知道的，不能变得更远。</p>`,
        `<div class="table-wrap"><table><thead><tr><th scope="col">问题</th><th scope="col">改前</th><th scope="col">改后</th></tr></thead><tbody>${asked.map(item => `<tr><th scope="row">${esc(item.question)}</th><td>${esc(item.liveBefore)}<br><span class="small muted">${item.actionsBefore} 次操作</span></td><td>${esc(item.liveAfter)}<br><span class="small muted">${item.kept ? item.taps + " 次操作" : "找不回来了"}</span></td></tr>`).join("")}</tbody></table></div>`);
      if (failed.length || lost.length) {
        const names = failed.map(item => `「${item.row.label}」`).join("");
        parts.push(`<p class="note" role="status">${failed.length ? `${names}没有过：预测落空，再量还有 ${failed.map(item => item.left).join("、")} 处不同。` : "原来能答的问题找不回来了，这算退步。"}</p>`);
        if (state.build === 1) {
          parts.push(`<p class="q">执行器说改完了，另外三行也确实对上了。这一行怎么办？</p>`,
            choiceList("decide", [["accept", "验收。四行里对上了三行，执行器也报告完成了。"], ["rewrite", "把这一行的预测改成「状态仍然是胶囊」，然后验收。"],
              ["again", "提高修订号，带着剩下的差距再走一圈。"]], state.decision, "again"));
          if (state.decision === "accept") parts.push(reply("「完成」是执行器说的。这一行探针还报着不同，预测里的 5 枚标签也没有出现，记成通过就是把没看过的东西当成看过了。"));
          if (state.decision === "rewrite") parts.push(reply("事后改预测，等于没写预测。想留下胶囊也可以，但那是一个要写明依据的保留决定，由团队来作。"));
          if (state.decision !== "again") return parts.join("");
          parts.push(reply("对。再量的结果里还有不该留的差距，就带着它回到「改」。"),
            `<p class="small muted">这一版是这一页特意准备的：它漏改了状态标签，好让你看到「评」在防什么。真实那次走查里，这四行是一次改对的。</p>`);
        }
        parts.push(`<div class="btn-row"><button type="button" class="btn primary" data-do="again" data-key="again">修订 ${state.revision + 1}：回到「改」</button></div>`);
        return parts.join("");
      }
      if (!state.accepted) {
        parts.push(`<p class="note plain" role="status">四行的预测都成立，再量都是 0 处。原来不用操作就能答的两个问题还在原处，第三个从点一下变成了不用点。</p>`,
          `<p class="small muted">上面的动作是脚本替你做的。真实验收时，协调者要亲手做一遍。你现在就可以在上面的 Run activity 里点 Retry，再点 Undo retry。</p>`,
          `<div class="btn-row"><button type="button" class="btn primary" data-do="accept" data-key="accept">看过了，验收</button></div>`);
        return parts.join("");
      }
      parts.push(`<div class="table-wrap"><table><thead><tr><th scope="col">条目</th><th scope="col">探针</th><th scope="col">进度</th></tr></thead><tbody>`
        + ROWS.map(row => `<tr><th scope="row">${esc(row.title)}</th><td class="num">${row.status === "keep" ? "—" : `${state.before.rows[row.id].differences.length} → ${state.review.gaps.rows[row.id].differences.length}`}</td><td><span class="tag${row.status === "keep" ? "" : " ok"}">${row.status === "keep" ? "保留" : "已验收"}</span></td></tr>`).join("")
        + `</tbody></table></div>`,
        `<p class="note plain" role="status">这一圈走完了：四行验收，一行保留${state.revision > 1 ? "，其中「状态标签」走了两圈" : ""}。验收那一句由协调者亲手操作以后写。真实台账里「重试回执」这一行写的是：「${esc(ROWS.find(row => row.id === "retry-receipt").acceptance)}」</p>`,
        `<p>真实那次走查把全部 ${DATA.real.entries} 行都走完了。整页骨架的读数从 ${DATA.real.skeleton[0]} 处变成 ${DATA.real.skeleton[1]} 处，剩下的那一处写明了为什么保留。最后脚本说：</p>`,
        term("python3 scripts/ledger.py finish 走查目录", DATA.real.finish),
        `<div class="btn-row"><a class="btn primary" href="#walk" data-key="to-walk">去看那次走查交回来的网页 ↓</a><a class="btn" href="../demos/run-activity/" data-key="to-demo">拖动对比改前和改后 ↗</a><button type="button" class="btn" data-do="reset" data-key="reset">重来一遍</button></div>`);
      return parts.join("");
    }

    const views = [viewSet, viewMeasure, viewChange, viewReview];
    function progressLine() {
      const next = DATA.real.next;
      if (state.accepted) return next.done;
      if (state.build === state.revision) return next.review;
      if (state.briefed) return next.implement;
      if (state.prediction === "action") return next.brief;
      if (state.before && picksRight()) return next.predict;
      if (state.face === "way") return next.measure;
      return next.undecided;
    }
    function paint(toHeading = false, key = null) {
      const active = key || (panel.contains(document.activeElement) ? document.activeElement.dataset.key : null);
      panel.innerHTML = (state.blocked ? BLOCKED : "") + views[state.view]();
      steps.innerHTML = STEPS.map(([name, hint], index) => {
        const mode = index === state.view ? "now" : index <= state.reached ? "done" : "todo";
        return `<li><button type="button" data-step="${index}" data-state="${mode}"${index > state.reached ? " disabled" : ""}${index === state.view ? ' aria-current="step"' : ""}>${name}<small>${hint}</small></button></li>`;
      }).join("");
      nextLine.innerHTML = `那次真实走查走到这一步时，<b>ledger.py next</b> 说：${esc(progressLine())}`;
      const staged = state.staged && ROWS.find(row => row.id === state.staged);
      foot.innerHTML = `<span>${staged ? esc(`「${staged.label}」这一幕。` + (state.build === 0 ? staged.look : "")) : "页面是真的，可以直接点。探针的读数都在 1440 × 900 的窗口里取。"}</span>`
        + (staged ? `<button type="button" class="link" data-do="unstage">${state.placed ? "两页" : ""}回到刚打开的样子</button>` : "");
      const focus = toHeading ? panel.querySelector("h3") : active ? panel.querySelector(`[data-key="${active}"]`) : null;
      if (focus) focus.focus({ preventScroll: true });
      if (toHeading && bench.getBoundingClientRect().top < 0) bench.scrollIntoView({ block: "start", behavior: calm ? "auto" : "smooth" });
    }
    async function guarded(key, work) {
      state.busy = true;
      paint();
      try {
        await holdingFocus(work);
      } catch (problem) {
        state.blocked = true;
      }
      state.busy = false;
      paint(false, key);
    }

    const actions = {
      source(data) { state.source = data.value; paint(); },
      place() {
        state.placed = true;
        host.load(PAGES.before).catch(() => { state.blocked = true; paint(); });
        strip.label("target", "对象 T", "Overview 仪表盘 · 团队说过「这版对了」", "对象 · Overview", true);
        target = strip.page("target", "lab-target", "Overview 仪表盘，团队认可过的版本");
        target.load(PAGES.target).catch(() => { state.blocked = true; paint(); });
        strip.show("both");
        paint();
        const next = panel.querySelector('[data-key^="face-"]');
        if (next) next.focus({ preventScroll: true });
      },
      face(data) { state.face = data.value; paint(); },
      forward() { state.view += 1; state.reached = Math.max(state.reached, state.view); paint(true); },
      measure() {
        return guarded("measure", async () => {
          const [before, asked] = await Promise.all([measureRows(PAGES.before, "before"), redo(PAGES.before, ["questions"])]);
          state.before = before;
          state.questionsBefore = asked.questions;
        });
      },
      async scene(data) {
        await stage(ROWS.find(row => row.id === data.row));
        paint(false, "scene-" + data.row);
        $("#lab-stage").scrollIntoView({ block: "start", behavior: calm ? "auto" : "smooth" });
      },
      pick(data) { state.picks[data.row] = data.value; paint(); },
      predict(data) { state.prediction = data.value; paint(); },
      brief() { state.briefed = true; paint(); },
      async hand() {
        state.build = state.revision;
        state.review = null;
        state.decision = null;
        state.view = 3;
        state.reached = 3;
        strip.show("both");
        state.busy = true;
        await stage(null);
        state.busy = false;
        paint(true);
      },
      review() {
        return guarded("review", async () => {
          const source = hostSource();
          const [gaps, seen] = await Promise.all([measureRows(source, "after"), redo(source, ["questions", "arrival", "labels", "range", "retry"])]);
          state.review = { gaps, seen };
        });
      },
      decide(data) { state.decision = data.value; paint(); },
      again() {
        state.revision += 1;
        state.briefed = false;
        state.review = null;
        state.view = 2;
        paint(true);
      },
      accept() { state.accepted = true; paint(); },
      reset() { start(); panel.querySelector("h3").focus({ preventScroll: true }); bench.scrollIntoView({ block: "start", behavior: calm ? "auto" : "smooth" }); },
      peek() { $("#lab-stage").scrollIntoView({ block: "start", behavior: calm ? "auto" : "smooth" }); },
    };
    panel.addEventListener("click", event => {
      const button = event.target.closest("button[data-do]");
      if (button && !button.disabled) actions[button.dataset.do](button.dataset, button);
    });
    panel.addEventListener("toggle", event => {
      const key = event.target.dataset ? event.target.dataset.key : null;
      if (!key) return;
      if (event.target.open) opened.add(key); else opened.delete(key);
    }, true);
    steps.addEventListener("click", event => {
      const button = event.target.closest("button[data-step]");
      if (!button || button.disabled) return;
      state.view = Number(button.dataset.step);
      paint(true);
    });
    foot.addEventListener("click", async event => {
      if (!event.target.closest("button[data-do=unstage]")) return;
      await stage(null);
      paint();
    });
    start();
  })();

  // ---- 04 · the walkthrough page the real run handed back ----
  (() => {
    const iframe = $("#walk-frame"), tour = $("#tour"), note = $("#tour-note");
    // On the site the walkthrough page shares this page's origin, so it can be scrolled to a part directly.
    // Opened from a folder it does not, and the part is reached through the address instead.
    const show = hash => {
      let page = null;
      try { page = iframe.contentDocument; } catch (denied) { page = null; }
      const part = page && page.readyState === "complete" && page.querySelector("h1") ? (hash === "top" ? page.documentElement : page.getElementById(hash)) : null;
      if (part) part.scrollIntoView({ block: "start", behavior: calm ? "auto" : "smooth" });
      else iframe.src = DATA.walk + (hash ? "#" + hash : "");
    };
    new IntersectionObserver((entries, watcher) => {
      if (!entries.some(entry => entry.isIntersecting)) return;
      watcher.disconnect();
      if (!iframe.getAttribute("src")) show("");
    }, { rootMargin: "900px 0px" }).observe($("#walk"));
    tour.addEventListener("click", event => {
      const button = event.target.closest("button");
      if (!button) return;
      for (const other of $$("button", tour)) other.setAttribute("aria-pressed", String(other === button));
      note.textContent = $("span", button).textContent;
      show(button.dataset.hash);
      const box = iframe.getBoundingClientRect();
      if (box.top > innerHeight - 240 || box.bottom < 240) tour.scrollIntoView({ block: "start", behavior: calm ? "auto" : "smooth" });
    });
  })();

  // ---- 07 · six questions ----
  (() => {
    const items = $$("#quiz-list > li"), score = $("#quiz-score");
    let right = 0, answered = 0;
    for (const item of items) {
      item.addEventListener("click", event => {
        const picked = event.target.closest(".choice");
        if (!picked || item.dataset.done) return;
        item.dataset.done = "1";
        answered += 1;
        const correct = picked.dataset.value === item.dataset.answer;
        right += Number(correct);
        for (const choice of $$(".choice", item)) {
          const isAnswer = choice.dataset.value === item.dataset.answer;
          choice.setAttribute("aria-pressed", String(choice === picked));
          if (choice === picked || isAnswer) {
            choice.dataset.verdict = isAnswer ? "yes" : "no";
            const mark = document.createElement("span");
            mark.className = "mark";
            mark.textContent = isAnswer ? (choice === picked ? "对" : "应该是这个") : "不是这个";
            choice.prepend(mark);
          }
          if (choice !== picked) choice.setAttribute("aria-disabled", "true");
        }
        $(".answer", item).hidden = false;
        score.textContent = answered === items.length ? `${items.length} 题里答对 ${right} 题。${right === items.length ? "这套方法你已经拿住了。" : "错的那几题，回到对应的那一节再看一眼。"}`
          : `已答 ${answered} / ${items.length}`;
      });
    }
  })();

  // ---- Top bar: mark the section being read ----
  (() => {
    const nav = $("#top-nav"), links = $$("a[href^='#']", nav).filter(link => !link.classList.contains("brand"));
    const sections = links.map(link => $(link.getAttribute("href"))).filter(Boolean);
    const mark = () => {
      const line = innerHeight * 0.3;
      let current = null;
      for (const section of sections) if (section.getBoundingClientRect().top <= line) current = section;
      for (const link of links) {
        const on = Boolean(current) && link.getAttribute("href") === "#" + current.id;
        if (on && link.getAttribute("aria-current") !== "true") {
          const box = link.getBoundingClientRect(), bar = nav.getBoundingClientRect();
          if (box.left < bar.left + 8 || box.right > bar.right - 8) nav.scrollLeft += box.left - bar.left - 24;
        }
        if (on) link.setAttribute("aria-current", "true"); else link.removeAttribute("aria-current");
      }
    };
    let last = 0, trailing = 0;
    addEventListener("scroll", () => {
      clearTimeout(trailing);
      trailing = setTimeout(mark, 120);
      if (Date.now() - last < 100) return;
      last = Date.now();
      mark();
    }, { passive: true });
    addEventListener("resize", mark);
    mark();
  })();
})();
