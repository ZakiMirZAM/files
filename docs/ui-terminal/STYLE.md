# Terminal style spec

The frontend shows financial data the way a professional analysis terminal does at the detail level: dense, flat, aligned. This file is the rule set for that restyle. It changes presentation only.

## Hard rules

1. Presentation only. Do not change `lib/api.ts`, any data fetch, any calculation, or any rounding. A printed number keeps its value and its decimal count.
2. Nothing is removed. Every section, metric, question, deck, button, tooltip, definition, link, and tour step stays and still works.
3. Owner copy stays word for word: question, deck, definition, and copy modules in `src/lib`, everything under `src/content`, and any sentence in a component. Change class names, not words.
4. Heading tags stay. The page outline reads `main h1, main h2`. Restyle a heading with classes; never change `h2` to `div` or `h3` to `h2`.
5. Keep every `id`, `data-*` attribute, `aria-*` attribute, `role`, and localStorage key.
6. No new hue. Use the Tailwind tokens (`ink`, `gold`, `gain`, `loss`, `white` with opacity) and `lib/chartTheme.ts`.
7. No em dash (U+2014) anywhere. Do not touch U+2212 minus signs in labels.
8. Every metric label stays a clickable `MetricTerm`. Every "How this works" link stays.
9. Do not reinstate removed chrome: no unit sublabels or footers on the two shared matrices, no answered counters, no header date or API badge.
10. Do not change number glyphs: keep each minus sign, "x" or "×", and each missing-data word as the code prints it today.

## What to change

| Area | Rule |
|---|---|
| Panels | Flat. No `shadow-*` (except `shadow-gold` ring), no `backdrop-blur`, no gradient, no glow. Radius `rounded-sm`. A panel inside a panel loses its own border and background; separate with a hairline `border-t border-white/[0.06]` instead. |
| Padding | Data panels `p-3` to `p-4` (was `p-6 md:p-8`). Gaps between panels `gap-3` or `gap-4`. Vertical rhythm between sections `space-y-6` at most. |
| Page title | One `h1` per page through `SectionHeader` (already compact). |
| Section heading | Add class `section-h` to the existing `h2` or `h3` and remove `font-display` and the `text-xl/2xl/3xl` size from it. Result: small uppercase gold label. |
| Eyebrow above a heading | When an `.eyebrow` only repeats or decorates the heading below it, keep the text and put both on one line (`flex items-baseline gap-2`). Do not delete the text. |
| Big numbers | No figure above `text-2xl`. Headline values use `font-mono text-xl` or `text-2xl`. Remove watermark numerals only if they are `aria-hidden` decoration. |
| Text size | Body 13 to 14px (`text-[0.8125rem]` or `text-sm`). Nothing below 11px (`text-[0.6875rem]`). Raise any `text-[0.6rem]`, `text-[0.65rem]`, `text-[10px]` to `text-[0.6875rem]`. |
| Tables | Wrapper `tbl-wrap`, table `tbl`, numeric `th` and `td` get `num`, first column `tbl-pin` on wide tables, `tbl-sticky` where the wrapper has a max height. Remove the per-cell padding, border, and font-size classes that `tbl` now supplies. Numbers right-aligned, never centered. Keep `scope="col"` or add it to each header `th`, and `scope="row"` on row headers. |
| Negative and positive | Class `neg` or `pos` (or the existing `text-loss-strong` / `text-gain-strong`). Text uses the `-strong` shade; lines and borders use the base shade. |
| Missing data | Class `na` on the cell. Keep the word as printed. |
| Projected periods | A period column that holds projected or consensus figures gets class `est` on its header and cells (italic). Do not rename the label. |
| Charts | Colors from `lib/chartTheme.ts` (`CHART`, `CHART_SERIES`) in place of local constants and hex literals. Line width `CHART.line`. No area gradient fill, no drop shadow. Dots only on hover (`dot={false}`, keep `activeDot`). Axis tick text stays mono 11px. Keep every series, axis, reference line, and tooltip. |
| Icons | Keep icons that are the only content of a button or carry meaning. An icon that only decorates a heading may shrink to 14px; do not delete it if a test or tour targets it. |
| Motion | No entry animation. Keep loading skeletons and the transitions on open and close. |
| Focus | Inputs, selects, and custom controls show the gold focus ring. Never `outline-none` without a replacement ring. |
| Buttons | `btn-gold`, `btn-outline`, `btn-ghost`. Compact size inside data panels: `px-3 py-1.5 text-xs`. |

## Verify

From `frontend/`:

```bash
./node_modules/.bin/tsc -p tsconfig.app.json --noEmit
./node_modules/.bin/vitest run
```

Both pass before a slice is done. Two tests read exact source text in `QuestionField.tsx` and `MetricBlock.tsx`; if one fails, restore the string it reads.
