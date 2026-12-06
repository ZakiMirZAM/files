// Inventory check on the rendered pages: everything in the baseline fingerprint must still be present.
// Usage: node compare.mjs <baselineDir> <afterDir>
import fs from "node:fs";
const [a, b] = process.argv.slice(2).map((d) => JSON.parse(fs.readFileSync(`${d}/fingerprint.json`, "utf8")));
// Numbers, signs, and units may change form (same value, new format); words may not.
const norm = (s) =>
  String(s)
    .toLowerCase()
    .replace(/[−–-]/g, "-")
    .replace(/×/g, "x")
    .replace(/[-+]?[$€£]?\d[\d,.]*\s?(%|x|bn|mm|b|m|k|pp|e)?/g, "#")
    .replace(/[()]/g, "")
    .replace(/\s+/g, " ")
    .trim();
const bag = (arr) => {
  const m = new Map();
  for (const x of arr) {
    const k = norm(typeof x === "string" ? x : JSON.stringify(x));
    m.set(k, (m.get(k) ?? 0) + 1);
  }
  return m;
};
let fail = 0;
const report = [];
for (const state of Object.keys(a)) {
  if (!b[state]) {
    report.push(`FAIL ${state}: state missing after`);
    fail++;
    continue;
  }
  const miss = [];
  for (const key of ["headings", "buttons", "links", "inputs", "dataTour", "ids", "titles", "lines"]) {
    const after = bag(b[state][key]);
    for (const [k, n] of bag(a[state][key])) if (k && k !== "#" && !after.has(k)) miss.push(`${key}: ${k.slice(0, 140)} (x${n})`);
  }
  if (b[state].tables.length < a[state].tables.length) miss.push(`tables: ${a[state].tables.length} -> ${b[state].tables.length}`);
  const thA = bag(a[state].tables.flatMap((t) => t.th));
  const thB = bag(b[state].tables.flatMap((t) => t.th).concat(b[state].lines));
  for (const [k] of thA) if (k && k !== "#" && !thB.has(k)) miss.push(`th: ${k.slice(0, 100)}`);
  if (b[state].charts < a[state].charts) miss.push(`charts: ${a[state].charts} -> ${b[state].charts}`);
  if (miss.length) {
    fail++;
    report.push(`FAIL ${state} (${miss.length} missing)`, ...miss.map((m) => "   " + m));
  } else report.push(`PASS ${state}`);
}
console.log(report.join("\n"));
console.log(`\n${Object.keys(a).length - fail} of ${Object.keys(a).length} states pass`);
process.exit(fail ? 1 : 0);
