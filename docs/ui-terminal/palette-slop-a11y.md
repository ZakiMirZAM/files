# IntrinsicFinEd frontend: palette, slop, and accessibility audit

Goal: a presentation-only restyle that reads like a financial analysis terminal, with the color scheme fixed (no new hue; consolidate near-duplicates; tints and shades allowed). This audit is read-only against the working tree of `C:\Users\Zaki_Mir\Downloads\files\frontend` on 2026-12-06.

Scope: 347 `.ts/.tsx` files under `src/` (receipts folders and `*.test.ts` excluded), `src/index.css`, `tailwind.config.js`, `index.html`.

Helper scripts and raw outputs are in this folder:
- `scan.py` writes `colors.txt` (Tailwind color classes, hex and rgba literals) and `slop.txt` (pattern counts with file and line).
- `nested.py` writes `nested_a11y.txt` (nested cards, clickable non-buttons, tables, `th` scope, `outline-none`).
- `inputs.py` writes `inputs.txt` (text controls with no focus style).
- `contrast.py` writes `contrast.txt` (WCAG ratios, alpha-composited over the real stacked surface).

Counts come from regex scans. Each count marked "heuristic" was spot-checked by hand, and false positives are called out where found.

---

## Theme facts

- **Modes:** dark only. `index.css:7-9` sets `:root { color-scheme: dark }`. `html, body, #root` get a hard-coded `#0a0f1e` (`index.css:11-15`). There are 0 `dark:` variants, no `prefers-color-scheme`, no `data-theme`, and no theme toggle. The only light styling is the offscreen PDF export (`index.css:340-432`, `.pdf-export-root`), which is print output, not a UI mode.
- **Color source of truth:** `tailwind.config.js` `theme.extend.colors` (ink, gold, gain, loss, primary, secondary). There are no CSS custom properties: every color is a Tailwind token, a raw hex, or an rgba literal. Charts duplicate the tokens as JS constants in 11 files (`const GOLD = "#c9a84c"` and similar).
- **Fonts:** all three load through a Google Fonts `@import` at `index.css:1`, with preconnect in `index.html:13-14`.
  - Playfair Display (500/600/700 plus italics) is `font-display`, used 209 times, on every page h1 and on 54 `text-2xl` section h2s.
  - DM Sans (300 to 700) is `font-sans` and the body default (`index.css:18`).
  - JetBrains Mono (400/500) is `font-mono`, used 436 times. It is redeclared as a component class at `index.css:73`.
- **Tabular numerals:**
  - 64 `tabular-nums` class uses, almost all in `components/individual/*` (PeGrowthSection 7, ComparisonSection 6, DefinitionPanel 4). Only 3 sit in `pages/*`, all in SectorRotation.
  - `.stat-num` sets `font-feature-settings: "tnum","lnum"` (`index.css:174`).
  - Recharts axis ticks, labels and text get `font-variant-numeric: tabular-nums` (`index.css:305,309-312`).
  - Gap: numbers set in DM Sans without `font-mono` or `tabular-nums` have proportional figures. That covers most tables on the sector, industry, economic and dashboard pages, so their columns do not align.
- **Possible double CSS load:** `index.css` is linked in `index.html:8` and also imported by `main.tsx:4`. This is unverified, see Unresolved.

---

## Task 1: Color tokens

### 1a. Tokens defined in `tailwind.config.js`

