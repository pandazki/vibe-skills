const { after, before, test } = require("node:test");
const assert = require("node:assert/strict");
const { chromium } = require("playwright");

const site = process.env.SHOWCASE_ORIGIN || "http://127.0.0.1:8000/";
let browser;

before(async () => { browser = await chromium.launch({ channel: process.env.SHOWCASE_CHROME }); });
after(async () => { await browser?.close(); });

function assertSamePosition(left, right, label) {
  assert.ok(Math.abs(left - right) <= 1, label + " moved from " + left + " to " + right);
}

test("the home examples keep the same reading positions", async () => {
  for (const width of [1440, 768, 390]) {
    const page = await browser.newPage({ viewport: { width, height: 850 }, reducedMotion: "reduce" });
    try {
      await page.goto(site);
      await page.evaluate(() => document.fonts.ready);
      const tabs = page.getByRole("tab");
      let first;
      for (const tab of await tabs.all()) {
        await tab.click();
        const panel = page.getByRole("tabpanel");
        await panel.locator("img").evaluateAll(images => Promise.all(images.map(image => image.decode())));
        const { anchors, figures } = await panel.evaluate(panel => {
          const box = element => {
            const rect = element.getBoundingClientRect();
            return { x: rect.left, y: rect.top + scrollY, width: rect.width };
          };
          const figures = Array.from(panel.querySelectorAll("figure"), figure => ({
            label: box(figure.querySelector("figcaption")), photo: box(figure.querySelector("img")),
            caption: box(figure.querySelector("p"))
          }));
          const anchors = [box(document.querySelector("#install")).y, box(panel.querySelector(".route")).y];
          for (const figure of figures) {
            for (const item of Object.values(figure)) anchors.push(item.x, item.y, item.width);
          }
          return { anchors, figures };
        });
        assert.equal(figures.length, 2);
        if (width > 600) {
          for (const part of ["label", "photo", "caption"]) {
            assertSamePosition(figures[0][part].y, figures[1][part].y, width + " " + part);
          }
        }
        if (first) anchors.forEach((anchor, i) => assertSamePosition(first[i], anchor, width + " case anchor " + i));
        first = anchors;
      }
      assert.equal(await tabs.count(), 3);
    } finally { await page.close(); }
  }
});

test("the vertical change list moves the note on its own axis inside a stationary viewer", async () => {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, reducedMotion: "no-preference" });
  try {
    await page.goto(new URL("demos/dashboard/?review=1", site).href);
    const shell = page.locator("#review-sheet[data-visible] .review-panel");
    await shell.waitFor();
    await shell.evaluate(el => Promise.all(el.getAnimations().map(animation => animation.finished)));
    const states = await shell.evaluate(async el => {
      const rows = el.querySelectorAll(".review-change");
      const note = el.querySelector("article[data-note]");
      const states = [];
      for (const index of [rows.length - 1, 0]) {
        const frames = [];
        const start = performance.now();
        const height = el.getBoundingClientRect().height;
        rows[index].click();
        do {
          const transform = getComputedStyle(note).transform;
          const delta = new DOMMatrixReadOnly(transform === "none" ? undefined : transform);
          frames.push({ x: delta.m41, y: delta.m42, height: el.getBoundingClientRect().height });
          await new Promise(requestAnimationFrame);
        } while (performance.now() - start < 450);
        states.push({ frames, height });
      }
      return states;
    });
    for (const [index, { frames, height }] of states.entries()) {
      for (const frame of frames) {
        assertSamePosition(height, frame.height, "review frame");
        assertSamePosition(0, frame.x, "note on the horizontal axis");
      }
      assert.ok(frames.some(frame => (index === 0 ? frame.y : -frame.y) > 1), "note must enter from the selected side");
    }
  } finally { await page.close(); }
});

test("evidence and its controls retain their reading positions", async () => {
  for (const app of ["dashboard", "agent-chat", "run-activity"]) {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, reducedMotion: "reduce" });
    try {
      await page.goto(new URL("demos/" + app + "/?review=1", site).href);
      const sheet = page.locator("#review-sheet");
      const note = sheet.locator("article[data-note]");
      const changes = sheet.getByRole("navigation").getByRole("button");
      let firstTop;
      for (const change of await changes.all()) {
        await change.click();
        const figures = await note.locator("figure").evaluateAll(figures => figures.map(figure => ({
          image: figure.querySelector("img").getBoundingClientRect().top,
          caption: figure.querySelector("figcaption").getBoundingClientRect().top
        })));
        assert.equal(figures.length, 2);
        firstTop ??= figures[0].image;
        for (const figure of figures) assertSamePosition(firstTop, figure.image, app + " screenshot top");
        assertSamePosition(figures[0].caption, figures[1].caption, app + " paired captions");
        await note.getByRole("button", { name: /^Inspect before screenshot/ }).click();
        const viewer = page.locator("#review-zoom");
        const versions = viewer.getByRole("group", { name: "Screenshot version" });
        const before = await versions.boundingBox();
        await versions.getByRole("button", { name: "After", exact: true }).click();
        const after = await versions.boundingBox();
        assertSamePosition(before.x, after.x, app + " zoom controls X");
        assertSamePosition(before.y, after.y, app + " zoom controls Y");
        await page.keyboard.press("Escape");
      }
    } finally { await page.close(); }
  }
});

