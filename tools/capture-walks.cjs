// Re-capture the published, self-contained demo fixtures. No user accounts or network.
const { chromium } = require("playwright");
const path = require("node:path");
const fs = require("node:fs");
const assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");

async function record(browser, app, version) {
  const base = path.join(__dirname, "../docs/demos", app);
  const dir = path.join(base, app === "run-activity" ? "audit/media" : "walk-media");
  fs.mkdirSync(dir, {recursive: true});
  const page = await browser.newPage({ viewport: {width:1440, height:900}, locale:"en-US" });
  const cdp = await page.context().newCDPSession(page);
  const before = version === "before";
  const first = selector => page.locator(selector).first();
  const click = selector => first(selector).click({timeout: 4000});
  async function snap(name, match) {
    await page.waitForTimeout(220);
    assert.match(await page.locator("body").innerText(), match);
    const {data} = await cdp.send("Page.captureScreenshot", {format:"webp", quality:88});
    fs.writeFileSync(path.join(dir, "walk-" + name + "-" + version + ".webp"), Buffer.from(data, "base64"));
  }
  await page.route(/^https?:/, route => route.abort());
  await page.goto(pathToFileURL(path.join(base, version + ".html")).href);
  await page.evaluate(() => document.fonts.ready);
  if (app === "agent-chat") {
    await snap("thread", /Alex/);
    await click(".source summary");
    await snap("source", /QA sign-off/i);
    await click(".source summary");
    if (before) {
      await page.fill("#draft", "Move Alex’s rollout deadline to Friday at 2 PM.");
      await snap("edit", /Alex/);
      await click("#send");
    } else {
      await click("#open-artifact");
      await click("#edit-artifact");
      await page.fill('[data-field="due"][data-row="2"]', "Fri 2 PM");
      await snap("edit", /Fri 2 PM/);
      await click("#edit-artifact");
    }
    await snap("result", /2 PM/);
  } else if (app === "dashboard") {
    await snap("overview", /Open incidents/i);
    await page.locator("#incidents").evaluate(el => el.scrollIntoView({block:"center"}));
    if (before) await click(".view");
    await snap("incident", /Payments sync/);
    await click(before ? "#resolve" : '[data-action="resolve"]');
    await snap("resolve", /Resolved/i);
    if (!before) await click('[data-action="undo"]');
    else await click(".close");
    await snap("return", /Payments sync/);
  } else {
    await snap("list", /49177/);
    if (before) await click("#rows .view");
    await snap("cause", /Timed out/);
    await click(before ? "#retry" : '[data-action="retry"]');
    await snap("retry", /Queued/);
    if (!before) await click('[data-action="undo"]');
    else await click("#rows .view");
    await snap("undo", before ? /Queued/ : /Failed/);
  }
  await page.close();
}
(async () => {
  const browser = await chromium.launch();
  try {
    for (const app of ["agent-chat","dashboard","run-activity"]) {
      for (const version of ["before","after"]) await record(browser, app, version);
    }
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
