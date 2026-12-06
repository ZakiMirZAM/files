# Financial presentation audit: IntrinsicFinEd frontend

Goal: list how tables, numbers and labels are presented today so a later, presentation-only restyle can make them read like a financial analysis terminal. The hard rule for that later work is that a format change must show the same value. This audit is read only. Nothing in the repo was edited or built.

Scope: `C:\Users\Zaki_Mir\Downloads\files\frontend\src`, 430 `.ts`/`.tsx` files, about 33,500 lines of `.tsx`. Test files, `receipts/`, `review-receipts/`, `__fixtures__/` and `generated/` are excluded from counts. Counts come from the scanner `scan.mjs` in this folder (`node scan.mjs <src> <section>`; sections: helpers, adhoc, digits, missing, colors, tables, tableprops, grids, tabnums, charts, chartprops, headings, eyebrows, count, grep). Where a count says "measured" it came from the scanner. Where it says "inferred" it came from reading code.

Pages referred to below: Economic (`pages/EconomicPage.tsx`), Sector detail (`pages/SectorDetail.tsx`), Industry picker (`pages/IndustryPicker.tsx`), Industry detail (`pages/IndustryDetail.tsx` plus `components/industry/*`), Individual (`pages/IndividualPage.tsx` plus `components/individual/*`), Sector rotation (`pages/SectorRotation.tsx`), Simulator (`components/simulator/*`), Credit and Banking (`pages/CreditBankingPage.tsx`, via `MetricBlock`).

---

## Ranked findings (impact on an analyst reading the page)

1. **Three decimals is the house default, and it is everywhere.** 91 of the 165 `.toFixed(` calls in `.tsx` use 3 decimals (measured: 3→91, 1→23, 0→20, 2→13, variable→17, 4→1). The shared defaults are also 3: `formatPercent`, `formatNumber`, `formatPerShare` (`lib/format.ts:78-94`), `formatMetricValue` (`lib/metricFormat.ts:7-28`), `formatSectorValue` (`lib/sectorMetrics.ts:84-111`), `formatInput` (`lib/valuationStrip.ts:135`). A reader sees "12.345%", "1.234x", "$4.500", "$999.000", "$13.670". A terminal shows "12.3%", "1.23x", "$4.50". **Any reduction in decimals changes the printed value**, so under the hard rule it is an owner decision, not a restyle. Removing only trailing pad zeros ("$4.500" → "$4.50") does not change the value, but it is still a visible precision change. Listed under Unresolved.
2. **The same metric prints with different decimals on different pages, and sometimes in the same table.** ROE is "12.3%" on Industry detail Head to Head (`lib/headToHead.ts:140`, 1 dp) and "12.345%" on Individual DuPont (`components/individual/DupontSection.tsx:10`, 3 dp) and Individual Comparison (`formatSectorValue`, 3 dp). In the Individual FCFF projection table, Operating margin is 3 dp (`ForecastSection.tsx:91`) and Cost of capital in a later row is 2 dp (`ForecastSection.tsx:501`). In `ValuationCard.tsx`, growth is 3 dp (`:217`) and discount and terminal are 2 dp (`:229-230`) on the same card. Full list in section 9.
3. **Numbers in the two main matrices are center aligned.** `SectorMetricsTable.tsx:181` and `CompanyScorecardTable.tsx:268` cells are `text-center`, with centered headers (`SectorMetricsTable.tsx:81`, `CompanyScorecardTable.tsx:144,158`). These are the main tables on Sector detail, Industry picker, Industry detail and the Individual peer ranking (via `PeerRankingTable.tsx:316`). Sector rotation's matrix and weight table also center numbers (`SectorRotation.tsx:305-306,420-426`). Decimal points do not line up down a column.
4. **Two different minus glyphs come out of the formatters.** ASCII "-" comes from `lib/format.ts` (deliberate, pinned by test, `format.test.ts:216`), from `cfFormatters.ts`, and from every bare `toFixed`. U+2212 "−" comes from `metricFormat.ts:16` ($ branch only), from `sectorMetrics.ts:88-111` (every branch), and from `dcfLab.ts:147`, `dcfFormulas.ts:10`, `DcfLabPanel.tsx:68`, `ComparisonSection.tsx:78,88`, `PeGrowthSection.tsx:22`, `MoatDirectionSection.tsx:22`, `ReinvestmentSection.tsx:35,45`, `PositionSection.tsx:183` and `SectorMetricsPanel.tsx:85`. The Individual Comparison table prints "−1.56 pts" (U+2212) in one column and, through `formatInput`, a "-" in the hover. Caution: project CLAUDE.md says U+2212 is load-bearing in about 234 places (definition routing labels such as "− Reinvestment"). Any unification must touch only formatter output, never label strings.
5. **There is no shared table component.** There are 42 `<table>` elements. 39 hold financial data, in 31 files. Only `SectorMetricsTable` and `CompanyScorecardTable` are reused. The Individual "history matrix" (sticky first column, year columns, `font-mono tabular-nums text-right`) is copied by hand into 9 files, and the copies have drifted: cell font sizes 0.7, 0.72, 0.74, 0.76, 0.78 and 0.8rem, year header color `text-white` in some and `text-white/55` in others. 7 financial tables lack `tabular-nums`. None has zebra striping. Only one has a working sticky header.
6. **Missing data has at least 10 spellings.** "n/a" appears 177 times in 54 files. Next to it: "not available" (11), "Not reported" / `NOT_REPORTED` (17 uses), "not reported" (5), "Not meaningful" (`ProfitPoolChart.tsx:30`), "Not reported for this industry", "not set" (`dcfLab.ts`), the empty string (`dcfLab.formatDisplay`), the sentence `NOT_COMPARABLE` ("not comparable, a firm has no data that year", `headToHead.ts:126`), and the `<NotApplicable>` block (12 uses). Head to Head prints "not available" in a table cell where every Individual table prints "n/a". Long phrases widen numeric columns.
7. **Large money figures have about 10 compact ladders with different rules.** Market cap prints "$350B" (`formatSectorValue`, 0 dp at ≥100, 1 dp below) in the scorecard row label, "$350.00B" through `formatCurrency` (2 dp), "$350.0B" through `cfFormatters.usd`, "$350B" through the Simulator's `Intl` compact, and "USD 350.00B" in `ComparisonSection.formatAmount` (currency code plus space). Revenue on KeyPlayers is "$12.3B" with 0 dp for M. ProfitPool has 2 dp for B, 0 dp for M and no K step. The details are in section 1.
8. **Period labels have five formats, and projected years look exactly like actual years.** The formats are "2024" (DuPont, Leverage/ROE, PeGrowth, Vertical, EVA, Forecast, Reinvestment, ValuationCard), "FY2024" (NextTwoYears, MoatDirection), "FY 2024" with a space (SectorMetricsTable, CompanyScorecardTable, HeadToHead, ValueChainTable), "Y1" (EquityModels, ResidualIncome) and "Year 1" (Sp500ValuationPanel). Projection tables (Forecast FCFF, EVA, StoryValuation, ReverseDcfValuation, DcfLab) print future fiscal years in the same style as reported years, with no "E", no italics and no tint. All tables run oldest to newest, left to right or top to bottom, which is consistent. No "TTM" or "LTM" label appears anywhere in `.tsx`.
9. **The multiple suffix is either "x" or "×".** "x" comes from `metricFormat`, `headToHead`, `story`, `valuationStrip`, `MetricBlock`, `CreditAnalysisSection`, `ResidualIncomeSection`, `ReinvestmentSection` and `GroupValuationBadge`. "×" (U+00D7) comes from `sectorMetrics` (default branch), `DupontSection.mult` and `economicSeries`. A P/E prints "18.200×" in the Sector matrix and "18.200x" on the Individual trends grid.
10. **Some number formatting depends on the browser locale.** `SectorPriceChart.tsx:24` and `Sp500ValuationPanel.tsx:15` call `toLocaleString(undefined, …)`, and `LivePrice.tsx:170` calls bare `toLocaleString()`. Everything else is fixed `en-US` or `toFixed`. A browser set to German shows "1.234,56" beside "1,234.56". Also inferred from code: `LivePrice.tsx:137` renders `${quote.price?.toFixed(3)}` after a literal "$", so a null price prints "$undefined".