test("each walkthrough keeps the branch and the selected capture in place", async () => {
  for (const width of [1440, 768, 390, 320]) {
    const page = await browser.newPage({ viewport:{ width, height:880 }, reducedMotion:"reduce" });
    page.setDefaultTimeout(5000);
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    try {
      for (const app of ["agent-chat", "dashboard", "run-activity"]) {
        await page.goto(new URL("demos/" + app + "/walk.html", site).href);
        await page.evaluate(() => document.fonts.ready);
        const branch = page.locator(".walk-branch");
        await branch.locator("summary").click();
        const before = page.locator('[data-capture="before"] .walk-shot');
        const after = page.locator('[data-capture="after"] .walk-shot');
        const boxes = loc => loc.evaluateAll(links => links.map(a => {
          const box = a.getBoundingClientRect();
          return [box.x, box.y + scrollY, box.width, box.height];
        }));
        await page.locator(".walk img").evaluateAll(images => {
          for (const image of images) image.loading = "eager";
        });
        await page.waitForFunction(() => [...document.querySelectorAll(".walk img")].every(image => image.complete));
        const missing = await page.locator(".walk img").evaluateAll(images =>
          images.filter(img => !img.naturalWidth).map(img => img.src));
        assert.deepEqual(missing, [], "All step images must load");
        await page.locator(".walk img").evaluateAll(images => Promise.all(images.map(img => img.decode())));
        const baseline = await boxes(before);
        assert.equal(baseline.length, 4);
        await page.getByRole("button", { name:"After", exact:true }).click();
        assert.equal(await branch.evaluate(el => el.open), true);
        (await boxes(after)).forEach((rect, i) => rect.forEach((n, j) =>
          assertSamePosition(baseline[i][j], n, app + " step " + i)));
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
        await after.last().click();
        const dialog = page.getByRole("dialog");
        await dialog.waitFor();
        assert.equal(await dialog.locator("img").getAttribute("src"), await after.last().evaluate(a => a.href));
        await page.keyboard.press("Escape");
        assert.equal(await after.last().evaluate(a => document.activeElement === a), true);
        const id = await branch.locator("li").first().getAttribute("id");
        await branch.locator("summary").click();
        await page.goto(new URL("demos/" + app + "/walk.html#" + id, site).href);
        await branch.locator("li").first().waitFor();
        assert.equal(await branch.evaluate(el => el.open), true);
      }
      assert.deepEqual(errors, []);
    } finally { await page.close(); }
  }
});

test("the lesson walks the failure before comparison and can stop at the journey", async () => {
  for (const width of [1440, 390]) {
    const page = await browser.newPage({ viewport: {width, height: 900}, reducedMotion: "reduce" });
    page.setDefaultTimeout(6500);
    try {
      await page.goto(new URL("learn/index.html", site).href);
      const card = page.locator("#try-card");
      await card.locator("[data-do=trace]").click();
      await card.locator('[data-key="queued"]').click();
      assert.match(await card.innerText(), /Queued/);
      assert.match(await card.innerText(), /Run retried successfully/);
      assert.ok(await card.locator('a[href$="#walks"]').isVisible());
      await card.locator("[data-do=place]").click();
      await card.locator("[data-do=count]").click();
      await card.locator(".big-number").waitFor();
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
      await page.locator('[data-hash="walks"]').click();
      const audit = page.frameLocator("#walk-frame");
      await audit.locator("#walks [data-moment=after]").click();
      await audit.locator(".walk-branch summary").click();
      const link = audit.locator('.walk-branch a[href="#entry-retry-receipt"]');
      await link.click();
      await audit.locator("#entry-retry-receipt details.entry-details[open]").waitFor();
    } finally { await page.close(); }
  }
});

