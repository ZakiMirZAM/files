// Screenshots + a content fingerprint of every route and every tab state.
// Usage: node capture.mjs <outDir> [baseUrl] [--only=name,name]
import { chromium } from "playwright";
import fs from "node:fs";
const out = process.argv[2];
const base = process.argv[3] && !process.argv[3].startsWith("--") ? process.argv[3] : "http://localhost:5173";
const only = (process.argv.find((a) => a.startsWith("--only=")) ?? "").slice(7).split(",").filter(Boolean);
fs.mkdirSync(out, { recursive: true });
const IND = encodeURIComponent("Beverages - Non-Alcoholic");
const PUBLIC = [["landing", "/"], ["auth", "/auth"], ["public-guide", "/guide"], ["terms", "/terms"], ["privacy", "/privacy"]];
const APP = [
  ["dashboard", "/app"], ["economic", "/app/economic"], ["credit", "/app/credit"], ["rotation", "/app/rotation"],
  ["sector-picker", "/app/sector"], ["sector-detail", "/app/sector/Technology"],
  ["industry-picker", "/app/industry"], ["industry-detail", "/app/industry/" + IND],
  ["comparative-picker", "/app/comparative"], ["comparative-detail", "/app/comparative/" + IND],
  ["individual-empty", "/app/individual"], ["individual-KO", "/app/individual/KO"],
  ["report", "/app/report"], ["simulator", "/app/simulator"], ["app-guide", "/app/guide"], ["learn", "/app/learn"],
];
const WIDTHS = [1440, 390];
const SEG = 8000;
const fingerprints = {};
const log = [];
const want = (name) => only.length === 0 || only.includes(name);

async function settle(page) {
  await page.waitForLoadState("networkidle", { timeout: 45000 }).catch(() => {});
  await page.waitForTimeout(2500);
}
async function fullHeight(page) {
  return page.evaluate(() => {
    let max = document.documentElement.scrollHeight;
    for (const el of document.querySelectorAll("*")) {
      const s = getComputedStyle(el);
      if ((s.overflowY === "auto" || s.overflowY === "scroll") && el.scrollHeight > el.clientHeight + 50)
        max = Math.max(max, el.scrollHeight + 200);
    }
    return max;
  });
}
async function fingerprint(page) {
  return page.evaluate(() => {
    const vis = (el) => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== "hidden" && s.display !== "none"; };
    const txt = (el) => (el.innerText ?? el.textContent ?? "").replace(/\s+/g, " ").trim();
    const all = (sel) => [...document.querySelectorAll(sel)].filter(vis);
    return {
      headings: all("h1,h2,h3,h4,h5,h6").map((h) => `${h.tagName}|${txt(h)}`),
      buttons: all("button,[role=button],[role=tab],summary").map((b) => b.getAttribute("aria-label") || txt(b) || b.getAttribute("title") || "(no name)"),
      links: all("a[href]").map((a) => `${txt(a) || a.getAttribute("aria-label") || ""}|${a.getAttribute("href")}`),
      inputs: all("input,select,textarea").map((i) => `${i.tagName}|${i.type ?? ""}|${i.getAttribute("aria-label") || i.placeholder || i.name || i.id || ""}`),
      tables: all("table").map((t) => ({ th: [...t.querySelectorAll("th")].map(txt), rows: t.querySelectorAll("tbody tr").length })),
      dataTour: [...document.querySelectorAll("[data-tour]")].map((e) => e.getAttribute("data-tour")),
      ids: [...document.querySelectorAll("[id]")].map((e) => e.id).filter((id) => !/^(toc-heading|radix|:r|recharts)/.test(id)),
      titles: [...document.querySelectorAll("[title]")].map((e) => e.getAttribute("title")),
      charts: document.querySelectorAll(".recharts-wrapper").length,
      svgs: all("svg").length,
      lines: document.body.innerText.split("\n").map((l) => l.replace(/\s+/g, " ").trim()).filter(Boolean),
    };
  });
}
async function capture(page, state, width, doFp) {
  const h = await fullHeight(page);
  await page.setViewportSize({ width, height: Math.min(Math.max(900, h), SEG) });
  await page.waitForTimeout(1200);
  if (doFp) fingerprints[state] = await fingerprint(page);
  if (h <= SEG) {
    await page.screenshot({ path: `${out}/${state}-${width}.png`, fullPage: true });
  } else {
    // Tall page: scroll the main scroller segment by segment.
    const parts = Math.ceil(h / (SEG - 200));
    for (let i = 0; i < parts; i++) {
      await page.evaluate((y) => {
        let best = document.scrollingElement;
        for (const el of document.querySelectorAll("*")) {
          const s = getComputedStyle(el);
          if ((s.overflowY === "auto" || s.overflowY === "scroll") && el.scrollHeight > el.clientHeight + 50 && el.scrollHeight > (best?.scrollHeight ?? 0)) best = el;
        }
        best.scrollTo(0, y);
        window.scrollTo(0, y);
      }, i * (SEG - 200));
      await page.waitForTimeout(900);
      await page.screenshot({ path: `${out}/${state}-${width}-part${String(i + 1).padStart(2, "0")}.png` });
    }
  }
  log.push({ state, width, height: h });
}
async function route(page, name, path) {
  for (const w of WIDTHS) {
    await page.setViewportSize({ width: w, height: 900 });
    await page.goto(base + path);
    await settle(page);
    await capture(page, name, w, w === 1440);
    // Every unselected tab is one more state.
    const tabs = await page.locator('main [role="tab"]').all().catch(() => []);
    const names = [];
    for (const t of tabs) if (await t.isVisible().catch(() => false)) names.push([(await t.innerText()).trim(), await t.getAttribute("aria-selected")]);
    for (const [label, selected] of names) {
      if (selected === "true" || !label) continue;
      await page.setViewportSize({ width: w, height: 900 });
      const tab = page.locator('main [role="tab"]', { hasText: label }).first();
      await tab.scrollIntoViewIfNeeded().catch(() => {});
      await tab.click({ timeout: 5000 }).catch(() => {});
      await settle(page);
      await capture(page, `${name}~${label.replace(/[^A-Za-z0-9]+/g, "-")}`, w, w === 1440);
    }
  }
}
const browser = await chromium.launch({ channel: "chrome" });
const ctx = await browser.newContext({ deviceScaleFactor: 1 });
await ctx.addInitScript(() => { try { localStorage.setItem("ifed.tour.welcome.done", "9999"); } catch {} });
const page = await ctx.newPage();
const pageErrors = [];
page.on("pageerror", (e) => pageErrors.push(`${page.url()} :: ${e.message}`));
for (const [name, path] of PUBLIC) if (want(name)) await route(page, name, path);
await page.goto(base + "/auth");
await page.getByRole("button", { name: /continue anonymously/i }).click();
await page.waitForURL(/\/app/, { timeout: 60000 });
await page.reload();
for (const [name, path] of APP) if (want(name)) await route(page, name, path);
fs.writeFileSync(`${out}/fingerprint.json`, JSON.stringify(fingerprints, null, 1));
fs.writeFileSync(`${out}/log.json`, JSON.stringify({ log, pageErrors }, null, 1));
await browser.close();
console.log(JSON.stringify({ states: Object.keys(fingerprints).length, shots: log.length, pageErrors: pageErrors.length }));