Lower impact. Section headings come in two sizes for the same role (`h2` `text-2xl` in 41 files, `text-xl` in 12). Uppercase label styles come in 18 combinations. There are 22 hand-rolled KPI tile components. Charts are covered in section 8.

---

## 1. Number formatters

### 1a. Shared library formatters (UI-facing)

| Helper | Location | Signature | Output examples | Decimals | Negative | Missing | Units | Callers (measured) | Tests pin |
|---|---|---|---|---|---|---|---|---|---|
| `moneySign` | `lib/format.ts:11` | `(n) => "-"\|""` | "-" | n/a | ASCII "-" | n/a | n/a | 9 in 7 files | yes, ASCII glyph |
| `compactLadder` | `lib/format.ts:37` | `(v, tiers, mark, below)` | "-$88.58B" | per tier | "-" before mark | none (NaN → "$NaN") | T/B/M/K | 6 in 3 files (format.ts, MetricBlock, UsesOfCash) | yes, full grid incl. NaN, `format.test.ts:57-116` |
| `formatCurrency` | `lib/format.ts:61` | `(v, {compact?})` | "$2.50B", "$1.5K", "$999.000", "$0.000" | T/B/M 2, K 1, below 3 | "-$" | none, takes number | "$" + T/B/M/K | 39 in 21 files: Individual (Forecast 7, ValuationCard 3, Reinvestment 2, DcfLab, EarningsBridge, EVA, ManagementComp, NextTwoYears, NormalizedEarnings, PerShare, ReverseDcfValuation, StoryValuation, ValueLenses, LivePrice), Economic/Credit (MetricBlock 3), lib (reverseBreakeven 4, individualSeries 3, economicSeries, story, surfaceSeries) | yes |
| `formatPerShare` | `lib/format.ts:78` | `(v, digits=3)` | "$4.500", "-$4.500" | 3 (NextTwoYears and Reinvestment pass 2) | "-$" | "n/a" | "$" | 31 in 16 files, all Individual valuation | yes |
| `formatPercent` | `lib/format.ts:83` | `(v, d=3)`, v already ×100 | "2.700%" | 3 | "-" via toFixed | none | "%" | 8 in 6 files (MetricBlock, TreasuryYields, ValuationCard, DefinitionPanel, individualSeries) | via formatUnitValue |
| `formatNumber` | `lib/format.ts:87` | `(v, d=3)` | "334.131", "1.0K", "0.080" | 3, sub-1 keeps 3-4 | "-" | none | K/M/B/T | 9 in 8 files | yes |
| `formatUnitValue` | `lib/format.ts:220` | `(v, unit, seriesName?)` | "2.700%", "40.940x", "$3.05T" | 3 / 2 | "-" | none | %, x, $, $B | 10 in 5 files (ReadingPicker 5, MetricDropdown, HistoricalFinancials, stageContext/units) | yes, every unit |
| `formatSignedPercent` | `lib/format.ts:239` | `(v, d=2)` | "+6.95%" | **2** | "-" | none | % | 1 (ReadingPicker) | yes |
| `formatSignedUnitValue` | `lib/format.ts:244` | `(v, unit, name?)` | "+0.700%" | 3 | "-" | none | per unit | 1 (ReadingPicker) | yes |
| `formatMetricValue` | `lib/metricFormat.ts:7` | `(v, "%"\|"x"\|"d"\|"$")`, % input is a fraction | "12.345%", "1.234x", "45d", "$1.23B", "$4.500" | % 3, x 3, $: T/B 2, M 1, K 0, below 3 | **U+2212** in $ only, "-" in % and x | "n/a" | %, x, d, $ | 13 in 10 files: Individual (EVA, MoatDirection, PeGrowth, MetricsTrends, Position, RivalMoves), lib (individualSeries, peGrowthDeck, stageContext/companySection) | **none** |
| `metricDelta` | `lib/metricFormat.ts:31` | `(values, unit)` | "+1.234pp", "+12%", "+3d" | pp 3, % change **0** | "-" | null | pp, %, d | 1 (MetricsTrendsSection) | none |
| `formatSectorValue` | `lib/sectorMetrics.ts:84` | `(v, unit)`, % input is already ×100 | "12.345%", "−1.56 pts", "18.200×", "$350B", "$13.670", "45d", "3.2 yrs" | % 3, pts 2, × 3, $ big 0 or 1, $ small 3-4, d 0, yrs 1, b 3, # 0, n 3 | **U+2212** | "n/a" | %, pts, ×, $, d, yrs | 19 in 8 files: Sector detail and Industry picker (SectorMetricsTable), Industry detail and Individual peer ranking (CompanyScorecardTable 3), GroupScorePanel 2, SectorMetricsPanel, Individual Comparison 6, DefinitionPanel | pts only (`peerRanking.test.ts:394-395`) |
| `formatFigure` / `formatGap` | `lib/headToHead.ts:140,153` | `(v, "pct"\|"times"\|"months")` | "10.0%", "2.00x", "4.3 months", "+5.0 pts" | pct 1, times 2, months 1 | "-" | "not available" | %, x, months, pts | 6 + 3 (HeadToHeadSection, ValueChainTable) | yes, `headToHead.test.ts:29-39` |
| `formatChainValue` / `formatPair` | `lib/valueChain.ts:58,64` | | "12.3% · 10.1%", "45 days" | 1 / 0 | "-" | "not available" | %, days | ValueChainTable | `valueChain.test.ts` |
| `formatStoryValue` | `lib/story.ts:251` | `(unit, v)` | "12.34%", "1.40x" | **2** | "-" | "n/a" | %, x, $ | 7 in 5 files (Story, StoryValuation, ReverseDcfValuation, reverseBreakeven) | yes, `story.test.ts:243-250` |
| `formatInput` | `lib/valuationStrip.ts:135` | `(unit, v)` | "10.400%", "1.250x" | 3 | "-" | "n/a" | %, x | ValuationSection | yes, `valuationStrip.test.ts:106-111` |
| `formatDisplay` / `formatLab` | `lib/dcfLab.ts:176,184` | `(field, v)` | per-field decimals | field.decimals | **U+2212** | "" / "not set" | field suffix | DcfLabPanel | `dcfLab.test.ts` |
| `formatterFor` | `lib/economicSeries.ts:17` | `(unit)` | "2.700%", "1.234×" | 3 | "-" | none | %, **×**, $ | economic AI context | none |
| simulator set | `lib/simulator.ts:165-227` | `formatUsd`, `formatUsdCompact`, `formatSignedPct`, `formatSignedUsd`, `formatLocalPrice`, `formatShares`, `gainLossClass` | "$1,234.560", "$1.2K", "+6.210%" | 3 / compact 1 | "-" (Intl) | "n/a" | $, % | 16+ in PortfolioDashboard and TradeTicket | **none** |
| industry structure set | `lib/industryStructureFormat.ts:20-166` | `pctFromFraction`, `pctAlreadyPercent`, `num`, `times`, `pointsValue`, `days`, `formatR2`, `marginCell`, `growthCell`, `hhiCell`, `compoundRateFromLog`, `formatTileValue`, `percentileSentence` | "13.0" (no %), "1,806", "13.0%", "13.9% a year", "403 points" | 1 (R² 2, counts 0) | "-" | "not available", "Not reported", "Not reported for this industry" | bare, unit in tile label | 15 importers, all Industry detail plus `industryDecksB`, stageContext | yes, `industryStructure.test.ts` (102 expects) |
| connection set | `lib/cfFormatters.ts:26-133` | `pctFromFraction`, `pctAlreadyPercent`, `points`, `times`, `num`, `usd`, `sharePct`, `compoundFromLog`, `reconcileParts` | "13.0", "-$126.6M", "$2.5T" | 1, usd 1 | "-", strips "-0.0" | "not available" | bare | headToHead.ts, stageContext (AI text) | `dcfAccuracyDisplay.test.ts` |