| Token | Value | Use count in tsx (class uses) | Role |
|---|---|---|---|
| ink-900 | #06091a | 28 (`bg-ink-900` 16, `/95` 8, `/85` 2, `/60` 1, text 1) | Sidebar, popovers, sticky strips, select bg |
| ink-800 | #0a0f1e | 62 (`bg-ink-800` 53; `text-ink-800` 3 on gold) | App surface (= body bg), text on gold buttons |
| ink-700 | #10172b | 0 direct; used only inside `.panel` (`bg-ink-700/60`) | Card surface |
| ink-600 | #172040 | **0** | Unused |
| ink-500 | #1f2a4d | **0** | Unused |
| gold (DEFAULT) | #c9a84c | 870 (text-gold 312; borders /5 to /60 about 320; bg /5 to /70 about 120; ring /40 to /60 about 20) | Accent, eyebrow labels, primary CTA, all borders, focus ring, chart series 1 |
| gold-soft | #d9b85c | 3 (plus hover in `.btn-gold`, plus 7 JS constants) | Hover accent, chart series 2 |
| gold-mute | #a98e3a | 0 classes (1 JS literal, PortfolioDashboard) | Chart slice |
| gold-ghost | rgba(201,168,76,.18) | 2 | Translucent gold fill |
| gold-ink | #3a2f10 | **0** | Unused |
| gain (DEFAULT) | #7fb87c | 52 | Positive (text 19, borders, charts) |
| gain-strong | #9dd093 | 50 | Positive text (49) |
| gain-ghost | rgba(127,184,124,.12) | 15 | Positive chip fill |
| loss (DEFAULT) | #c87672 | 79 | Negative (text 35, borders) |
| loss-strong | #df8884 | 66 | Negative text (65) |
| loss-ghost | rgba(200,118,114,.12) | 19 | Negative chip fill |
| primary / primary-hover | = gold / gold-soft | 0 direct | Duplicate alias |
| secondary | rgba(255,255,255,.5) | 0 direct | Duplicate of `white/50` |
| boxShadow.gold | gold ring plus 32px gold glow | 1 (LivePrice.tsx:196) | Glow |
| boxShadow.panel | inset gold hairline plus 48px drop | 2 direct, plus every `.panel` | Card shadow |

### 1b. CSS-only colors (`src/index.css`)

| Value | Where | Role |
|---|---|---|
| #0a0f1e | `:14` body bg; `:320` recharts tooltip bg | Surface (= ink-800) |
| rgba(255,255,255,.86) | `:19` body text | Default text (a 20th white step, see 1e) |
| rgba(201,168,76,.12) | `:25` `* { border-color }` | Default border |
| rgba(201,168,76,.35) | `:29` selection; `:165` divider; `:321` tooltip border | Accent alpha |
| rgba(201,168,76,.18/.32) | `:42,46` scrollbar | Accent alpha |
| rgba(201,168,76,.6) | `:63` base focus outline | Focus |
| rgba(255,255,255,.06) and gold .10/.30 | `:92-99` `.shimmer` | Skeleton |
| rgba(255,255,255,.55) | `:302` chart tick text | Axis text |
| rgba(201,168,76,.08) | `:314` chart grid | Gridline |
| #c9a84c / rgba(255,255,255,.85) | `:328,333` tooltip label and item | Tooltip text |
| #1f2937 #0a0f1e #e5e7eb #8a6d2f #4b5563 #f3f4f6 | `:344-412` PDF export only | Print palette (leave alone) |

### 1c. Raw hex and rgba literals in tsx/ts (not via tokens)

Full list with files is in `colors.txt`. Grouped by role:

| Color | Uses | Where | Role | Status |
|---|---|---|---|---|
| #c9a84c | 20 | 18 files (JS `GOLD` const in 11) | Chart series 1, SVG | Token dup |
| #d9b85c | 7 | 7 files | Chart series 2 | Token dup |
| #7fb87c / #c87672 | 7 / 6 | MetricBlock, Sparkline, ValuationCard, ProfitPool, UsesOfCash, Portfolio | Up/down chart | Token dup |
| #9dd093 / #df8884 | 2 / 3 | DefinitionChart, ValuationCard, CommoditiesGrid | Up/down chart (strong) | Token dup |
| #0a0f1e | 6 | App, LandingPage, Logo, DefinitionChart, MiniChart | Surface | Token dup |
| **#10131f** | 5 | PolicyCard:131, ValueSystemSection:57,101, ShareReturnCurve, BubbleChart | Select and tooltip bg | Off-token near ink-800/700 |
| **#15161a** | 4 | FedModelSection:168, SectorPriceChart:112, PortfolioDashboard:390,449 | Tooltip bg (neutral grey, not navy) | Off-token |
| **#0d1120** | 2 | AxisSelector:37,55 | Select bg | Off-token |
| **#0b0d10** | 1 | FilingReader:66 | Fullscreen dialog bg | Off-token |
| rgba(10,15,30,.7/.92) | 3 | LandingPage | Nav and card bg | = ink-800 alpha |
| rgba(6,9,26,.72) | 1 | tour/Spotlight:17 | Scrim | = ink-900 alpha |
| **rgba(212,175,55,…)** (#d4af37) | 3 | forces/ForcesRadar | Radar stroke and fill | **Second gold**, off-token |
| #7c93d6, #7c9fd6, rgba(124,147,214,…) | 1, 1, 3 | HeroLiveData:20, FedModelSection:26, LandingPage aurora | Blue series (Treasury, indigo) | Near-dup blues |
| #8fa8c9, #9aa5c9 | 3, 1 | groupmap/palette, ProfitPool, ValueSystem:106 | Steel-blue series | Near-dup blues |
| #6f9dc4, #6f9fce | 1, 1 | UsesOfCash:32, PortfolioDashboard:38 | Blue series | Near-dup blues |
| #b6a3d1, #a892c9, #b98ac9, #b98fcf | 1 each | palette, ProfitPool, UsesOfCash, Portfolio | Violet series | Near-dup violets |
| #c9b38c, #c9b48f | 1 each | palette, ProfitPool | Sand series | Duplicates |
| #7fc2c2, #72a8a0 | 1 each | palette, ProfitPool | Teal series | Near-dup |
| #c98fae | 1 | ProfitPool:27 | Rose series | Single use |
| #c9705c | 1 | HeroLiveData:21 (`CLAY`) | Series | Near-dup of loss #c87672 |
| #e5e7eb | 1 | MetricBlock:548 (stroke) | Light-grey line | Off-palette Tailwind gray-200 |
| #ffffff / #fff | 7 | BubbleChart, Logo, LandingPage, LegalLayout | Text and SVG | White |
| rgba(255,255,255,x) | ~95, 40+ distinct alphas (.01 to .92) | Charts, LandingPage, HeroLiveData | Grid, axis, text | Alpha sprawl |
| rgba(201,168,76,x) | ~50, 25+ distinct alphas | Landing, Auth, Dashboard, charts | Glow and tint | Alpha sprawl |
| rgba(127,184,124,${a}) / rgba(200,118,114,${a}) | dynamic | ForecastSection, sectorMetrics.ts, reverseBreakeven.ts | Heatmap tint | Fine (tint of token) |
| rgba(201,168,76,${…}) | dynamic | PeGrowthSection | Heatmap tint | Fine |

**Off-palette Tailwind classes (2):** `text-red-300/80` at `components/ReadingPicker.tsx:453` and `text-amber-300/80` at `components/simulator/TradeTicket.tsx:305`. Map them to loss-strong and gold-soft.

### 1d. Tailwind class use by family

`white` 1684, `gold` 875, `loss` 164, `gain` 117, `ink` 90, `black` 8, `red` 1, `amber` 1. No other Tailwind palette (slate, emerald and so on) is used. The class layer is already disciplined. Sprawl lives in alpha steps and JS literals.

### 1e. Alpha ladders (the main sprawl)

- **Text white**, 19 steps: 100 (285), 90 (30), 85 (99), 80 (85), 75 (45), 72 (1), 70 (105), 65 (19), 60 (74), 55 (128), 50 (95), 45 (107), 40 (205), 35 (69), 30 (45), 25 (11), 20 (10), 15 (3), 12 (2). Body default .86 makes a 20th.
- **bg-white**, 11 steps: .012, .015, .02, .03, .04, 5, .06, 10, 15, 25, 100.
- **border-white**, 10 steps: .04, .05, .06, 5, .12, 10, 15, 20, 25, 30.
- **border-gold**, 12 steps: 5, 10, 12 (default), 15, 20, 25, 30, 40, 45, 50, 60, 100.
- **bg-gold**, 12 steps. **text-gold**, 12 steps.

### 1f. Near-duplicate groups to consolidate

1. **Surfaces.** #06091a, #0a0f1e, #10172b and their alphas, plus off-token #10131f, #0d1120, #0b0d10, #15161a and rgba(10,15,30,…). Fold into ink-900/800/700. #15161a is the only neutral grey-black among them, which makes tooltips read a different hue from the navy surfaces. ink-600/500 are unused and can be deleted or repurposed as raised-surface shades.
2. **Gold.** #c9a84c vs rgba(212,175,55) (#d4af37, ForcesRadar) vs the `primary` alias. gold-ghost (.18) sits next to `bg-gold/15` and `/20`. gold-ink is unused.
3. **Positive and negative.** gain #7fb87c vs gain-strong #9dd093, and loss #c87672 vs loss-strong #df8884, are used interchangeably for text (gain 19 and strong 49; loss 35 and strong 65). Pick one text shade each (strong) and keep DEFAULT for strokes and borders. #c9705c (HeroLiveData `CLAY`) becomes loss.
4. **Blue chart series.** Seven blues (#7c93d6, #7c9fd6, rgba(124,147,214), #8fa8c9, #9aa5c9, #6f9dc4, #6f9fce). These are existing hues, so two are enough, for example #8fa8c9 and #6f9fce.
5. **Violet.** #b6a3d1, #a892c9, #b98ac9, #b98fcf become one.
6. **Sand.** #c9b38c and #c9b48f become one.
7. **Teal.** #7fc2c2 and #72a8a0 become one.
8. **Chart palettes.** Three separate categorical palettes (groupmap/palette.tsx:9-14, ProfitPoolChart.tsx:20-27, PortfolioDashboard.tsx:38, plus UsesOfCash:30-35) can become one shared `SERIES` array in one module. 11 files redeclare `GOLD`.
9. **White text alphas.** Collapse 19 steps to 4 roles: primary 90, secondary 70, tertiary 55, and a disabled or decoration 35 that never carries information. Also 3 bg steps (.02, .04, .08) and 2 border steps (.06, .12). `secondary` (white/50) in the config is a dead alias.
10. **Gold border alphas.** Collapse 12 steps to 3: hairline 12, emphasis 30, active 60.
11. **#e5e7eb** in MetricBlock:548 becomes white/85.

---

## Task 2: "AI slop" audit

### Signed-in app (`/app/*`), ranked by impact

| # | Finding | Evidence (file:line) | Count | Why it reads as slop |
|---|---|---|---|---|
| 1 | **Every card is a glass panel.** `.panel` = `bg-ink-700/60` + `backdrop-blur-sm` + `shadow-panel` (24-48px drop) | `index.css:78-80`; class used at ~125 sites in ~100 files | One rule, sitewide | Glassmorphism plus soft drop shadow on every data card. A terminal uses flat opaque fills and 1px rules. Highest leverage: a one-line fix. |
| 2 | **Oversized serif page titles with entrance animation** | `components/SectionHeader.tsx:14-17` (`text-4xl md:text-5xl font-display`, `mb-10`, `animate-fade-up`) on 13 pages | 13 pages | Marketing hero type inside a data app. It wastes about 120px above the fold on each page. |
| 3 | **Hero-sized numbers and decorative watermark numerals** | `LivePrice.tsx:136` (price `text-5xl md:text-6xl` serif); `MetricBlock.tsx:319` (`text-5xl md:text-6xl text-gold/15` metric-number watermark); `MetricBlock.tsx:353` and `index.css:172-175` `.stat-num` (`text-3xl md:text-4xl` serif); `DcfLabPanel.tsx:449` (`text-4xl`) | 6 sites | Serif display figures. Terminal figures are mono, tabular and compact. The watermark numeral is pure decoration. |
| 4 | **Display serif on 209 headings** | `font-display` 209 uses; 54 `font-display text-2xl` h2s (ValuationCard:29, LivePrice:110, MetricBlock:340, …) | 209 | Editorial Playfair styling, not an analysis screen. Moving h2/h3 to DM Sans semibold is a restyle only. |
| 5 | **Entrance animation on every card** | `animate-fade-up` 56 uses in 43 files; staggered delays at `pages/Dashboard.tsx:105-106`; `animate-pulse` live dot `LivePrice.tsx:104` (9 pulse total); `hover:-translate-y-0.5` Dashboard:105; `.btn-gold hover:-translate-y-px` index.css:110 | 56 + 9 | Flourish. Data appears late and moves. Reduced motion is respected (index.css:268-276). |
| 6 | **Low-density padding on data cards** | `panel p-6 md:p-8` at LivePrice:64,104, MetricBlock:314, ValuationCard:24, ValuationSection:113,154,204; Dashboard stage cards `p-8` plus a 48px icon tile (Dashboard:105-110); `main p-4 lg:p-8` (AppShell:220); `mb-10`/`mb-12` 20 uses; `space-y-6/8` 23 uses; sidebar logo `p-6` (AppShell:96) | 63 large-padding hits in 31 files (`slop.txt`) | Fewer rows per screen. Terminal density wants p-3/p-4 and 12-16px gaps. |
| 7 | **Eyebrow kicker above every title** | `.eyebrow` (index.css:140-142, gold uppercase 0.65rem tracked) used 120 times; 132 `uppercase tracking-*` | 120 | The "EYEBROW / Big Title" template pattern. In a terminal a single label row does the job. |
| 8 | **Gradients inside the app** | `pages/Dashboard.tsx:150` (GettingStarted panel), `:195` (QuoteOfTheDay panel); `.divider-gold` gradient hairline `index.css:161-169` | 3 | Gold-wash cards on the home screen. |
| 9 | **Decorative icons** | Dashboard stage icon tiles plus `ArrowUpRight` (Dashboard:109-112); oversized `Quote` watermark glyph `w-28 h-28 text-gold/[0.06]` (Dashboard:199-203); `Compass` tile (Dashboard:154-156); **`Sparkles` on 10 AI buttons** (AiPanel:414, ComparisonSection:212, EventsSection:233, NormalizedEarningsSection:169, AiDeckGenerator:192, DecksTab:119, TestBuilder:265, MetricTrendQuestion:144, QuestionField:124, SelectionExplainButton:109) | ~16 | Sparkles is the stock AI icon. The tiles and watermark carry no meaning. Keep TrendingUp/Down next to the change figure, since that helps colorblind users (see Task 3). |
| 10 | **Glow shadows** | Colored glow on change chips `shadow-[0_0_24px_-12px_rgba(127,184,124,0.6)]` and the loss twin (MetricBlock:648-649); `shadow-gold` glow on the 52-week range dot (LivePrice:196); `shadow-lg shadow-black/20` on the sticky ranked strip (SectorRotation:319). Popover shadows are legitimate: SourcePanel:67, SelectionExplainButton:107, TradeTicket:197, ToolbarDropdown:45, HelpMenu:67, HelpBadge:133, PageTOC:171,191 | 3 decorative, 9 popovers | Glows read as neon. Popovers can keep a small, tighter shadow. |
| 11 | **Backdrop blur on chrome** | Sidebar `bg-ink-900/95 backdrop-blur-md` (AppShell:90); header `bg-ink-800/90 backdrop-blur-md` (AppShell:167); PageTOC:171,191; SectorRotation:319; AiPanel:398; DefinitionPanel:218; NotebookPanel:41; TradeTicket:195; SourcePanel:67 | 11 in app | At 90-95% opacity the blur is invisible but costs GPU. Make these opaque. |
| 12 | **Cards nested in cards** (heuristic, spot-checked) | 47 in 22 files: PolicyCard:103,113,125,150,161; MetricBlock:643,685,716,800; LeverageRoeSection:170,182,194,227; LifecyclePanel:75,79,85,89; DupontSection:52,62,90; EventsSection:101,192,203; ReportPage:182,209,242; ValuationCard:59,76; ForecastSection:441,757; StudyTab:305,332; TestRunner:268,483; TradeTicket:265,290; full list in `nested_a11y.txt` | 47 | Box-in-box framing. Inner groups should be divided by rules or spacing, not by a second bordered and filled box. |
| 13 | **Pills and round toggles** | `rounded-full` 25 uses, mostly legitimate dots, toggles and progress tracks (SectorRotation:352,358; LivePrice:104,194,196). True pill badge: HelpBadge:108. Large card radii are essentially absent (`rounded-xl` 1, `rounded-lg` 1; 142 `rounded-sm`) | Low | Already terminal-like. No action beyond HelpBadge. |
| 14 | **Off-palette states** | `text-red-300/80` ReadingPicker:453; `text-amber-300/80` TradeTicket:305 | 2 | Hue leak. Map to loss-strong and gold-soft. |
| 15 | **Emoji** | Only `⚠` in `lib/mockData.ts:127` (`MOCK_BANNER`). It is passed as a `subtitle`, which `SectionHeader` no longer renders (SectionHeader.tsx:6-8), so it is likely invisible | 1 | Negligible. |
| 16 | **Centered layouts** | `text-center` in 22 files. These are empty, loading and error states (LoadingState, ErrorBoundary:38-41, CompanyNotFound:29) and the change chips (MetricBlock:646). No marketing-style centered hero inside `/app` | Low | Acceptable. |
| 17 | **Footer and chrome** | `© 2026` footer at `text-white/30` (AppShell:224); Dashboard QuoteOfTheDay serif blockquote `text-xl md:text-2xl` (Dashboard:209) | 2 | Minor. |

### Public landing page (`/`, LandingPage.tsx, 593 lines, 72 inline `style={{}}` blocks; plus HeroLiveData, AuthPage, LegalLayout, PublicGuide)

Ranked:
1. **Aurora background.** Three 38-46vw radial-gradient blobs, `filter: blur(70px)`, animated drift 22-32s, tinted gold, blue rgba(124,147,214) and green (LandingPage.tsx:160-169).
2. **Blurred gold orb.** 320px circle with `blur(90px)` (LandingPage.tsx:457). Gradient CTA panel (LandingPage.tsx:454). Radial vignettes (LandingPage.tsx:389, 552). Bottom fade (LandingPage.tsx:284).
3. **Interactive glow and shine.** Mouse-follow radial glow on step cards (LandingPage.tsx:181, 319). Shine sweep on `.btn-gold::after` (LandingPage.tsx:187).
4. **Glass cards and nav.** Founder card with gradient fill and glow shadow (LandingPage.tsx:216). HeroLiveData glass card with gradient, 80px shadow and `backdrop-filter: blur(8px)` (HeroLiveData.tsx:256-257). Nav that blurs on scroll (LandingPage.tsx:228).
5. **Marquee ticker.** Infinite scroll at 32s (LandingPage.tsx:193-194).
6. **Hero type and watermarks.** Hero h1 `clamp(2.5rem, 5.5vw, 4.5rem)` (LandingPage.tsx:260). Section h2s at clamp up to 3-3.75rem (LandingPage.tsx:308, 348, 421, 496, 557). Watermark step numbers at 3rem, white/.05 (LandingPage.tsx:326). Large type is fine for a landing page, but it is the same serif display face.
7. **Gradient hairlines.** LandingPage.tsx:340, 376, 384, plus AuthPage.tsx:31, 36 radial gradients.
8. **Token bypass.** 72 inline style blocks hard-code colors instead of using tokens, which is where most rgba alpha sprawl comes from.
9. **Reduced motion** is handled (LandingPage.tsx:123, 210-211; HeroLiveData.tsx:218, 302).

Public legal and guide pages also use the 4xl/5xl serif h1 (LegalLayout.tsx:41, PublicGuide.tsx:42) and translucent blurred chrome (LegalLayout.tsx:26, PublicGuide.tsx:24).

---

## Task 3: Accessibility within the fixed palette

### 3a. Contrast (WCAG 2.x)

Ratios are alpha-composited over the real surface (`contrast.py`). The thresholds are AA 4.5:1 for normal text, 3:1 for large text and non-text UI.

| Text | on body #0a0f1e | on `.panel` | on `panel-soft` | on `bg-gold/15` chip | on `loss-ghost` |
|---|---|---|---|---|---|
| white/20 | 1.82 FAIL | 1.85 FAIL | 1.86 FAIL | 1.91 FAIL | 1.91 FAIL |
| white/25 | 2.19 FAIL | 2.24 FAIL | 2.24 FAIL | 2.27 FAIL | 2.27 FAIL |
| white/30 | 2.65 FAIL | 2.66 FAIL | 2.67 FAIL | 2.68 FAIL | 2.70 FAIL |
| white/35 | 3.18 large only | 3.19 | 3.20 | 3.15 | 3.22 |
| **white/40** | **3.80 large only** | 3.81 | 3.82 | 3.67 | 3.77 |
| white/45 | 4.51 (just passes) | 4.51 | 4.52 | 4.26 large only | 4.43 large only |
| white/50 | 5.31 | 5.29 | 5.31 | 4.87 | 5.13 |
| white/55 | 6.22 | 6.13 | 6.14 | 5.58 | 5.89 |
| white/70 | 9.54 | 9.26 | 9.27 | 8.13 | 8.78 |
| gold | 8.35 | 8.01 | 8.04 | 6.61 | 7.34 |
| gold/70 | 4.58 | 4.50 | 4.51 | 3.99 large only | 4.29 large only |
| gold/50 | 2.90 FAIL | 2.88 FAIL | 2.88 FAIL | 2.73 FAIL | 2.85 FAIL |
| gain | 8.23 | 7.89 | 7.91 | 6.51 | 7.23 |
| gain-strong | 10.80 | 10.36 | 10.39 | 8.54 | 9.49 |
| loss | 5.72 | 5.49 | 5.50 | 4.52 | 5.02 |
| loss-strong | 7.27 | 6.97 | 6.99 | 5.75 | 6.38 |

Other pairs:
- ink-800 on gold (`.btn-gold`) is 8.35, and 9.96 on hover. Both pass.

Failures, in order of reach:
1. **345 text uses below 4.5:1.**
   - The counts are `text-white/40` 205, `/35` 69, `/30` 45, `/25` 11, `/20` 10, `/15` 3 and `/12` 2.
   - 172 of those lines also use tiny type (`text-[0.6-0.7rem]` or `text-xs`), so they cannot qualify as large text.
   - Examples:
     - `.label` `text-white/40` (index.css:144, used sitewide)
     - MetricBlock:652 (`text-[0.65rem] text-white/40`)
     - MetricBlock:324 (`text-[0.65rem] text-white/35`)
     - LivePrice:116 (`text-[0.7rem] text-white/40`)
     - AppShell:224 footer `text-white/30`
     - Dashboard:215 `text-white/35`
   - Fix within the palette: raise the floor to white/55 for any text that carries information.
2. **Tiny type compounds it.** There are 116 `text-[0.7rem]` (11.2px), 103 `text-[0.65rem]` (10.4px), 7 `text-[0.6rem]` (9.6px) and 4 `text-[0.62rem]`. `.eyebrow` is 0.65rem.
3. **`gold/50` and dimmer used as text.** Examples: `text-gold/50` 4, `/40` 2, `/25` 1, `/20` 2. `text-gold/70` (30 uses) fails on gold and loss chips.
4. **Placeholders.** `placeholder-white/30` in `.field` (index.css:126) is 2.70:1, and `placeholder-white/25` in `.textarea` (index.css:133) is 2.25:1.
5. **Non-text contrast (1.4.11).**
   - The `btn-outline` focus ring `ring-gold/40` (index.css:115) is 2.25:1 and fails.
   - `btn-ghost` uses `ring-1 ring-gold/40`, which is 1px and 2.25:1 (index.css:120).
   - The base outline gold/60 passes at 3.67.
   - Field borders `border-gold/15` and the default `gold/12` (about 1.2:1) make input boundaries effectively invisible.
6. **Gain vs loss differ mostly by hue.** The lightness ratio is 1.44 (1.49 for the strong pair), so red-green colorblind users depend on the sign, arrow icon, or text. Keep the `+`/`−` signs and TrendingUp/Down icons, and never encode direction by color alone, for example in the heatmap tints in `lib/sectorMetrics.ts` and ForecastSection.

### 3b. Focus-visible

- **Base ring exists.** `index.css:56-66` gives `a`, `button`, `summary`, `[role=button]`, `[role=tab]` and `[tabindex]` a 2px gold/60 inset outline. Buttons and deck controls are covered unless they opt out. **It does not cover `input`, `select` or `textarea`.**
- **11 text controls have no focus style at all.** They are not `.field`, have no `focus:` class, and many set `outline-none`:
  - HeadToHeadSection.tsx:153, 167. These are false positives: `selectCls` at :136-137 has `focus:border-gold/60`.
  - PeerRankingTable.tsx:250/259 (`outline-none`, transparent bg)
  - RelationshipMapPanel.tsx:292, 301 (`inputCls`, not inspected)
  - DcfLabPanel.tsx:395
  - groupmap/AxisSelector.tsx:33, 51
  - notebook/NoteEditor.tsx:146
  - notebook/NoteList.tsx:137/149 (`outline-none border-0`)
  - SectorRotation.tsx:477/487 (`outline-none`, `border-transparent`)
- **Removed indicators with no replacement:**
  - `learn/ChatList.tsx:60` (`focus:outline-none` on the search input)
  - `ReadingPicker.tsx:500, 522` (`focus:outline-none` on **radio inputs**, so the reading picker has no keyboard focus cue)
  - `notebook/NoteEditor.tsx:44` (tiptap editor `focus:outline-none`, which is acceptable as a text caret context)
  - HelpBadge.tsx:133 and TourPopover.tsx:74 are `tabIndex={-1}` dialog containers, which is fine.
- **Weak rings.** `.btn-outline` and `.btn-ghost` override the base outline with `ring-gold/40` (2.25:1). `.field` focus is `ring-gold/15` plus `border-gold/60`, which is borderline.

### 3c. Tables

- **42 `<table>` elements; only 2 have `<caption>`** (CompanyScorecardTable.tsx:125, SectorMetricsTable.tsx:62) and none has `aria-label`. All files are listed in `nested_a11y.txt`. The main ones are SectorRotation.tsx:292 and 402, ValuationCard.tsx:297, Sp500ValuationPanel.tsx:101, HeadToHeadSection.tsx:279, PortfolioDashboard.tsx:305, ComparisonSection.tsx:122, PeGrowthSection.tsx:277, 336, 388 and 425, ReverseDcfSection.tsx:80 and 137, and Markdown.tsx:325.
- **71 of 161 `<th>` lack `scope`:** SectorRotation 10/11, ReverseDcfSection 8/10, ComparisonSection 7/7, PortfolioDashboard 7/7, KeyPlayersPanel 6/6, Sp500ValuationPanel 4/4, ValuationCard 4/4, LeverageRoeSection 4/4, DupontSection 3/3, EquityModelsSection 3/3, ResidualIncomeSection 3/3, Skeletons 3/3, HeadToHead 2/2, ValueChainTable 2/2, ForecastSection 2/8, ImportPanel 2/2, Markdown 1/1.

### 3d. Clickable non-buttons

- **No confirmed violations.** The scan flagged two, SectorMetricsTable.tsx:168 (`<td role="button" tabIndex={0} onKeyDown>`) and DefinitionsBlock.tsx:132 (`<span role="button" tabIndex={0} onKeyDown>`). Both are handled correctly; the key handler sat outside the scan window. No `cursor-pointer` div or span without a button role was found.
- The mobile scrim `div onClick` at AppShell.tsx:160 has no role, which is acceptable because Escape and the close button exist (unverified).

---

## Unresolved

- **Nested-card and input scans are indentation heuristics.** Counts may be off by a few. HeadToHead selects were confirmed as false positives. `RelationshipMapPanel` `inputCls` was not opened.
- **Contrast assumes the surface stack body → panel.** Text inside nested cards on `bg-white/[0.03]` over `.panel` differs by under 1%. Chart text inside SVG uses rgba literals: axis ticks at .55 pass, and `UNCLASSIFIED_COLOR` .35 (groupmap/palette.tsx:20) fails if used for labels.
- **Possible double CSS load** (index.html:8 `<link>` plus main.tsx:4 `import`). Whether Vite dedupes it in the build was not checked, because building was out of scope.
- **Rendered appearance was not checked.** There were no screenshots, by design, since the task was read-only.
