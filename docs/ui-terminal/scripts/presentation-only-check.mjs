// Proves a restyle is presentation only.
// For every .tsx changed between two commits, compare what is NOT styling:
// visible text, JSX attributes other than className/style, expressions shown in JSX, and tag counts.
// Usage (from frontend/): node ../docs/ui-terminal/scripts/presentation-only-check.mjs <baseRef> [headRef]
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";
import path from "node:path";
const require = createRequire(path.join(process.cwd(), "package.json"));
const ts = require("typescript");
const [base, head = "HEAD"] = process.argv.slice(2);
const git = (...a) => execFileSync("git", a, { encoding: "utf8", maxBuffer: 1 << 28 });
const files = git("diff", "--name-only", base, head, "--", "src").split("\n").filter((f) => /\.tsx$/.test(f) && !/\.test\./.test(f));

const STYLE_ATTRS = new Set(["className", "style"]);
// Attributes the restyle may add; a removal or a changed value is still reported.
const ADDABLE = new Set(["scope"]);

function facts(source, file) {
  const sf = ts.createSourceFile(file, source, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
  const text = [], attrs = [], exprs = [], tags = [];
  const inStyle = (n) => {
    for (let p = n.parent; p; p = p.parent) if (ts.isJsxAttribute(p)) return STYLE_ATTRS.has(p.name.getText());
    return false;
  };
  const visit = (n) => {
    if (ts.isJsxText(n)) {
      const t = n.getText().replace(/\s+/g, " ").trim();
      if (t) text.push(t);
    } else if (ts.isJsxAttribute(n)) {
      const name = n.name.getText();
      if (!STYLE_ATTRS.has(name)) attrs.push(`${name}=${n.initializer ? n.initializer.getText().replace(/\s+/g, " ") : "true"}`);
    } else if (ts.isJsxExpression(n) && n.expression && !ts.isJsxAttribute(n.parent)) {
      // A value shown as a child: `{fmt(x)}`. Class strings inside it are styling, so blank them.
      const t = n.expression.getText().replace(/className=(\{[^}]*\}|"[^"]*")/g, "").replace(/\s+/g, " ");
      if (!/^\/\*/.test(t)) exprs.push(t.length > 400 ? t.slice(0, 400) : t);
    } else if (ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)) {
      tags.push(n.tagName.getText());
    } else if ((ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) && !inStyle(n)) {
      // Sentences held in strings (labels, copy). Class lists are skipped by shape.
      const v = n.text;
      if (/[A-Za-z]{3,} [A-Za-z]{2,}/.test(v) && /[.?!:]$|^[A-Z][a-z]+ [a-z]/.test(v) && !/\b(text|bg|border|flex|grid|px|py|gap|font|rounded|items|justify)-/.test(v)) text.push("S:" + v);
    }
    ts.forEachChild(n, visit);
  };
  visit(sf);
  return { text, attrs, exprs, tags };
}
const bag = (a) => { const m = new Map(); for (const x of a) m.set(x, (m.get(x) ?? 0) + 1); return m; };
const delta = (a, b) => {
  const A = bag(a), B = bag(b), gone = [], added = [];
  for (const [k, n] of A) if ((B.get(k) ?? 0) < n) gone.push(k);
  for (const [k, n] of B) if ((A.get(k) ?? 0) < n) added.push(k);
  return { gone, added };
};
let flagged = 0;
const tagTotals = new Map();
for (const f of files) {
  let before, after;
  try { before = git("show", `${base}:${f}`); } catch { console.log(`NEW   ${f}`); continue; }
  try { after = git("show", `${head}:${f}`); } catch { console.log(`GONE  ${f}`); flagged++; continue; }
  const a = facts(before, f), b = facts(after, f);
  const out = [];
  const t = delta(a.text, b.text);
  for (const k of t.gone) out.push(`  text gone:   ${k.slice(0, 160)}`);
  for (const k of t.added) out.push(`  text added:  ${k.slice(0, 160)}`);
  const at = delta(a.attrs, b.attrs);
  for (const k of at.gone) out.push(`  attr gone:   ${k.slice(0, 160)}`);
  for (const k of at.added) if (!ADDABLE.has(k.split("=")[0])) out.push(`  attr added:  ${k.slice(0, 160)}`);
  const ex = delta(a.exprs, b.exprs);
  for (const k of ex.gone) out.push(`  expr gone:   ${k.slice(0, 200)}`);
  for (const k of ex.added) out.push(`  expr added:  ${k.slice(0, 200)}`);
  const tg = delta(a.tags, b.tags);
  for (const k of [...tg.gone.map((x) => "-" + x), ...tg.added.map((x) => "+" + x)]) tagTotals.set(k, (tagTotals.get(k) ?? 0) + 1);
  const heading = [...tg.gone, ...tg.added].filter((x) => /^h[1-6]$/.test(x));
  if (heading.length) out.push(`  HEADING TAG CHANGED: ${heading.join(", ")}`);
  const nonLayout = [...tg.gone.map((x) => "-" + x), ...tg.added.map((x) => "+" + x)].filter((x) => !/^[-+](div|span|p|section|header|thead|tbody)$/.test(x));
  if (nonLayout.length) out.push(`  tags: ${nonLayout.join(" ")}`);
  if (out.length) { flagged++; console.log(`CHECK ${f}\n${out.join("\n")}`); }
}
console.log(`\n${files.length} changed .tsx files, ${flagged} with a non-style difference to read.`);
console.log("tag count changes (files):", [...tagTotals].sort((x, y) => y[1] - x[1]).map(([k, n]) => `${k}:${n}`).join(" "));