**Duplicates.** `cfFormatters.ts` and `industryStructureFormat.ts` define the same five functions under the same names (`pctFromFraction`, `pctAlreadyPercent`, `num`, `times`, compound-from-log). The header of `industryStructureFormat.ts:8-9` says this was done on purpose. They differ in one detail: cfFormatters strips "-0.0" and industryStructureFormat does not. `formatMetricValue("$")` and `formatSectorValue("$")` are near copies of each other, with different decimals at B (2 against 1 or 0) and the same U+2212. `formatStoryValue`, `formatInput` and `formatMetricValue` all turn a fraction into a percent, at 2, 3 and 3 decimals.

### 1b. Local helpers inside components (measured: 73 definitions in 39 `.tsx` files)

Every one returns "n/a" for null unless noted. "pct" means `(v*100).toFixed(d)%` from a fraction.

| File:line | Helper(s) | Decimals | Negative | Duplicates |
|---|---|---|---|---|
| `components/AiVerification.tsx:50` | `fmtNum` (toLocaleString en-US, max 1/2/4) | adaptive | "-" | none |
| `components/CommoditiesGrid.tsx:165` | `fmt` (three branches, all `toFixed(3)`) | 3 | "-" | formatNumber |
| `components/FedModelSection.tsx:28` | `pct` (already ×100) | 3 | "-" | formatPercent |
| `components/HeroLiveData.tsx:54` | `fmt` | 1 | "-" | |
| `individual/BankProfitabilitySection.tsx:8,11` | `rate` (pct), `bn` ($B 1, $M 0) | 3 / 1 / 0 | "-$" | rate = 10 copies below; bn = compact ladder |
| `individual/ComparisonSection.tsx:76,86` | `formatAmount` ("USD 2.50B"), `formatInput` | 2 | **U+2212** | compact ladder |
| `individual/CreditAnalysisSection.tsx:34,40` | `fmt` (x 3, else raw `${value}`), `pct` | 3, raw unformatted | "-" | **raw `${value}` prints full float** |
| `individual/DcfLabPanel.tsx:79,84` | `pct` (2), `money` | 2 | **U+2212** | |
| `individual/DupontSection.tsx:10,12,32` | `pct`, `mult` ("×"), `fmt` | 3 | "-" | |
| `individual/EarningsBridgeSection.tsx:14` | `money` = formatCurrency compact | | | trivial wrapper |
| `individual/EquityModelsSection.tsx:15-16` | `ps`, `rate` | 3 | "-" | |
| `individual/EVAValuationSection.tsx:15-17,194` | `money`, `perShare`, `rate`, `x` | 3 | "-" | |
| `individual/ForecastSection.tsx:66,77-78` | `money`, `perShare`, `rate` | 3 | "-" | |
| `individual/GrowthReconciliationSection.tsx:12` | `pct` | 3 | "-" | |
| `individual/LeverageRoeSection.tsx:12,14` | `pct`, `signedPct` | 3 | "-" | |
| `individual/ManagementCompSection.tsx:13,15` | `money`, `pct` | 3 | "-" | |
| `individual/MoatDirectionSection.tsx:20-23` | `pct`, `times`, `sign`, `signed` | 3 | **U+2212** | identical to PeGrowth |
| `individual/NextTwoYearsSection.tsx:38` | `fmt` (rate **1**, money, per share **2**) | 1 / 2 | "-" | |
| `individual/NormalizedEarningsSection.tsx:18,20` | `money`, `pct` | 3 | "-" | |
| `individual/PeGrowthSection.tsx:20-25` | `pct`, `times`, `sign`, `signed`, `signedX` | 3 | **U+2212** | identical to MoatDirection |
| `individual/PositionSection.tsx:25` | `pct` | 3 | **U+2212** at :183 | |
| `individual/ReinvestmentSection.tsx:36-46` | `money`, `signedMoney`, `perDollar`, `times` (**2**), `pct` (**1**), `pts` (1) | 1 / 2 | **U+2212** | |
| `individual/ResidualIncomeSection.tsx:10-12` | `ps`, `rate`, `x` | 3 | "-" | |
| `individual/ReverseDcfValuation.tsx:16-17` | `money`, `pct` (formatStoryValue, 2) | 2 | "-" | |
| `individual/StorySection.tsx:32`, `StoryValuation.tsx:8-9` | `pct`, `money` | 2 | "-" | |
| `individual/UsesOfCashSection.tsx:48,53` | `usd` (ladder), `pct` | 3 | "-$" | missing = "not reported" |
| `individual/ValuationExtrasSection.tsx:11`, `ValueLensesSection.tsx:14-16` | `ps`, `money` | 3 | | wrappers |
| `individual/VerticalAnalysisSection.tsx:13` | `pct` | 3 | "-" | |
| `industry/KeyPlayersPanel.tsx:20` | `formatUsdRevenue` ($B 1, $M 0) | 1 / 0 | "-$" | ladder |
| `industry/LifecyclePanel.tsx:36` | `pct` | 3 | "-" | |
| `industry/ValueSystemSection.tsx:28` | `points` ("1,806 pts") | 0 | | `hhiCell` prints "1,806 points" |
| `components/MetricBlock.tsx:54,81,92,100` | `formatValue`, `formatAxisValue`, `formatPeriodLabel`, `formatTick` | 3 value, axis 0/1 | "-" | |
| `sector/ProfitPoolChart.tsx:35,43` | `money` ($B 2, $M 0, no K), `pct` (1) | 2 / 0 / 1 | "-$" | ladder |
| `components/SectorPriceChart.tsx:23` | `usd` (`toLocaleString(undefined)`, max 2) | ≤2 | | **locale dependent** |
| `components/Sp500ValuationPanel.tsx:12,14` | `pct`, `num` (`toLocaleString(undefined)`) | 3 / 0 | | **locale dependent** |
| `pages/SectorRotation.tsx:590` | `fmt` (+n) | raw | "-" | |
| `components/ReadingPicker.tsx:123` | `figure` (formatUnitValue router) | | | |

