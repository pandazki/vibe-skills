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
