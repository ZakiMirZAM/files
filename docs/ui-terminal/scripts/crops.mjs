// Viewport-size detail shots: scroll a named element into view, then capture 1440x900.
// Usage: node crops.mjs <outDir>
import { chromium } from "playwright";
import fs from "node:fs";
const out = process.argv[2];
const base = "http://localhost:5173";
fs.mkdirSync(out, { recursive: true });
const IND = encodeURIComponent("Beverages - Non-Alcoholic");
const TARGETS = [
  ["dashboard", "/app", null],
  ["economic-top", "/app/economic", null],
  ["economic-sp500", "/app/economic", "table"],
  ["rotation", "/app/rotation", null],
  ["sector-matrix", "/app/sector/Technology", "table"],
  ["comparative-scorecard", "/app/comparative/" + IND, "table"],
  ["industry-keyplayers", "/app/industry/" + IND, "table"],
  ["ko-price", "/app/individual/KO", "text=LAST PRICE"],
  ["ko-dupont", "/app/individual/KO", "text=/5-factor ROE decomposition/i"],
  ["ko-leverage", "/app/individual/KO", "text=/The identity/i"],
  ["ko-forecast", "/app/individual/KO", '[role="tabpanel"] table'],
  ["simulator", "/app/simulator", null],
];
const browser = await chromium.launch({ channel: "chrome" });
const ctx = await browser.newContext({ deviceScaleFactor: 1, viewport: { width: 1440, height: 900 } });
await ctx.addInitScript(() => { try { localStorage.setItem("ifed.tour.welcome.done", "9999"); } catch {} });
const page = await ctx.newPage();
await page.goto(base + "/auth");
await page.getByRole("button", { name: /continue anonymously/i }).click();
await page.waitForURL(/\/app/, { timeout: 60000 });
await page.reload();
let last = "";
for (const [name, path, sel] of TARGETS) {
  if (path !== last) {
    await page.goto(base + path);
    await page.waitForLoadState("networkidle", { timeout: 45000 }).catch(() => {});
    await page.waitForTimeout(3000);
    last = path;
  }
  let note = "top";
  if (sel) {
    const el = page.locator(sel).first();
    const ok = await el.waitFor({ state: "attached", timeout: 8000 }).then(() => true).catch(() => false);
    if (ok) {
      await el.evaluate((n) => n.scrollIntoView({ block: "start" }));
      await page.mouse.wheel(0, -120);
      await page.waitForTimeout(800);
      note = "found";
    } else note = "NOT FOUND";
  }
  await page.screenshot({ path: `${out}/${name}.png` });
  console.log(name, note);
}
await browser.close();