The fraction-to-percent one-liner `v == null ? "n/a" : `${(v*100).toFixed(d)}%`` is written out 14 times (BankProfitability, CreditAnalysis, Dupont, EquityModels, EVA, Forecast, GrowthReconciliation, LeverageRoe, ManagementComp, NormalizedEarnings, ResidualIncome, Vertical, Lifecycle, Sp500). The fraction-to-percent rule already exists as `formatMetricValue(v, "%")`.

Non-UI (AI context text only, lower priority): `lib/aiDataContext.ts:10,296`, `lib/comparisonSection.ts:355`, `lib/dcfFormulas.ts:14`, `lib/industryDecksB.ts:44`, `lib/stageContext/units.ts:93-209`.

### 1c. Ad-hoc calls in `.tsx` (measured)

- `.toFixed(`: **165 in 50 files.** Top files are ForecastSection 16, MetricBlock 13, BankProfitability 8, LivePrice 8, FedModel 7, Sparkline 7, CommoditiesGrid 6 and ValuationCard 6. Full list via `node scan.mjs <src> adhoc`.
- `toLocaleString(`: **26 in 15 files.** 18 of them are Learn and Notebook dates and counts, not finance. The finance ones are FedModel 2, ValueSystem 1 (en-US), SectorPriceChart 1 (**locale undefined**), Sp500 1 (**undefined**), LivePrice 1 (**no locale**) and AiVerification 1 (en-US).
- `Intl.NumberFormat` in `.tsx`: **0.** It appears only in `lib/format.ts:63` and `lib/simulator.ts:165,172,206`.

### 1d. Tests that pin formatter output

- `lib/format.test.ts` pins the compact ladder grid (20 values × 5 ladders, including the MetricBlock axis ladders and the UsesOfCash ladder recorded from the old copies), NaN output, `compact:false`, every `formatUnitValue` unit, the signed formatters, sign before mark, the **ASCII minus**, and `formatPerShare` "n/a". It also asserts that MetricBlock and UsesOfCash call `compactLadder` rather than divide by tiers themselves (`:105-116`).
- `headToHead.test.ts`, `valueChain.test.ts`, `story.test.ts:243`, `valuationStrip.test.ts:106`, `dcfLab.test.ts`, `industryStructure.test.ts` and `dcfAccuracyDisplay.test.ts` (cfFormatters) pin their own outputs, including "not available" and "n/a".
- `peerRanking.test.ts:394-395` pins `formatSectorValue` for "pts" only, including the U+2212.
- **No tests:** `formatMetricValue`, `metricDelta`, all simulator formatters, and all 73 local component helpers.

---

## 2. Missing-data markers (measured)

| Marker | Count | Where |
|---|---|---|
| "n/a" | 177 occurrences, 54 files | Most of Individual (Forecast 11, PeGrowth 9, CreditAnalysis 8, ValuationCard 8, Shenanigans 7, MetricBlock 7, Comparison 6 …), Economic (FedModel, Sp500), Simulator, SectorMetricsTable header "n/a cos" |
| "not available" | 11, 8 files | `headToHead.ts`, `valueChain.ts`, `industryStructureFormat.NOT_AVAILABLE_FIGURE`, `connectionsCopy.UNAVAILABLE.figure`, `stageContext/units.ts` |
| "Not reported" (`NOT_REPORTED`) | 17 uses, 5 files | Industry ValueSystem 6, AdjacentIndustryTiles 3, SubstitutesPicker 2, PositionSection 2, GroupTable |
| "not reported" (lower case) | 5, 4 files | UsesOfCash 2, comparisonSection, stageContext |
| "Not reported for this industry" | 1 | `industryStructureFormat.ts:186` (tiles) |
| "Not meaningful" | `ProfitPoolChart.tsx:30` | Sector detail profit pool |
| "not set" | `dcfLab.ts` | DCF lab |
| "" (empty) | `dcfLab.formatDisplay:177` | DCF lab inputs |
| `NOT_COMPARABLE` sentence | 3 | HeadToHeadSection |
| `<NotApplicable>` block | 12, 7 files | NormalizedEarnings 3, ValueLenses 3, EquityModels 2, Reinvestment, Lifecycle, ShareReturnCurve, StrategicGroupMap |
| "N/A", "NA", "—", "–", "-" as a cell value | 0 | The em dash is banned by CLAUDE.md, so "—" is not an option for the shared marker |