test("the offline audit compares the same branch at full size and restores the evidence link", async () => {
  const url = new URL("demos/run-activity/audit/index.html", site);
  for (const width of [1440, 768, 390, 320]) {
    const page = await browser.newPage({ viewport:{ width, height:900 } });
    const errors = [];
    page.setDefaultTimeout(4000);
    page.on("pageerror", error => errors.push(error.message));
    try {
      await page.goto(url.href);
      const shot = page.locator(".stage-view .walk-shot");
      const branch = page.locator(".walk-branch");
      const first = await shot.boundingBox();
      if (width === 1440) {
        assert.ok(first.y + first.height <= 900);
        const handle = await branch.locator("summary").boundingBox();
        assert.ok(handle.y + handle.height <= 900);
      }
      await page.getByRole("button", {name:"下一步",exact:true}).click();
      assert.match(await shot.getAttribute("href"), /walk-cause-before/);
      await branch.locator("summary").click();
      await page.waitForSelector('.stage-view a[href*="walk-undo-before"]');
      await shot.click();
      const viewer = page.getByRole("dialog");
      await viewer.getByRole("button", {name:"改后",exact:true}).click();
      assert.match(await viewer.locator("img").getAttribute("src"), /walk-undo-after/);
      await page.keyboard.press("Escape");
      await page.waitForFunction(() => document.activeElement.matches(".stage-view .walk-shot"));
      assert.ok(await branch.evaluate(el => el.open));
      assert.match(await shot.getAttribute("href"), /walk-undo-after/);
      await page.getByRole("button", {name:"全部步骤"}).click();
      assert.equal(await page.locator(".route-list .walk-shot:visible").count(), 4);
      await page.getByRole("button", {name:"单步查看"}).click();
      assert.match(await shot.getAttribute("href"), /walk-undo-after/);
      await page.locator("#search").fill("NO_SUCH_EVIDENCE");
      assert.equal(await page.locator("#entries .entry:visible").count(), 0);
      await branch.locator('a[href="#entry-retry-receipt"]').click();
      await page.locator("#entry-retry-receipt .entry-details[open]").waitFor();
      assert.equal(await page.locator("#search").inputValue(), "");
      await page.goto(url.href + "#walk-run-activity.undo");
      await page.waitForSelector('.stage-view a[href*="walk-undo-"]');
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      assert.deepEqual(errors, []);
    } finally {
      await page.close();
    }
  }
});

test("a story opens in place, replays the user path, and compares only paired evidence", async () => {
  for (const width of [1440, 390]) {
    const page = await browser.newPage({viewport:{width, height:900}});
    page.setDefaultTimeout(5500);
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    page.on("popup", () => errors.push("Media opened a new window"));
    try {
      await page.goto(new URL("demos/run-activity/audit/#stories",site).href);
      const viewer = page.getByRole("dialog");
      const image = page.locator("#stories figure a").first();
      await image.click();
      await viewer.waitFor();
      assert.equal(await viewer.getByRole("button",{name:"对比",exact:true}).count(),0);
      await page.keyboard.press("Escape");
      await page.waitForFunction(() => document.activeElement.matches("#stories figure a"));
      await page.locator(".story-path button").first().click();
      const divider = viewer.getByRole("slider");
      await divider.focus();
      await divider.press("ArrowLeft");
      assert.equal(await divider.getAttribute("aria-valuenow"),"49");
      await divider.press("Home");
      assert.equal(await divider.getAttribute("aria-valuenow"),"0");
      await divider.press("End");
      assert.equal(await divider.getAttribute("aria-valuenow"),"100");
      await viewer.getByRole("button",{name:"下一步"}).click();
      await viewer.getByRole("button",{name:"下一步"}).click();
      await viewer.locator(".proof-route").click();
      assert.match(await viewer.locator(".proof-after").getAttribute("src"),/walk-undo-after/);
      await viewer.locator(".proof-route").click();
      assert.match(await viewer.locator(".proof-after").getAttribute("src"),/walk-retry-after/);
      await page.keyboard.press("Escape");
      await page.locator("#entries .pair-trigger").first().click();
      await divider.waitFor();
      assert.equal(await viewer.locator(".proof-split img").count(),2);
      await page.keyboard.press("Escape");
      await page.locator(".walk [data-compare]").first().click();
      const inline = page.locator(".stage .proof-divider");
      const rect = await inline.boundingBox();
      const x = rect.x + rect.width/2, y = rect.y + rect.height/2;
      await page.mouse.move(x,y);
      await page.mouse.down();
      await page.mouse.move(x+60,y,{steps:8});
      await page.mouse.up();
      assert.ok(Number(await inline.getAttribute("aria-valuenow")) > 50);
      await page.locator(".proof-expand").click();
      assert.equal(await divider.getAttribute("aria-valuenow"), await inline.getAttribute("aria-valuenow"));
      await page.keyboard.press("Escape");
      await page.waitForFunction(() => document.activeElement.matches(".proof-expand"));
      assert.deepEqual(errors,[]);
    } finally {
      await page.close();
    }
  }
});
