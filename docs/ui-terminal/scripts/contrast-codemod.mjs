// Raise informational text that fails WCAG AA (below 4.5:1 on the ink surfaces) to the nearest passing step.
// Usage: node contrast-codemod.mjs <srcDir> [--dry]
// Not touched: placeholder: and disabled: variants (exempt from AA), and steps of 25 and below (decoration).
import fs from "node:fs";
import path from "node:path";
const root = process.argv[2];
const dry = process.argv.includes("--dry");
const MAP = { "text-white/30": "text-white/55", "text-white/35": "text-white/55", "text-white/40": "text-white/55", "text-white/45": "text-white/55", "text-gold/40": "text-gold/70", "text-gold/50": "text-gold/70", "text-gold/60": "text-gold/70" };
const re = /(?<![\w-])((?:[a-z-]+:)*)(text-(?:white|gold)\/(?:30|35|40|45|50|60))(?![\w.])/g;
let files = 0, edits = 0;
const walk = (d) => {
  for (const e of fs.readdirSync(d, { withFileTypes: true })) {
    const p = path.join(d, e.name);
    if (e.isDirectory()) walk(p);
    else if (/\.tsx$/.test(e.name) && !/\.test\./.test(e.name)) {
      const src = fs.readFileSync(p, "utf8");
      let n = 0;
      const next = src.replace(re, (m, variants, cls) => {
        if (/placeholder:|disabled:/.test(variants) || !MAP[cls]) return m;
        n++;
        return variants + MAP[cls];
      });
      if (n) { files++; edits += n; if (!dry) fs.writeFileSync(p, next); }
    }
  }
};
walk(root);
console.log(JSON.stringify({ files, edits, dry }));