Empty matrix cells in SectorMetricsTable and CompanyScorecardTable print "n/a" in `text-white/20`, with the reason in the `title` hover (`colNote`). That pattern is the closest the app has to a terminal "NA with footnote".

## 3. Negatives

- **Minus only, never parentheses.** A search for parenthesized negatives found none.
- Two glyphs, ASCII "-" and U+2212 "−". See ranked finding 4 for the files on each side.
- Sign before the currency mark ("-$4.5M") everywhere. `ComparisonSection` puts it before the currency code instead ("−USD 2.50B").
- `cfFormatters.fixed` strips "-0.0". `DcfLabPanel.pct` and `dcfLab.formatDisplay` drop the sign when the rounded figure is 0. All other formatters print "-0.000" for a tiny negative, and `format.test.ts:61` pins "-$0.000" for -0 and "-0.0000" for -1e-9.
- **Color.** Theme tokens are `gain` #7fb87c / `gain-strong` #9dd093 and `loss` #c87672 / `loss-strong` #df8884 (`tailwind.config.js:24-33`). Measured class use in `.tsx`: `text-loss-strong` 65, `text-gain-strong` 49, `text-loss` 35, `text-gain` 19, `bg-loss-ghost` 18, `bg-gain-ghost` 15, plus about 30 border and bg variants. Raw Tailwind red and green appear only twice (`text-red-300`, `text-amber-300`). Two strengths, strong and plain, are used for the same meaning in different files. `simulator.gainLossClass` is the only shared helper for sign color. Matrix heat tint is `cellTint` (`lib/sectorMetrics.ts`), applied as an inline background.

## 4. Tables

42 `<table>` elements (measured). Three are not financial: `Markdown.tsx:325`, `Skeletons.tsx:95` and `learn/ImportPanel.tsx:176`. No grid-as-table exists. Arbitrary `grid-cols-[…]` appears only in page layout. Key-value "tables" are built from 22 local tile and row components instead (`Stat`, `Tile`, `Figure`, `Row`, `Line`, `Kpi` in FedModel, GroupValuationBadge, BankProfitability, DcfLab, EquityModels ×2, Forecast, GrowthReconciliation, MoatDirection ×2, PeGrowth ×2, Position, ResidualIncome, StoryValuation, ValuationExtras, ValueLenses, LivePrice, PortfolioDashboard, TradeTicket, Sp500, ValuationCard).

**Shared:** `SectorMetricsTable` (Sector detail, Industry picker) and `CompanyScorecardTable` (Industry detail, and Individual via PeerRankingTable). **Everything else is one-off.**

Key: R = numbers right aligned, T = tabular-nums, Hdr = sticky header, Col = sticky first column, Scroll = horizontal scroll wrapper, Units = where units sit.

| Table (file:line) | Page | R | T | Units | Row padding | Borders | Hdr | Col | Scroll | Periods |
|---|---|---|---|---|---|---|---|---|---|---|
| `CompanyScorecardTable.tsx:125` | Industry, Individual peers | **center** | yes | cells | py-2.5 | border-b white/5, group borders | **yes** (in max-h-75vh box) | yes | overflow-auto | "FY 2024 · $350B" under ticker |
| `SectorMetricsTable.tsx:62` | Sector, Industry picker | **center** | yes | cells | py-2.5 | border-b | sticky top-0 but **inert** (parent overflow-x-auto, inferred) | yes | yes | "FY 2024" or "N cos · 2024" |
| `HeadToHeadSection.tsx:279` | Industry | R | yes (cell) | cells, gaps in "pts" | py-2 | border-t white/5 | no | no | yes | "FY 2024" under ticker |
| `ValueChainTable.tsx:63` | Industry | R | yes | cells | py-2 | border-b | no | no | yes | "FY 2024 · 2019" |
| `individual/ComparisonSection.tsx:122` | Individual | R | yes | cells | py-1.5 | border-t | no | no | yes | none |
| `individual/DupontSection.tsx:93` | Individual | R | yes | cells | py-1.5 | border-b + r | no | yes | yes | "2024" asc, eyebrow "FY2017–2024" |
| `individual/LeverageRoeSection.tsx:100,230` | Individual | R | yes | cells | py-3 / py-1.5 | border-b | no | :230 yes | yes | "2024" asc |
| `individual/PeGrowthSection.tsx:277,336,388,425` | Individual | R | yes | cells, header "Actual − fair" | py-1.5 to py-2 | border-b | no | :277 yes | yes | "2024" asc; peers "FY2024" in caption |
| `individual/EquityModelsSection.tsx:212` | Individual | R | yes | cells | py-1.5 | border-b + r | no | yes | yes | "Y1" |
| `individual/EVAValuationSection.tsx:146` | Individual | R | yes | cells | py-1.5 | border-b + r | no | yes | yes | "2027" (projected, unmarked) |
| `individual/ForecastSection.tsx:456` | Individual | R | yes (one row no) | cells | py-1.5 | border-b + r | no | yes | yes | "2027" (projected, unmarked) |
| `individual/ForecastSection.tsx:530` | Individual (sensitivity) | R | yes | cells | py-2 | border-b, base cell bg-gold/5 | no | no | yes | none |
| `individual/MoatDirectionSection.tsx:130,162` | Individual | R | yes | cells | pb-2 / py-1.5 | border-b | no | no | yes | "Five years ago / Now", "FY2024" rows |
| `individual/NextTwoYearsSection.tsx:143` | Individual | R | yes | cells | py-1.5 | border-b | no | yes | yes | "Last reported (FY2024)", "Model year 1 (FY2025)", consensus "FY2025" |
| `individual/ReinvestmentSection.tsx:178` | Individual | R | yes | cells | py-1.5 | border-b | no | yes | yes | year columns asc |
| `individual/ResidualIncomeSection.tsx:104` | Individual | R | yes | cells | py-1.5 | border-b | no | yes | yes | "Y1" |
| `individual/ReverseDcfSection.tsx:80,137` | Individual | R | yes | cells | py-2 | border-b | no | no | yes | none |
| `individual/ReverseDcfValuation.tsx:113` | Individual | R | yes | cells | py-1.5 | border-b | no | no | yes | year rows (projected, unmarked) |
| `individual/RivalMovesSection.tsx:72` | Individual | R | yes | cells | py-1.5 | none | no | no | **no** | none |
| `individual/StorySection.tsx:201` | Individual | **left** | yes | cells | py-2 | border-b | no | no | yes | none |
| `individual/StoryValuation.tsx:44` | Individual | R | yes | cells | py-1.5 | border-b | no | no | yes | year rows (projected, unmarked) |
| `individual/ValuationSection.tsx:270` | Individual | R | yes | cells | py-1.5 | border-b | no | no | yes | none |
| `individual/VerticalAnalysisSection.tsx:30` | Individual | R | yes | % in cells | py-2 | border-b | no | yes | yes | "2024" asc |
| `individual/DcfLabPanel.tsx:515` | Individual | R | yes | cells | py-1.5 | border-b | no | no (row th) | yes | year rows |
| `ValuationCard.tsx:297` | Individual | R | **no** | cells | py-1.5 | border-t gold/5 | no | no | yes | "2024" rows |
| `industry/KeyPlayersPanel.tsx:40` | Industry | R | **no** | header "Revenue (USD)" | py-1.5 | border-b | no | no | yes | none |
| `industry/ValueSystemSection.tsx:267` | Industry | R | **no** | cells | py-2 | none | no | no | yes | none |
| `industry/forces/LeaderCogsTable.tsx:67` | Industry | R | **no** | header (first/last year) | py-1.5 | none | no | no | yes | first year, last year |
| `sector/ProfitPoolChart.tsx:168` | Sector | R | **no** | cells | py-2 | none | no | no | yes | none |
| `Sp500ValuationPanel.tsx:101` | Economic | R | **no** | cells, no units on EPS | py-2 | border-b | no | no | yes | "Year 1" |
| `simulator/PortfolioDashboard.tsx:305` | Simulator | R | **no** | cells | py-2.5 | divide-y | no | no | yes | none |
| `pages/SectorRotation.tsx:292` | Sector rotation | **center** + R | partial | cells | py-3 | none | no | no | no | none |
| `pages/SectorRotation.tsx:402` | Sector rotation | **center** | yes | cells | py-2.5 | border-b | no | yes | yes | none |

Summary (measured over the 39 financial tables):
- Right aligned: 34. Center aligned: 4 (both shared matrices and both Sector rotation tables). Left aligned: 1 (StorySection).
- `tabular-nums` missing in 7: ValuationCard, KeyPlayers, ValueSystem, LeaderCogs, ProfitPool, Sp500, PortfolioDashboard. The global `.stat-num` class and the recharts CSS set `tnum`. There is no table-wide rule.
- Units sit in cells almost everywhere. Header units appear in KeyPlayers ("Revenue (USD)") and LeaderCogs.
- Row padding varies across py-0.5, 1, 1.5, 2, 2.5 and 3, with cell font size from 0.7rem to text-sm.
- Zebra: none. Hover row: CompanyScorecardTable only.
- Sticky header: 1 that works (CompanyScorecardTable).
- Sticky first column: 13 tables, 34 `sticky left-0` uses.
- Horizontal scroll wrapper: 36 of 39. Missing in RivalMoves, CompanyScorecard (uses overflow-auto) and Sector rotation table :292.
- Period order: oldest to newest in every table. Label formats are in ranked finding 8.
- Copy-paste pattern: the sticky first-column header class string `sticky left-0 z-10 bg-ink-800 text-left px-3 py-2 border-b border-r border-gold/15` appears verbatim in 9 files. Only `NextTwoYearsSection.tsx:48-50` and `ReverseDcfSection.tsx:60-61` lifted TH and TD into constants.

## 5. Estimates, consensus, derived values

- Projected years (Forecast FCFF, EVA, StoryValuation, ReverseDcfValuation, DcfLab) are **not marked**. They print as plain years in the same style as history. EquityModels and ResidualIncome use "Y1" and Sp500 uses "Year 1", which marks them as projections only by the absence of a calendar year.
- Consensus is marked by column header text only: "Consensus (Yahoo Finance)" in `NextTwoYearsSection.tsx:156`, and labels such as "Consensus growth (next year)" in `PeGrowthSection.tsx:87`.
- Estimated or derived values are marked by words in the row label: "Upkeep spending (estimated)" (`ReinvestmentSection.tsx:54`), "Efficiency term (shown, not projected)", "S&P 500 EPS (projected …)".
- Formula rows use label glyphs: "− Reinvestment", "= FCFF", "= ROE". The "= ROE" row is gold (`DupontSection.tsx:118`).
- No italics, no "E" suffix and no "(est.)" on any figure. Measured: 28 `italic` uses in `.tsx`, none on an estimate.

## 6. Definitions and source notes

- Tooltip and sidebar pattern (good, consistent): `<MetricTerm>` 103 uses in 40 files, `<DefinitionLink>` 48 in 34 files, `<DefinitionsBlock>` 5, `title={…}` hovers 76 in 41 files, and empty-cell reasons through `colNote` in the matrices.
- Long inline paragraphs of 220 characters or more inside a `<p>`: 44 measured. 30 are on Terms, Privacy and the landing page. The finance ones are Sector rotation how-to (`SectorRotation.tsx:253,263,273`, 598-870 characters), UsesOfCash source-year notes (`UsesOfCashSection.tsx:289,313`), GrowthReconciliation (`:132`), ReverseDcfSection (`:71`), Sp500 fair-value note (`Sp500ValuationPanel.tsx:135`), EconomicPage (`:99`), IndustryDetail (`:324`), SectorDetail (`:171`) and PortfolioDashboard (`:282`).
- Many explanations come from lib copy constants (`PROJECTIONS_COPY`, `industryForcesCopy`, `lensCopy`, and others), so this scan undercounts them. Owner copy rules apply: the text is verbatim, so a restyle can move it (into a footnote or a collapsible) but not reword it.
- Small grey footnote-style `<p>` lines (0.7-0.75rem, white/30-40): 48 in 35 files. This is the de facto footnote style, but it has no shared class.
- `<SourceLink>` is used only inside Markdown. Data "as of" appears in the matrix footers (`SectorMetricsTable.tsx:211`).

## 7. Section headers and labels

- `SectionHeader` (`components/SectionHeader.tsx`) is the **page** header: an `eyebrow` plus an h1 (`font-display text-4xl md:text-5xl`). It is used on 11 pages. `subtitle` is accepted but not rendered, on purpose.
- Section headings are one-off. Measured h2 variants: `font-display font-semibold text-2xl` 42 times (Individual sections, Economic panels, ValuationCard, Dashboard), `text-xl` 18 times (Industry, Sector, Economic and Credit pages, PeerRankingTable, HeadToHead), and 5 others. h3: `text-base` 14, `text-xl` 11, `text-lg` 8. h4: `text-lg` 27, plus mono uppercase variants. The same role (a section on a page) is 2xl on Individual and xl on Industry and Sector.
- Uppercase small labels: `.eyebrow` (gold, 0.65rem, 0.16em, 84 uses in 58 files), `.label` (white/40, xs, 0.12em, 65 uses), plus 18 inline combinations. The commonest inline forms are `text-[0.65rem] tracking-wider uppercase` 35, `font-mono text-[0.7rem] tracking-wider uppercase` 25 and `font-mono text-[0.65rem] …` 15. Table header rows alone use four of these (ComparisonSection, ValueSystem, ProfitPool, PortfolioDashboard, LeaderCogs, KeyPlayers each differ).
- Fonts: Playfair Display (headings), DM Sans (body), JetBrains Mono (numbers, through `font-mono`, 234 small-size uses).

## 8. Charts

Recharts in 14 files. Hand-drawn SVG charts: `HeroLiveData.tsx` (line + gradient), `individual/Sparkline.tsx` (2), `industry/forces/LeaderCogsTable.tsx` sparkline, `industry/forces/ForcesDiagram.tsx`, `sector/ProfitPoolChart.tsx`, `ValuationCard.tsx`. The global recharts CSS (`src/index.css:300-330`) sets axis ticks to JetBrains Mono 13px tabular, the grid stroke to gold 8%, and tooltips to a dark box with a gold border in DM Sans.

| Chart | Line width | Fill / gradient | Dots | Grid | Axis units | Legend / labels | Tooltip format | Colors |
|---|---|---|---|---|---|---|---|---|
| `MetricBlock.tsx` (Economic, Credit, Individual history, DefinitionPanel) | 2 (area), 1.4, 1 | gold gradient 35%→0; gain/loss split areas | annual r=3 gold, else none | dashed 2 4, no vertical | `formatAxisValue`: % 0 dp, x 1 dp, $ compact 0 dp | none; recession legend | `formatValue` 3 dp | #c9a84c, #d9b85c, #7fb87c, #c87672, #e5e7eb |
| `FedModelSection.tsx` (Economic) | 1.6, 2 | none | none | dashed, no vertical | `${v.toFixed(0)}` + year ticks | **Legend** | `toFixed(3)` | #c9a84c, #d9b85c, #7c9fd6 |
| `CommoditiesGrid.tsx` (Economic) | 1.6, 1.2 | per-card gradient | none | none | none | none | `fmt` 3 dp | #c9a84c, #df8884 |
| `SectorPriceChart.tsx` (Sector) | 1.8 | none | none | dashed | `$${v.toFixed(0)}` | none | locale-dependent ≤2 dp | #c9a84c |
| `individual/DefinitionChart.tsx` | bars | gain/loss bar fill | n/a | solid white 6% | `fmt` | none | `fmt` | #c9a84c, #9dd093, #df8884 |
| `individual/UsesOfCashSection.tsx` | stacked bars | 6 category colors | n/a | dashed | pct 0 dp or usd ladder | **Legend** | category name | #c9a84c, #7fb87c, #6f9dc4, #b98ac9, #d9b85c, #c87672 |
| `industry/ValueSystemSection.tsx` | 2 | none | r=2.5 | dashed white 6% | `${v}%` | **Legend** | `toFixed(1)` | #c9a84c, #8fa8c9 |
| `industry/evolution/MiniChart.tsx` | 1.5 | gradient | none | white 6% | `fmt` | none | `fmt` | #c9a84c |
| `industry/ShareReturnCurve.tsx` | 1.5 | scatter 0.75 | none | dashed | `${v}` | none | default | #c9a84c |
| `industry/groupmap/BubbleChart.tsx` | n/a | bubbles | n/a | dashed | `(v*100).toFixed(0)%` | none | custom | #ffffff, #10131f |
| `industry/forces/ForcesRadar.tsx` | 1.5 | gold 8% | r=3 / 2.5 | radar | none | none | none | rgba(212,175,55) (a different gold from #c9a84c) |
| `simulator/PortfolioDashboard.tsx` | 1.75, 1.8 | pie slices | none | dashed | `$${v/1000}k` | none | `formatUsd` 3 dp | 8 colors |

Observations:
- Three tooltip precisions: 3 dp (MetricBlock, FedModel, Commodities, Portfolio), 1 dp (ValueSystem) and locale ≤2 dp (SectorPrice).
- Axis precision is coarser than tooltip precision by design (MetricBlock comment at `:68-71`).
- Gradients sit under area and line charts in 4 places. Legends appear in 3 charts. All the rest are single series with no legend.
- Two golds are in use: #c9a84c and rgba(212,175,55) in ForcesRadar.

## 9. Cross-page consistency (same metric, different format)

| Metric | Location A | Location B | Difference |
|---|---|---|---|
| ROE | Industry Head to Head, `headToHead.ts:142` → "12.3%" | Individual DuPont `DupontSection.tsx:10` and Leverage/ROE `LeverageRoeSection.tsx:12` → "12.345%" | 1 dp vs 3 dp |
| ROE / margins | Individual Comparison (`formatSectorValue`) → "12.345%", U+2212 | Individual trends (`formatMetricValue`) → "12.345%", "-" | minus glyph |
| Operating margin vs cost of capital | `ForecastSection.tsx:91` 3 dp | `ForecastSection.tsx:501` 2 dp | same table |
| Growth vs discount rate | `ValuationCard.tsx:217` 3 dp | `ValuationCard.tsx:229-230` 2 dp | same card |
| Rates in the DCF story | `formatStoryValue` 2 dp (Story, ReverseDcfValuation) | `ForecastSection.rate` 3 dp; `NextTwoYears` 1 dp; `Reinvestment.pct` 1 dp | 1/2/3 dp across one page |
| Market cap | Scorecard row `formatSectorValue("$")` → "$350B" / "$12.3B" | `formatCurrency` → "$350.00B"; `cfFormatters.usd` → "$350.0B"; Simulator Intl → "$350B"; Comparison → "USD 350.00B" | decimals and mark |
| Revenue ($B) | KeyPlayers "$12.3B" | ProfitPool "$12.35B"; Forecast "$12.35B"; UsesOfCash "$12.3B" | 1 dp vs 2 dp |
| Per share | `formatPerShare` "$4.500" (Individual valuation) | NextTwoYears "$4.50"; Reinvestment perDollar "$0.45"; `formatSectorValue` "$4.500"; LivePrice "$4.500" | 2 vs 3 dp |
| P/E and multiples | Individual trends `formatMetricValue` "18.200x" | Sector matrix `formatSectorValue` "18.200×"; Head to Head "18.20x"; Story "18.20x"; Reinvestment times "18.20x" | glyph and dp |
| Interest coverage | Individual Credit `CreditAnalysisSection.tsx:36` "4.123x" | Connections `cfFormatters.times` "4.1"; Head to Head times "4.12x" | 1/2/3 dp |
| Percentage-point gaps | Comparison "−1.56 pts" (2 dp) | Head to Head "-1.6 pts" (1 dp); trends `metricDelta` "+1.234pp" (3 dp, "pp") | glyph, dp, "pts" vs "pp" |
| Percent change | `formatSignedPercent` "+6.95%" (2 dp) | Simulator `formatSignedPct` "+6.950%" (3); `metricDelta` "+12%" (0); LivePrice "1.234%" (3) | 0/2/3 dp |
| HHI | `hhiCell` "1,806 points" | `ValueSystemSection.points` "1,806 pts" | unit word |
| Fiscal year | "2024" / "FY2024" / "FY 2024" / "Y1" / "Year 1" | see ranked finding 8 | five formats |
| Missing | "n/a" (Individual) | "not available" (Head to Head, Value chain), "Not reported" (Industry tiles) | three words |

---

## Proposals (minimum shared pieces, not implemented)

Each proposal keeps every printed value identical unless the owner approves a precision change. Call-site counts are measured unless marked.

**P1. One number formatter API.** Add to `lib/format.ts` one entry point, `fmt(value, { unit, digits, signed?, minus? })`. `unit` is one of `pctFrac` (fraction ×100), `pct` (already ×100), `pp`, `x`, `usd`, `usdCompact`, `perShare`, `days`, `count`. It returns `MISSING` for null or NaN. Make `digits` required at first, so each call site states the decimals it prints today and no value moves. Point the existing exported formatters at it, keeping their names so the pinned tests stay green. Choosing the minus glyph and the "x"/"×" suffix is a separate owner decision (see Unresolved). Call sites:
- the 73 local helper definitions in 39 files collapse to imports, and their callers stay as they are;
- 165 `.toFixed(` in 50 `.tsx` files, about 110 of which format a displayed number (inferred; the rest are chart geometry and keys, e.g. Sparkline 7);
- 3 locale-dependent `toLocaleString` calls.
That is about 180-190 edits (inferred).

**P2. One table style.** Add CSS component classes in `src/index.css` rather than a component, which is the smallest version: `.tbl` (border-collapse, text-sm, border-b white/5 rows, hover row), `.tbl-th`, `.tbl-num` (right, font-mono, tabular-nums, one font size), `.tbl-rowhead` (sticky left, bg-ink-800, border-r), `.tbl-period` (header style for period columns). A real sticky header needs the wrapper to scroll vertically as `CompanyScorecardTable` does, so offer it as an option. Call sites: 39 financial tables in 31 files. 4 of them change alignment from center to right (both shared matrices, so 2 files cover 4 pages, plus 2 Sector rotation tables). 7 tables gain `tabular-nums`.

**P3. One missing-data marker.** `export const MISSING = "n/a"` in `lib/format.ts`. Keeping the dominant string means the 177 existing "n/a" occurrences print the same and only change from literal to constant. The em dash is banned by CLAUDE.md, so "n/a" is the lowest-churn terminal-style choice. Pairing: where a reason exists ("Not reported", "Not meaningful", `NotApplicable`, `NOT_COMPARABLE`), render `MISSING` in the cell with the reason in `title` and a footnote, following the matrix `colNote` pattern. Text changes: about 40 sites (11 "not available", 17 `NOT_REPORTED`, 5 "not reported", 1 "Not meaningful", 3 `NOT_COMPARABLE`, 1 "Not reported for this industry", 2 dcfLab). Several of these strings live in owner copy modules and in pinned tests (`headToHead.test.ts:32,39`, `industryStructure.test.ts:121-136`), so they need owner sign-off.

**P4. One estimate marker.** Projected period headers get an "E" suffix ("2027E") plus a muted cell tone. Consensus columns get a small "cons." tag in the header. This is presentation only, with no value change. Call sites: 9 tables (Forecast :456, EVA :146, StoryValuation :44, ReverseDcfValuation :113, DcfLab :515, EquityModels :212 "Y1", ResidualIncome :104 "Y1", NextTwoYears :143, Sp500 :101 "Year N"). Changing the "Y1" and "Year 1" labels is a label change, so the owner must decide.

Optional, cheap: one `.section-h2` class to settle 2xl against xl (about 60 headings in 53 files), and one shared `Stat` tile to replace the 22 local KPI components.

---

## Unresolved (owner decisions)

1. **Precision.** The house default is 3 decimals. Any reduction changes printed values, which the hard rule forbids. Removing trailing pad zeros without rounding is a separate, smaller question.
2. **Minus glyph.** `format.test.ts:216` pins ASCII. `peerRanking.test.ts:395` pins U+2212. CLAUDE.md protects U+2212 in labels. One glyph has to be chosen for formatter output only.
3. **Multiple suffix**, "x" against "×".
4. **Missing-data wording** that lives in owner copy (`industryForcesCopy`, `connectionsCopy`) and in pinned tests.
5. Renaming "Y1" and "Year 1" to fiscal years with "E".
6. `GroupValuationBadge.tsx` is not mounted anywhere (measured: no `<GroupValuationBadge` in src). It may be dead code, so the restyle should skip it.
7. `CreditAnalysisSection.tsx:37` prints a raw `${value}` (full float) for units other than x. `LivePrice.tsx:137` prints "$undefined" when the price is null. These are display bugs a user could hit. They are out of scope for a restyle, but fixing either does change the output.
