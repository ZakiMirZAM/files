# Content inventory B: /app/individual and /app/individual/:ticker

Contract for the presentation-only restyle. Every row must still render and work afterwards. Paths are relative to `C:\Users\Zaki_Mir\Downloads\files\frontend\src`; line numbers are the working tree as read on 2026-12-06 (uncommitted and untracked changes included). Sections follow `pages/IndividualPage.tsx` render order. HeadToHeadSection is not rendered on this page (only `pages/IndustryDetail.tsx:467`).

## IND-SRCH. Search view, route `/app/individual` (no ticker)
Anchor: `data-tour="ticker-search"`, input `id="ticker-input"`. Rendered by `IndividualPage.tsx:175` when `params.ticker` is empty.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-SRCH-01 | section | eyebrow "Stage 05", h1 "Individual Stock Analysis" | components/individual/TickerSearchForm.tsx:65-70 | SectionHeader. `subtitle` prop passed but SectionHeader never renders subtitles (SectionHeader.tsx:6-7). |
| IND-SRCH-02 | button | "Show me this page" | components/onboarding/PageTourButton.tsx:15-26 (used TickerSearchForm.tsx:69) | `startPageTour("individual")`; renders only if tour registered (`lib/tours/index.ts:34`). Compass icon. |
| IND-SRCH-03 | input (label) | "Ticker symbol" | TickerSearchForm.tsx:74-76 | `<label htmlFor="ticker-input" className="label">` |
| IND-SRCH-04 | tooltip/popover | HelpBadge "?" (aria-label "Help: Company search") | TickerSearchForm.tsx:77; components/onboarding/HelpBadge.tsx:23-80 | topic `tickerSearch` (lib/helpTopics.ts:38, anchor `stage-individual`). Popover id `help-popover-tickerSearch`, "Learn more" link to `/app/guide#stage-individual`, close button aria-label "Close help". |
| IND-SRCH-05 | input | placeholder "AAPL" | TickerSearchForm.tsx:79-96 | `id="ticker-input"`, class `field field-mono uppercase`, maxLength 6, autoFocus. Wrapper `data-tour="ticker-search"` (tour step "search"). 200 ms debounced autocomplete via `searchTickers`. |
| IND-SRCH-06 | metric (error) | `"{T}" isn't in financials.db. Try a different ticker, or use the suggestions below.` | TickerSearchForm.tsx:53-55, 98-103 | Shown when `tickerExists(t) === false` on submit. |
| IND-SRCH-07 | table/list | "Matches in financials.db" | TickerSearchForm.tsx:106-133 | Up to 6 suggestions; each row is a button: ticker, name, sector ?? industry. Click navigates `/app/individual/{ticker}`. |
| IND-SRCH-08 | metric | "Examples: AAPL, MSFT, NVDA, BRK.B · type to search" | TickerSearchForm.tsx:135-137 | "type to search" only when no suggestions and no error. |
| IND-SRCH-09 | button | "Analyze {TICKER or 'stock'} →" / "Validating..." | TickerSearchForm.tsx:138-149 | submit; class `btn-gold`; disabled when empty or submitting. |
| IND-SRCH-10 | button set | "Quick picks": AAPL, MSFT, NVDA, GOOGL, META, BRK-B, JPM, XOM | TickerSearchForm.tsx:152-165 | 8 buttons, `btn-outline`, navigate to `/app/individual/{t}`. Tour copy references quick picks. |

## IND-NF. Company not found (route ticker not in DB)
Rendered `IndividualPage.tsx:180` when `result.status === "not_found"`.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-NF-01 | button | "Back to search" | components/individual/CompanyNotFound.tsx:17-23 | navigates `/app/individual`; ChevronLeft icon. |
| IND-NF-02 | section | eyebrow "Stock not found", h1 `{ticker}` | CompanyNotFound.tsx:24-28 | subtitle prop not rendered. |
| IND-NF-03 | section | h2 "No data for “{ticker}”" | CompanyNotFound.tsx:35-37 | AlertTriangle icon tile. |
| IND-NF-04 | metric (copy) | "The ticker symbol isn't in the project's financials.db. This could mean:" + 3 bullets (misspelled / not ingested / format BRK-B not BRK.B) | CompanyNotFound.tsx:38-45 | Copy frozen. |
| IND-NF-05 | metric (copy) | "You can add more tickers by running data/daily_update.py with --ticker {ticker}." | CompanyNotFound.tsx:46-48 | |
| IND-NF-06 | button | "Search a different ticker" | CompanyNotFound.tsx:52-58 | `btn-gold`, navigates `/app/individual`. |

## IND-SHELL. Detail page shell, route `/app/individual/:ticker`
| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-SHELL-01 | section | layout: main column + right DefinitionPanel | pages/IndividualPage.tsx:183-184, 523-527 | `flex gap-0 lg:gap-6`; DefinitionPanel receives seriesIndex, benchmarks (live data only), formulaIndex. Panel itself is inventoried in part D. |
| IND-SHELL-02 | section | eyebrow "Individual Stock Analysis", h1 `{TICKER}` (route ticker upper-cased) | IndividualPage.tsx:185-195; components/SectionHeader.tsx:12-24 | subtitle ("Loading..." etc.) passed but not rendered. |
| IND-SHELL-03 | button | "New ticker" | IndividualPage.tsx:190-193 | `btn-outline`, Search icon, navigates `/app/individual`. |
| IND-SHELL-04 | section | loading placeholders (2× MetricSkeleton) | IndividualPage.tsx:297-300; components/LoadingState.tsx:12-32 | Shown inside `data-tour="individual-history"` while `data` is null. |
| IND-SHELL-05 | section | ErrorBoundary compact fallback: eyebrow "Something crashed", h1 "The view hit an error", error message pre, button "Try to recover" | components/ErrorBoundary.tsx:40-55 | Wraps connect deck, peer ranking, comparison, Valuation, PeGrowth, Reinvestment, RivalMoves, Position. (Compact variant markup in same file.) |
| IND-SHELL-06 | section | Page outline (PageTOC), see SH-TOC | components/AppShell.tsx:239 | Global, but reads this page's h1/h2. |
| IND-SHELL-07 | section | AI page context publish (no UI) | IndividualPage.tsx:151-161 | `setPageAiContext({section:"individual", subject: ticker, subjectKey: ticker, dataContext})`. Answers keyed by ROUTE ticker; `resolvedTicker` only for backend matching (comment 144-150). |

## IND-GOAL. Stage goal panel
| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-GOAL-01 | section | STAGE_GOALS.company text ("What to settle here: how this company competes, ...") | components/StageGoalPanel.tsx:20-29; IndividualPage.tsx:197 | Owner copy: lib/connectionsCopy.ts `STAGE_GOALS` (7 keys; `company` at line ~42-43). Class `panel border-l-2 border-gold/40`. |

## IND-CONN. Connect deck ("Connect the Earlier Stages to This Company")
Renders when `ticker && analysis.sector && analysis.industry`. IndividualPage.tsx:199-213.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-CONN-01 | deck | group title "Connect the Earlier Stages to This Company" | IndividualPage.tsx:132-142, 202-210 | Owner copy: lib/connectQuestions.ts `CONNECT_DECK_TITLE.company` (line 40), `CONNECT_QUESTIONS.company` (8 questions, from line 237), `buildConnectDeck`. Each question carries hidden `guidance` (never rendered). |
| IND-CONN-02 | toggle | "Expand all" / "Collapse all" | QualitativeBlock.tsx:129-148 | hideHeader variant. `data-tour="ai-explain"` wrapper. |
| IND-CONN-03 | question-set | 8 QuestionFields (see SH-QF) | QualitativeBlock.tsx:199-240 | `defaultOpen` (all groups open first time). localStorage `ifed.qual.open.individual.connect`. Convex section "individual", scopeKey = route ticker. |

## IND-PEER. Peer ranking (collapsible)
Renders when `analysis.industry`. IndividualPage.tsx:219-230. Anchor: body `id="peer-ranking-{industry-slug}"`.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-PEER-01 | toggle (disclosure) | h2 > button "Peer ranking" (PEER_RANKING.heading) with ChevronDown | components/PeerRankingTable.tsx:273-298 | `aria-expanded`, `aria-controls={bodyId}`. Collapsed by default (`collapsible`); nothing fetched until open. Test asserts h2 wraps button. |
| IND-PEER-02 | toggle | "Whole industry" / "Its strategic group only" | PeerRankingTable.tsx:198-223 | Only when the rivals call returns a group. `aria-pressed`. Copy `PEER_RANKING.wholeIndustry` / `.groupOnly`. |
| IND-PEER-03 | toggle (switch) | "US / developed only" | PeerRankingTable.tsx:224-246 | `role="switch"`, `aria-checked`, `aria-labelledby={instanceId}-developed`. Tests assert role and labelledby. |
| IND-PEER-04 | input | "Min mkt cap" [number] "$B" | PeerRankingTable.tsx:247-265 | type number, min 0, step 0.5, placeholder "0", aria-label "Minimum market cap in billions"; 400 ms debounce. |
| IND-PEER-05 | metric | PEER_RANKING.notRanked ("This company is not in the ranked list below. ...") | PeerRankingTable.tsx:308-310 | When ticker missing from ranked set. |
| IND-PEER-06 | metric | PEER_RANKING.noneAfterFilters | PeerRankingTable.tsx:313-314 | On 404 from ranking route. |
| IND-PEER-07 | button | PanelLoadError "Couldn't load the value ranking." + "Retry" | PeerRankingTable.tsx:311-312; components/DataStatusBanner.tsx:40-55 | retry calls `forgetResource(cacheKey)` (test-asserted). |
| IND-PEER-08 | section | MatrixSkeleton "Loading value ranking…" | PeerRankingTable.tsx:323 | rows 10 cols 6. |
| IND-PEER-09 | table | CompanyScorecardTable. Columns: sticky "Company" (row header: ticker link + "FY {year} · {market cap}"), then one column per metric grouped by colgroup header (`met.group`) | components/CompanyScorecardTable.tsx:122-290 | Rows = companies (`view.sectors`), source order or sorted. Not a time series. caption sr-only "Per-company fundamentals. {universe}." Footer "as of {asOf}". Scroll box `max-h-[75vh]`; marked row scrolled into view inside box only. |
| IND-PEER-10 | link | ticker row link → `/app/individual/{ticker}` | CompanyScorecardTable.tsx:218-229 | Highlighted row: `font-bold text-gold` (test-asserted, no gain/loss colour). |
| IND-PEER-11 | button | per-column sort, aria-label "Rank companies by {label}" | CompanyScorecardTable.tsx:173-199 | Tooltips: "Rank companies by {label}, high to low" / "Ranked high to low, click for low to high" / "Ranked low to high, click to restore the source order". Cycle desc→asc→source. |
| IND-PEER-12 | tooltip | metric header `title={met.definition}`; MetricTerm opens comparative definition | CompanyScorecardTable.tsx:153-172 | resolver `resolveComparativeDef`. |
| IND-PEER-13 | button | each value cell `role="button"` tabIndex 0 | CompanyScorecardTable.tsx:252-277 | Opens DefinitionPanel with the cell history (≥2 points) and definition; title = cell note, or "{ticker} · {label}, click for history", or definition. Heatmap tint per column (`cellTint`). Enter/Space activate. |

## IND-CMP. Comparison section ("How {company} differs")
Renders when `result.status==="ok" && analysis.industry && ticker && resolvedTicker`. IndividualPage.tsx:232-247. Fetch: `GET /api/individual/{resolvedTicker}/spreads` (180 s timeout), cache key `KEYS.spreads(resolvedTicker)`.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-CMP-01 | section | h2 "How {companyName} differs" | components/individual/ComparisonSection.tsx:447-451 | |
| IND-CMP-02 | metric | "Industry, N={peerCount} · Group, N={groupFirmCount}" | ComparisonSection.tsx:452-456 | |
| IND-CMP-03 | metric (copy) | 3 notes: "Peers are {company} and the {N} largest other companies ...", "The group is today's split ...", "Companies close their books in different months ..." | ComparisonSection.tsx:457-465 | Copy frozen. |
| IND-CMP-04 | metric | "loading…" / error text + "Retry" button / `data.reason` when not applicable | ComparisonSection.tsx:468-477 | |
| IND-CMP-05 | table | Columns: "Metric", `{resolvedTicker}`, "Industry median", "Group median", "Gap to industry", "Gap to group", "Rank (highest first)" | ComparisonSection.tsx:110-176 | Rows grouped by heading rows (colSpan 7) from lib/comparisonSection.ts `ROW_GROUPS` (6 headings: Growth, Pricing and costs, Capital, Working capital, Returns, Risk and cash) + `OTHER_HEADING` "Other". Latest fiscal year only, not a time series. Rank "{rank} of {count}". |
| IND-CMP-06 | button | metric label button (each row) | ComparisonSection.tsx:147-157 | Opens DefinitionPanel via `openDefinitionSeries` with a calculation (inputs table + formula tree, heading "How {company}'s {label} is calculated", note "Fiscal year {fy}, amounts in {ccy}."). |
| IND-CMP-07 | metric | "direction depends on context" | ComparisonSection.tsx:155-157 | For keys in `CONTEXT_MARKER_KEYS` (lib/comparisonSection.ts:41). |
| IND-CMP-08 | section | h3 "Question the comparison" | ComparisonSection.tsx:485-495 | Budget wait message and `CONNECT_AI.gatherFailed` lines when applicable. |
| IND-CMP-09 | question-set | Box questions grouped by h4 heading, each with "Rows: ..." line and "Ask AI" button | ComparisonSection.tsx:180-222 | Owner copy: lib/comparisonQuestions.ts `BOX_QUESTIONS` (21 items, line 59). Some hidden by availability (segments/filings/group). Ask AI disabled with title = budget wait message. |
| IND-CMP-10 | deck | h3 `DECK_A.title` "How {company} differs" | ComparisonSection.tsx:323-363, 497-507 | Owner copy: `DECK_A` (10 questions, lib/comparisonQuestions.ts:281). Renders after Convex answers load. |
| IND-CMP-11 | deck | h3 `DECK_B.title` "Suppliers and customers" | ComparisonSection.tsx:508-518 | Owner copy: `DECK_B` (7 questions, lib/comparisonQuestions.ts:389). |
| IND-CMP-12 | input | per deck question: "Look at: {lookAt}", label = bound question, textarea placeholder "Your analysis..." | ComparisonSection.tsx:281-297 | textarea `id="{ticker}-{q.id}"`, class `textarea`, rows 4, autosave 650 ms. Convex ids `{q.id}` and `{q.id}.attempts`. "Write an answer first" on empty submit. |
| IND-CMP-13 | button | "Submit" | ComparisonSection.tsx:300-308 | Increments attempts, calls tutor; reading given after `READING_AFTER_ATTEMPTS` (=2). |
| IND-CMP-14 | button | "Show the tutor's reading" | ComparisonSection.tsx:309-317 | AI cache questionId `{id}.{reading|tutor}.{attempt}.{djb2(answer)}`. |

## IND-STAT. Data status
| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-STAT-01 | section | "Live data unavailable - showing simulated placeholder data" + "The analysis backend could not be reached, so every figure on this page is a synthetic example. Do not use these numbers for real analysis." | components/DataStatusBanner.tsx:10-28; IndividualPage.tsx:250 | `role="alert"`; when `status==="api_down"` (mock data). Hyphen in heading is existing copy. |
| IND-STAT-02 | button | PanelLoadError (what "company analysis", message = rate-limit sentence) + "Retry" | DataStatusBanner.tsx:40-55; IndividualPage.tsx:255-261 | When `status==="rate_limited"`; bumps `attempt` to refetch. |

## IND-PRIN. Principles
| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-PRIN-01 | toggle | eyebrow "Principles", h2 "Analyzing a Single Company", "Read"/"Hide" | components/PrinciplesBlock.tsx:49-73; IndividualPage.tsx:263 | `aria-expanded`. localStorage `ifed.principles.open.individual` ("1"/"0"). Collapsed by default. |
| IND-PRIN-02 | section | Markdown body (10 `##` sections) | PrinciplesBlock.tsx:74-78 | Owner copy: content/principles/individual.md (via lib/principlesContent.ts `getPrinciples`). Scroll box `max-h-[72vh]`. |

## IND-LIVE. Live price
`<LivePrice ticker={ticker}/>` IndividualPage.tsx:265. Refresh every 15 min + 1 s countdown.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-LIVE-01 | metric | "Fetching live quote for {ticker}..." | components/LivePrice.tsx:62-71 | loading state. |
| IND-LIVE-02 | metric | "{ticker} isn't recognised by Yahoo Finance, so no live price is available. Historical financials from financials.db are still shown below." | LivePrice.tsx:73-81 | not_found. |
| IND-LIVE-03 | metric | "Live quote unavailable ({err}). Historical analysis below is still based on real data from financials.db." | LivePrice.tsx:83-91 | error. |
| IND-LIVE-04 | section | eyebrow "Live · Yahoo Finance · {exchange}" (pulsing dot), h2 "{ticker} {currency if not USD}" | LivePrice.tsx:104-115 | |
| IND-LIVE-05 | metric | "updated {HH:MM} · next in {MM:SS}" | LivePrice.tsx:117-119 | |
| IND-LIVE-06 | button | refresh icon, tooltip "Refresh quote now" | LivePrice.tsx:120-127 | `btn-ghost`; disabled while loading. |
| IND-LIVE-07 | metric | "Last price" $x.xxx + day change "(+x.xxx%)" + "prev close $x" | LivePrice.tsx:133-149 | gain/loss colour by sign. |
| IND-LIVE-08 | chart | "Today's range" range bar (low, high, marker at price) | LivePrice.tsx:152-155, 183-206 | |
| IND-LIVE-09 | chart | "52-week range" range bar | LivePrice.tsx:158-161 | |
| IND-LIVE-10 | metric | "Market cap", "Volume", "Day high", "Day low" | LivePrice.tsx:165-178 | 4 stats. |

## IND-OVR. Business Overview & SWOT
IndividualPage.tsx:267-281.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-OVR-01 | section | h2 "Business Overview & SWOT" | IndividualPage.tsx:268-272 | |
| IND-OVR-02 | toggle | "Expand all" / "Collapse all" | QualitativeBlock.tsx:129-148 | |
| IND-OVR-03 | deck | groups "What This Company Does", "SWOT" | IndividualPage.tsx:273-280 | Owner copy: lib/questions.ts `QUALITATIVE_QUESTIONS.individual` groups at lines 699 and 715. localStorage `ifed.qual.open.individual.overview`. |

## IND-VAL. Valuation + Verdict card
Anchor `data-tour="individual-valuation"` (IndividualPage.tsx:284). Renders when `data.analysis`.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-VAL-01 | section | eyebrow "Valuation + Verdict", h2 "{ticker} , Quality Score" | components/ValuationCard.tsx:26-35 | "Quality Score" is a MetricTerm (opens definition). Leading " , " is existing markup. |
| IND-VAL-02 | chart | QualityGauge ring "{score} / 100" | ValuationCard.tsx:37, 100-130 | Stroke colour bands 75/60/45/30 (hex literals). |
| IND-VAL-03 | metric | "Verdict" + `verdict.label` | ValuationCard.tsx:38-46 | colour by qualityScore bands. |
| IND-VAL-04 | section | "Intrinsic Valuation" panel | ValuationCard.tsx:132-238 | Model label MetricTerm + first rationale. |
| IND-VAL-05 | toggle | StageToggle "1-stage" / "2-stage" / "3-stage" + "Recommended" badge | components/individual/StageToggle.tsx:27-91 (used ValuationCard.tsx:193-201) | `showNote={false}` here. Disabled stage title = variant reason. localStorage `ifed.valuation.stages.{ticker}` (lib/stageStore.ts:15). Shared with Valuation section. |
| IND-VAL-06 | link | "Why stages matter" | StageToggle.tsx:76 | DefinitionLink 883. |
| IND-VAL-07 | metric | "Intrinsic / share" | ValuationCard.tsx:203-205 | follows the active stage variant. |
| IND-VAL-08 | metric | "Implied price" | ValuationCard.tsx:206-210 | "not applicable" when priceComparison refused. |
| IND-VAL-09 | metric | "Margin of safety" | ValuationCard.tsx:211-215 | colour bands ±25. |
| IND-VAL-10 | metric | growthUsedLabel(kind, "Growth used") | ValuationCard.tsx:216-218 | label from lib/growthUsedLabel.ts. |
| IND-VAL-11 | metric | refusal reason / notApplicableReason lines | ValuationCard.tsx:219-226 | |
| IND-VAL-12 | metric | "Discount {x}% · Terminal {y}% · {n}yr explicit / · perpetuity" | ValuationCard.tsx:227-234 | |
| IND-VAL-13 | table | "Latest Ratios" 2-col grid: ROE, ROIC, ROA, ROS, Gross margin, Asset turnover, Current ratio, Quick ratio, Debt service cov, Interest cov, Debt/Equity, Debt/Assets, Net debt/EBITDA, Div yield, P/E, P/B, EV/EBIT, PEG, Income quality, FCF/Total debt, Sloan accruals, SBC/Revenue | ValuationCard.tsx:240-287 | 22 MetricTerm labels (each opens definition). Latest year only. |
| IND-VAL-14 | table | "Cash Generation (last 5y)": Year, NOPAT, OCF, FCF | ValuationCard.tsx:289-320 | last 5 rows, ascending (oldest first). NOPAT/OCF/FCF headers are MetricTerms. |
| IND-VAL-15 | metric | "Strengths ({n})" list / "No strengths met quality thresholds." | ValuationCard.tsx:59-75 | |
| IND-VAL-16 | metric | "Weaknesses ({n})" list / "No flagged weaknesses." | ValuationCard.tsx:76-92 | uses U+2212 "−" bullet (load-bearing char rule). |
| IND-VAL-17 | definition-set | DefinitionsBlock "Quality score & ratio definitions" | ValuationCard.tsx:95 | Inert (renders null, DefinitionsBlock.tsx:23-31). Keep the call or delete deliberately; nothing visible. |

## IND-VERT. Vertical (Common-Size) Analysis
Renders when `data.analysis`; hidden if all three tables empty. IndividualPage.tsx:289-291.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-VERT-01 | toggle | h3 "Vertical (Common-Size) Analysis" + sub "income & cash flow as % of revenue · balance as % of total assets" | components/individual/VerticalAnalysisSection.tsx:83-97 | `aria-expanded`; collapsed by default; no persistence. |
| IND-VERT-02 | link | "How common-size analysis works" | VerticalAnalysisSection.tsx:101 | DefinitionLink 81. |
| IND-VERT-03 | table | "Income statement" (base · Revenue). Columns: "Line item", then years | VerticalAnalysisSection.tsx:18-70, 102 | Years from `analysis.years` filtered to those with data, ascending. Row labels are MetricTerms (scope verticalIncome). Values x.xxx%. |
| IND-VERT-04 | table | "Balance sheet" (base · Total Assets) | VerticalAnalysisSection.tsx:103 | same layout. |
| IND-VERT-05 | table | "Cash flow statement" (base · Revenue) | VerticalAnalysisSection.tsx:104-106 | only when `vertical.cashflow`. |

## IND-HIST. Statement Trends
Anchor `data-tour="individual-history"` (IndividualPage.tsx:293), tour steps "history" and "define" (demo opens definition 2).

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-HIST-01 | section | h2 "Statement Trends" | components/individual/HistoricalFinancialsSection.tsx:48-52 | Returns null if no metrics. |
| IND-HIST-02 | toggle | one tile button per metric: name (MetricTerm asSpan), bar sparkline, latest value, delta since start | HistoricalFinancialsSection.tsx:54-95 | `aria-expanded`; one open at a time. Delta "+x.xxxpp" for % else "+N%". Sparkline: components/individual/Sparkline.tsx (bar variant; "no series" when <2 points). Series ascending. |
| IND-HIST-03 | section | expanded MetricBlock (embedded) | HistoricalFinancialsSection.tsx:97-107; components/MetricBlock.tsx | Below the grid. See IND-HIST-04..15. |
| IND-HIST-04 | metric | header: big number `{metric.number}`, eyebrow "Metric", frequency, "rate of change", "NBER recession", h3 name, "As of · {period}", latest value, "▲/▼ x% since {start}" | MetricBlock.tsx:316-366 | |
| IND-HIST-05 | toggle | time window "1Y" "5Y" "10Y" "20Y" "All" | MetricBlock.tsx:374-397 | `role="group" aria-label="Time period"`, `aria-pressed`; titles "Last N years" / "Full history". Default ALL. |
| IND-HIST-06 | toggle | variant "Nominal"/"Real" (or payload labels) | MetricBlock.tsx:398-427 | only when `altTrend`. aria-label "Series variant". |
| IND-HIST-07 | toggle | "Level" / "YoY %" | MetricBlock.tsx:428-458 | aria-label "Chart units"; YoY title "Percent change from a year ago". Tour copy names this toggle. |
| IND-HIST-08 | metric | "{n} pts · {start} → {end}" | MetricBlock.tsx:459-463 | |
| IND-HIST-09 | chart | top chart, label "Annual Trend (end-of-year)" / "Trend" / "% Change from Year Ago" / "Level Over Time" | MetricBlock.tsx:466-612 | Bar chart (bar metrics; last bar gold) or split pos/neg area + line (YoY) or gold area (level). X = period (year ticks), Y = unit-formatted; tooltip value + name; recession areas; right-edge latest label. Period ascending. Gradient id `g-{metric.id}`. |
| IND-HIST-10 | section | RecessionLegend | MetricBlock.tsx:613 | when visible bands. |
| IND-HIST-11 | metric | "Period-over-Period % Change" tiles, "highlighted when \|Δ\| ≥ 20%" | MetricBlock.tsx:617-668 | annual non-ROC only; ascending. |
| IND-HIST-12 | metric | "Lookback Snapshots" 1y/3y/5y/10y | MetricBlock.tsx:671-712 | sub-annual only. |
| IND-HIST-13 | chart | "Historical" line chart + Start / Latest / "Δ %" or "Δ pp" | MetricBlock.tsx:715-784 | X period, Y unit; dots on annual. |
| IND-HIST-14 | metric | "Definition", "Analysis", "Vertical Analysis" blocks | MetricBlock.tsx:786-819 | backend text (`metric.definition`, `metric.analysis`). |
| IND-HIST-15 | question-set | MetricTrendQuestion, persisted: question from `historicalTrendQuestion(name)`, hint "Historical trend analysis. Explain using AI reads the chart's actual trajectory against the investing texts." | HistoricalFinancialsSection.tsx:100-106; components/MetricTrendQuestion.tsx:73-108 | Convex section individual, scopeKey `stmt-{metric.id}`, questionId `q-history`; textarea id `stmt-{id}-q-history`. Only when trend ≥2 points. |
| IND-HIST-16 | definition-set | DefinitionsBlock "Statement trend definitions" numbers [82,84,94,100,93,24,25,127,140,148,2,3,6,39,12,8] | HistoricalFinancialsSection.tsx:14, 110-115 | Inert (renders null). |

## IND-PS. Per-Share Trends
Renders when `analysis.perShareHistory` and ≥1 tile with ≥2 points.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-PS-01 | section | h2 "Per-Share Trends" | components/individual/PerShareSection.tsx:53-56 | |
| IND-PS-02 | chart | 10 tiles (in order): "Revenue / Share", "EPS (Net Income / Share)", "OCF / Share", "FCF / Share", "Book Value / Share", "Cash / Share", "Tangible BV / Share", "Equity / Share", "Capex / Share", "Interest Debt / Share" | PerShareSection.tsx:12-23, 58-78 | Each: MetricTerm label, bar sparkline (years ascending), latest value (currency, not compact), % change since first year. Tile hidden if key missing or <2 points. |
| IND-PS-03 | definition-set | DefinitionsBlock "Per-share metric definitions" | PerShareSection.tsx:80 | Inert. |

## IND-DUP. 5-Factor ROE Decomposition
Renders when `analysis.dupont`.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-DUP-01 | section | h2 "5-Factor ROE Decomposition" | components/individual/DupontSection.tsx:41-45 | No DefinitionLink "How this works" in this section (factor labels are MetricTerms). |
| IND-DUP-02 | metric | factor chain: "Tax Burden" (NI / EBT), "Interest Burden" (EBT / EBIT), "EBIT Margin" (EBIT / Revenue), "Asset Turnover" (Revenue / Avg Assets), "Financial Leverage" (Avg Assets / Avg Equity) × ... = "ROE" (NI / Avg Equity) | DupontSection.tsx:16-22, 48-69 | 6 MetricTerm labels; ×/= operators. |
| IND-DUP-03 | metric | "product {x}× = / ≈ ROE {y}%" | DupontSection.tsx:73-76 | CheckCircle2 or AlertCircle by `reconciles`. |
| IND-DUP-04 | metric | "Net margin (Tax × Interest × EBIT Margin) = {x}%" | DupontSection.tsx:77-79 | |
| IND-DUP-05 | tooltip | "reported ROE (period-end equity) = {x}%" title "Stored ROE uses period-end equity; the decomposition uses average equity." | DupontSection.tsx:80-84 | when `roeReported`. |
| IND-DUP-06 | table | eyebrow "History · FY{first}–{last}". Columns: "Lever", then years. Rows: Tax Burden, Interest Burden, EBIT Margin, Asset Turnover, Financial Leverage, "= ROE" | DupontSection.tsx:89-136 | last 8 rows, ascending (oldest left). Only when >1 row. Row labels plain text (not MetricTerm). |
| IND-DUP-07 | definition-set | DefinitionsBlock "DuPont lever definitions" | DupontSection.tsx:138 | Inert. |

## IND-LEV. Leverage ROE Decomposition
Renders when `analysis.leverageRoe` and `applicable`. Sits directly under DuPont.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-LEV-01 | section | h2 "Leverage ROE Decomposition" + intro "The same ROE read a second way. ..." | components/individual/LeverageRoeSection.tsx:76-83 | Intro copy frozen. |
| IND-LEV-02 | link | "How this model works" (prominent) | LeverageRoeSection.tsx:84-86 | DefinitionLink 850. |
| IND-LEV-03 | metric | eyebrow "FY{latestYear}" | LeverageRoeSection.tsx:92 | |
| IND-LEV-04 | tooltip | "latest computable year · FY{dataThroughYear} lacks a reported interest expense" (title explains) | LeverageRoeSection.tsx:93-97 | when `staleLatest`. |
| IND-LEV-05 | table | headline 1-row table: "ROIC", "Book D/E", "Book Interest Rate", "Tax Rate", "ROE" | LeverageRoeSection.tsx:66-72, 99-145 | Header and value cells are MetricTerms; value title "Open the {label} definition and its history". ROE accent gold. |
| IND-LEV-06 | metric | eyebrow "The identity": ROE = ROIC + D/E × [ROIC − after-tax cost of debt] | LeverageRoeSection.tsx:148-166 | each figure clickable (MetricValue). Uses U+2212. |
| IND-LEV-07 | metric | "Spread" tile, sub "ROIC − i(1−t)" | LeverageRoeSection.tsx:170-180 | red when spread negative. |
| IND-LEV-08 | metric | "Leverage Gain" tile, sub "D/E × spread" | LeverageRoeSection.tsx:182-192 | |
| IND-LEV-09 | metric | "From leverage" tile, sub "share of ROE" | LeverageRoeSection.tsx:194-202 | |
| IND-LEV-10 | metric | "modelled {x} ≈/vs reported {y}" | LeverageRoeSection.tsx:207-210 | |
| IND-LEV-11 | button | "gap {x}, non-operating profit the identity cannot see" | LeverageRoeSection.tsx:211-220 | when not reconciling; opens def 850; title "Why the two ROE figures differ. Click to read the model overview." |
| IND-LEV-12 | table | eyebrow "History · FY{first}–FY{last}". Columns: "Term", then years. Rows: ROIC, Book D/E, Book Interest Rate, Tax Rate, After-Tax Cost of Debt, Spread, Leverage Gain, "= ROE" | LeverageRoeSection.tsx:226-289 | last 8 rows ascending; row labels MetricTerms; negatives red for Spread/Leverage Gain. |
| IND-LEV-13 | deck | eyebrow "Interpreting this ROE" + "Answer these in your own words first. ..." | LeverageRoeSection.tsx:292-306 | QualitativeBlock onlyTitles "ROE Sustainability & Leverage" (lib/questions.ts:872). localStorage `ifed.qual.open.individual.leverage-roe`. Title excluded from bottom bank (IndividualPage.tsx:502). |

## IND-FT. Fundamental Trends
Renders when `analysis.metricHistory` and `metricMeta` non-empty.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-FT-01 | section | h2 "Fundamental Trends" | components/individual/MetricsTrendsSection.tsx:32-35 | |
| IND-FT-02 | section | one h3 per backend group (`meta.group`), registry order | MetricsTrendsSection.tsx:38-43 | Groups and labels come from backend `metricMeta`, not frontend copy. |
| IND-FT-03 | chart | tile per metric: MetricTerm label, bar sparkline, latest (formatMetricValue), delta | MetricsTrendsSection.tsx:45-68 | Series from `seriesFromHistory` (years ascending). |
| IND-FT-04 | definition-set | DefinitionsBlock "Fundamental metric definitions" | MetricsTrendsSection.tsx:75 | Inert. |

---


## Valuation (section key: ValuationSection; no DOM id; mounted `key={ticker}` inside `<ErrorBoundary compact>`)

Renders when `data.analysis && ticker` (IndividualPage.tsx:326-336). Paths below are relative to `frontend/src/`. "MT" means the label is wrapped in `<MetricTerm ... asSpan>`, so clicking it opens the definition sidebar. That click behaviour must survive.

### Shell, value strip, inputs table, tabs (components/individual/ValuationSection.tsx)

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-VAL-01 | section | Valuation | ValuationSection.tsx:113-115 | `<section className="panel ...">` with an h2 |
| IND-VAL-02 | link | How this works | ValuationSection.tsx:116 | DefinitionLink 889, prominent |
| IND-VAL-03 | metric (strip) | Value strip: one tile per method | ValuationSection.tsx:119-121, 228-255 | Renders when `items.length>0 || price.value!=null`. Tile labels come from lib/valuationStrip.ts:53-75 `stripItems`: "Model DCF" (def 71), "Your story" (890), "Dividend discount" (74), "FCFE" (74), "Excess return" (73), "Economic profit (EVA)" (72). Each label is MT. The value is a per-share figure, or for story the storyNote text ("Valuing the story", an error, or a refusal reason), else "n/a" |
| IND-VAL-04 | metric | Current price | ValuationSection.tsx:243-252 | MT. Shows `price.refusal` text in place of the value when there is one (stripPrice, valuationStrip.ts:84) |
| IND-VAL-05 | table | Inputs compare table | ValuationSection.tsx:123-129, 258-307 | Renders only when FCFF applies (`forecastApplies`). Columns: Input / Model / Story (INPUT_COLUMNS :46-49). Rows from valuationStrip.ts:113-132 `inputRows`, in this order: Revenue growth (188), Target operating margin (892), Stable growth (893), Return on new capital (822), WACC (183), Sales to capital (45), Number of stages (883). Every row label is MT. Values use formatInput: rate as 3dp %, ratio as 3dp x, count raw. No period axis |
| IND-VAL-06 | button | Open the Story tab | ValuationSection.tsx:297-303 | Shows with the text "The Story column fills once you turn your story into numbers." when there is no stored story. Switches to the story tab and writes the tab key |
| IND-VAL-07 | toggle (tablist) | Tabs labelled by aria "Valuation methods": Model · Story · Your numbers · Reverse DCF · Equity models · Economic profit | ValuationSection.tsx:133-149; labels valuationStrip.ts:153-160 | `role="tablist"` with `role="tab"` buttons and `aria-selected`. Order and availability: valuationStrip.ts:173-181. Model and Reverse DCF show when a forecast exists. Story and Your numbers show only when FCFF applies. Equity shows when DDM, FCFE or RI is applicable. Economic profit shows when `forecast.eva`. Initial tab: the stored tab, else equity when FCFF does not apply, else the first tab (:184-188). localStorage `ifed.valuationTab.{ROUTE ticker}` (:190; read :51-57, written :101-108) |
| IND-VAL-08 | section (tabpanel) | `role="tabpanel"` aria-label = the active tab's label | ValuationSection.tsx:151-220 | Wrapped in ErrorBoundary compact |

### Tab "Model" (FCFF): ForecastSection (components/individual/ForecastSection.tsx)

Rendered at ValuationSection.tsx:153-161 when `tab==="model" && forecast`.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-FCFF-01 | section | FCFF Firm Valuation | ForecastSection.tsx:173, 304 | h3. ForecastFrame shows the same heading in the loading, refusal and not-applicable states |
| IND-FCFF-02 | link | How the FCFF model and WACC work | ForecastSection.tsx:305 | DefinitionLink 71 |
| IND-FCFF-03 | toggle | Model's numbers / My story's numbers | ForecastSection.tsx:61-64, 146-167 | `role="group"` aria-label "Which numbers the valuation uses", with `aria-pressed` buttons. Renders only when a stored story exists and the forecast is applicable. Writes localStorage `ifed.story.mode.{ROUTE ticker}` (lib/storyStore.ts:36, setStoryMode :115) |
| IND-FCFF-04 | text/button | "Running the valuation on your story's numbers." + Try again | ForecastSection.tsx:128-143 | Story mode while loading or after an error. The Try again button calls `story.retry` |
| IND-FCFF-05 | text | Not-applicable reason, fallback "FCFF/EVA is not applicable for this sector." | ForecastSection.tsx:211-222 | When `f.applicable===false`. AlertTriangle icon |
| IND-FCFF-06 | question-set | Projections opening question (Q1) | ForecastSection.tsx:310 | QualitativeBlock, storageSuffix `projections-open`, defaultOpen, hideHeader. Data: lib/projectionsDeck.ts `PROJECTIONS_QUESTIONS[0]` (id `indiv.projections.growth_source`), built by `buildProjectionsOpening` |
| IND-FCFF-07 | metric | Model Structure (story view): Number of stages | ForecastSection.tsx:313-321 | Only when `storyChecks` is set. MT def 883. Text from stageShapeLabel |
| IND-FCFF-08 | section | Model Structure | ForecastSection.tsx:324-353 | When `valuationSelection` is set (model view). Contains the StageToggle (IND-STG), the rationale list (`sel.rationale`), diagnostics lines with an AlertTriangle icon (`sel.diagnostics`), and the link below |
| IND-FCFF-09 | link | How the engine chooses a model | ForecastSection.tsx:349-351 | DefinitionLink 870 |
| IND-FCFF-10 | metric (tiles) | Assumption tiles: Horizon · Growth used · Operating margin · [Sales to capital · Return on capital after growth ends, story only] · Tax rate (effective) · ROIC · WACC · Net debt · Diluted shares · Exit P/FCF · Exit EV/EBITDA | ForecastSection.tsx:280-299, 356-363 | Every label is MT. The ROIC and WACC tiles carry a `calculation` formula tree (dcfRoicTree / dcfWaccTree), which opens FormulaTree in the DefinitionPanel sidebar (DefinitionPanel.tsx:335, part D) |
| IND-FCFF-11 | section | Growth Used | ForecastSection.tsx:365-373, 601-685 | When `f.growthReconciliation`. Tiles (all MT): Growth used (highlighted) · Organic revenue trend · Base rate · Stable growth · Risk-free rate · Long-run nominal growth, each conditional. Explanatory text lines :635-647, 669-678 |
| IND-FCFF-12 | toggle | Stable growth: "lower of risk-free rate and long-run economy growth" / "risk-free rate" | ForecastSection.tsx:596-599, 648-668 | Only when `stableGrowthAlternatives.rf` exists. `aria-pressed`. localStorage `ifed.valuation.stableGrowth.{TICKER uppercased}` (lib/stableGrowthChoice.ts:11). Choosing rf changes the intrinsic value per share and the margin of safety, and adds the note at :415-420 |
| IND-FCFF-13 | link | How stable growth is set | ForecastSection.tsx:680 | DefinitionLink 821 |
| IND-FCFF-14 | link | How the margin target is set | ForecastSection.tsx:681 | DefinitionLink 823 |
| IND-FCFF-15 | section | Return on New Capital | ForecastSection.tsx:375, 687-714 | When `sel.stableReturnPolicy`. Tiles (MT): Cost of capital (stable phase) · Own normalized return · Share of excess kept · Cap (cost of capital + 3 points) · Industry aggregate return · Return on new capital (highlighted). Source sentence comes from STABLE_RETURN_SOURCE :572-578 (5 entries) |
| IND-FCFF-16 | link | How the return on new capital is set | ForecastSection.tsx:711 | DefinitionLink 822 |
| IND-FCFF-17 | section | Cost of Capital · true WACC | ForecastSection.tsx:377, 716-771 | When `f.waccBuild`. Scale icon. Location-adjustment note :747-754. Tiles (MT): Beta (bottom-up) or Beta (measured) · Risk-free (10Y) · Equity risk premium (implied / anchor / plain) · Country risk premium (conditional) · Cost of equity (formula tree) · Cost of debt (pre→after) (formula tree) · Interest coverage · Weights (E / D) · WACC (highlighted, formula tree) |
| IND-FCFF-18 | metric list | Valuation Bridge | ForecastSection.tsx:381-433 | `dl` of BridgeRows, each label MT: PV of explicit FCFF · + PV of terminal value · = Enterprise value · + Cash & investments · − Gross debt · − Minority interest · = Equity value · Chance the story ends (story only) · Intrinsic / share (gold headline) · Current price ("not applicable" on a price refusal) · Margin of safety (colour by band) · refusal text · cross-checks (model only): EV/EBITDA exit cross-check / share · P/FCF exit cross-check / share · β = 1 intrinsic / share · EV/EBITDA implied growth (conditional). The bridge follows the stage-toggle variant |
| IND-FCFF-19 | table | Projected Statements | ForecastSection.tsx:436-510 | Gated: until Q1 is answered it shows PROJECTIONS_COPY.gate plus the button IND-FCFF-20. Columns: Line, then one column per projection year, oldest to newest (`f.years`, or `baseYear + r.year` for a variant). Rows: Stage (high/transition, conditional) · Revenue · Operating margin · EBIT · EBIT × (1 − tax) · − Reinvestment · = FCFF · PV of FCFF · Cost of capital (conditional). Row labels are MT. Sticky first column. With zero rows it shows a single-stage sentence (:449-453) |
| IND-FCFF-20 | button | Show the projections anyway | ForecastSection.tsx:441-447 | Text from PROJECTIONS_COPY.showAnyway. Kept in state only, not persisted |
| IND-FCFF-21 | table | Sensitivity · intrinsic value / share | ForecastSection.tsx:527-567 | Corner header "WACC ＼ Growth". Columns: the growth axis (`f.sensitivity.growthAxis`). Rows: the WACC axis. The centre cell [2][2] is ringed, the centre row and column are tinted, and cell backgrounds are a gain/loss tint against price |
| IND-STG-01 | toggle | 1-stage / 2-stage / 3-stage (+ "Recommended" badge) | StageToggle.tsx:15-19, 43-75 | Disabled when a variant is not applicable, with `title` set to the reason (a tooltip). localStorage `ifed.valuation.stages.{ticker}` (lib/stageStore.ts:15). Used here (with `analysis.ticker`) and in the DDM card |
| IND-STG-02 | link | Why stages matter | StageToggle.tsx:76 | DefinitionLink 883 |
| IND-STG-03 | text | Accuracy note + "Scores and the verdict stay on the recommended structure; this view is a lens." | StageToggle.tsx:78-88 | When showNote and the variant has an accuracyNote |

### Next two years (inside Model tab): NextTwoYearsSection (components/individual/NextTwoYearsSection.tsx)

Rendered at ForecastSection.tsx:514-524 when projections are visible, the view is not a story view, and `nextTwoYears.applicable`. Mounted with `key={scope}`.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-N2Y-01 | section | Next two years | NextTwoYearsSection.tsx:141 | h4. Returns null when rows, modelYears or lastFiscalYear are missing |
| IND-N2Y-02 | table | Line · Last reported (FY{n}) · Model year 1 (FY{n}) · Model year 2 (FY{n}) · [Consensus (Yahoo Finance) → per year (FY{n} / Current year / Next year) → Average · Low to high · Analysts] · Your estimate → FY{n} FY{n} | NextTwoYearsSection.tsx:143-228 | Three-level header when consensus exists. Period order: last reported, then model years ascending, then consensus years, then the two estimate years. Rows (ROWS :21-30, labels MT): Revenue · Operating margin · After-tax operating profit · Reinvestment · Free cash flow · ROIC · EVA · Earnings per share. Consensus cells are filled only for revenue and EPS. Non-USD blocks print the ISO code |
| IND-N2Y-03 | input | Your estimate cells (2 per row) | NextTwoYearsSection.tsx:202-223 | Text input, inputMode decimal. aria-label "Your estimate, {label}, FY{year}". Placeholder "B" / "%" / "per share". When invalid: aria-invalid plus `title` tooltip "Not a number, so it was not saved". Saved to Convex `qualitative.saveAnswer` under id `indiv.projections.your_estimate` (projectionsDeck.ts:11), debounced 600 ms |
| IND-N2Y-04 | text | Your estimates could not be saved. | NextTwoYearsSection.tsx:230-232 | `role="alert"` on save error |
| IND-N2Y-05 | text | Consensus notes | NextTwoYearsSection.tsx:233-239 | Built by consensusNotes from PROJECTIONS_COPY (doesNotTie / databaseBehind / noCoverage) |
| IND-N2Y-06 | question-set | Projections deck (Q2-Q4) | NextTwoYearsSection.tsx:240-242 | QualitativeBlock, storageSuffix `projections`, defaultOpen, hideHeader. Data: lib/projectionsDeck.ts `PROJECTIONS_QUESTIONS` (4 items total; Q2-Q4 here), title `PROJECTIONS_DECK_TITLE` = "Projections", `PROJECTIONS_COPY` (5 keys) |

### Growth Reconciliation (inside Model tab): GrowthReconciliationSection

Rendered at ValuationSection.tsx:162-167 when `forecast.growthReconciliation`.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-GREC-01 | section | Growth Reconciliation | GrowthReconciliationSection.tsx:72-74 | h3 |
| IND-GREC-02 | metric | Life-cycle stage badge: Emerging / High growth / Mature / Declining (+ "· low confidence") | GrowthReconciliationSection.tsx:38-50, 75-86 | When `lifecycle.applicable`. Sprout icon, tinted per stage |
| IND-GREC-03 | link | What is fundamental growth? | :89 | DefinitionLink 519, prominent |
| IND-GREC-04 | link | How the life-cycle stage is set | :90 | DefinitionLink 521 |
| IND-GREC-05 | link | How the organic revenue trend is measured | :91-93 | DefinitionLink 820, when organicTrend is set |
| IND-GREC-06 | metric (tiles) | Its own history · Organic revenue trend · What its reinvestment supports · Growth used less what reinvestment supports (flag tone) · [else What its fundamentals fund · Gap between them] · Efficiency term (shown, not projected) · The model uses | :98-120 | All MT. The tile strings are asserted by GrowthReconciliationSection.test.tsx:25-41, including that "What its fundamentals fund" is absent on the damodaran fields |
| IND-GREC-07 | text | Consistency-gap warning ("The growth used and the growth its reinvestment supports are far apart...") | :122-129 | When hasClean and consistencyFlag. The test asserts the word "far" (test:33) |
| IND-GREC-08 | text | methodUsed sentence + damodaran "Nothing here is clamped..." | :131-143 | |
| IND-GREC-09 | link | How sales-to-capital works | :146 | DefinitionLink 520, when reinvestmentMethod is salesToCapital |
| IND-GREC-10 | link | Why that source runs out | :147-149 | DefinitionLink 523, when efficiencyTerm > 0 |
| IND-GREC-11 | toggle (disclosure) | How the growth rate is estimated | components/GrowthExplainer.tsx:25-58 | Collapsed by default, `aria-expanded`. Body: `PARAS` (6 paragraphs, :10-18), owner-grounded copy, frozen |

### Tab "Story": StorySection + StoryValuation

Rendered at ValuationSection.tsx:171-173.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-STORY-01 | section | Your Story of {name} | StorySection.tsx:130 | h3 |
| IND-STORY-02 | link | How a story becomes a value | StorySection.tsx:131 | DefinitionLink 890 |
| IND-STORY-03 | deck | "Your Story" deck | StorySection.tsx:134-142 | QualitativeBlock, storageSuffix `story`, defaultOpen, hideHeader. Data: lib/questions.ts `QUALITATIVE_QUESTIONS.individual`, group titled `STORY_DECK_TITLE` = "Your Story" (questions.ts:31, group at :948-1072, 11 questions: indiv.story.market ... indiv.story.synthesis, indiv.story_test, indiv.big_market). `{company}` is filled by lib/story.ts `buildStoryDeck`. Excluded from the bottom bank (IndividualPage.tsx:509) |
| IND-STORY-04 | button | Turn my story into numbers / Turning your story into numbers... | StorySection.tsx:145-152 | `.btn-gold`, disabled while busy. Runs AI research and conversion only on click. Writes localStorage `ifed.story.conversion.{ROUTE ticker}` (storyStore.ts:35) |
| IND-STORY-05 | text | Status lines: error message · stage ("Turning the answers into numbers (about a minute)") · "Valuing the story" · per-question progress list | StorySection.tsx:153-168 | Progress labels at :36-41 (Researching / AI answered / AI built on your answer / Research failed, your answer was used). Question short names: lib/story.ts `STORY_QUESTION_LABELS` (11 entries) |
| IND-STORY-06 | section | AI's answers | StorySection.tsx:171-195 | One `<details>`/`<summary>` per AI-answered question: "AI's answer: {label}" or "AI built on your answer: {label}", with the text and a sources list |
| IND-STORY-07 | table | Input · Source · What your story says · Number · Proof · Checked | StorySection.tsx:34, 197-246 | When a story is stored. Rows: lib/story.ts `STORY_INPUTS` (9 rows: Total market · Market growth, next 10 years · Market share in year 10 · Target operating margin · Sales to capital · Chance the story ends · What owners get if it ends · Return on capital after growth ends · Number of stages). Input labels are MT. The Checked cell is green for Verified / Used..., gold otherwise. No period axis |
| IND-STORY-08 | metric list | Revenue growth, next 5 years (188) · Implied market share in year 10 (882) · Return on the story's new investment (48) · Stable growth after year 10 (893) · Risks the cost of capital leaves out (183) · Weakest link (890) · Strongest counter-story (890) | StorySection.tsx:248-278, 288-297 | StoryLine rows. Labels are MT with the numbered def. Each is conditional on checks or conversion fields |
| IND-STORY-09 | text | story error / not-applicable reason | StorySection.tsx:280-281 | |
| IND-SV-01 | section | Your story's valuation | StoryValuation.tsx:30 | Renders when storyForecast is ready |
| IND-SV-02 | metric | Number of stages: {shape} | StoryValuation.tsx:31-34 | MT |
| IND-SV-03 | table | Year · Revenue · Operating margin · After-tax operating profit · Reinvestment · Free cash flow · Present value | StoryValuation.tsx:11-18, 43-73 | Rows are projection years, oldest to newest (`f.years[i]` or baseYear+year). Header labels are MT with STORY_VALUATION_DEFS. With zero rows it shows a single-stage sentence |
| IND-SV-04 | metric list | Terminal value · Present value of the terminal value · Sum of the present values of the cash flows · Enterprise value · + Cash · − Gross debt · − Minority interest · = Equity value · Value per share if the story works · Chance the story ends · Adjustment for the chance the story ends · Value per share from your story (gold) · Current price (+ refusal text) | StoryValuation.tsx:76-103 | `Line` component (exported, reused by ReverseDcfValuation). All MT |

### Tab "Your numbers": DcfLabPanel (components/individual/DcfLabPanel.tsx)

Rendered at ValuationSection.tsx:176-184 when `tab==="lab" && forecast`.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-LAB-01 | section | Your numbers | DcfLabPanel.tsx:114 | h3 + intro sentence :115-118 |
| IND-LAB-02 | link | How this works | :119 | DefinitionLink 895 |
| IND-LAB-03 | text/button | Not-applicable reason · "Loading the model's numbers" · error + Try again · defaults refusal | :122-134 | Try again calls `defaults.retry` |
| IND-LAB-04 | button | Load my story's numbers | :254-256 | `.btn-gold`, only when a story valuation exists |
| IND-LAB-05 | button | Reset all to the model | :257-259 | `.btn-outline`. Disabled when nothing changed and the store is not stale |
| IND-LAB-06 | text | "All inputs are the model's numbers." / "You changed {n} of {N} inputs." | :260-262 | |
| IND-LAB-07 | text | Stale-base-year warning ("Your numbers were typed against the FY... statements...") | :264-268 | When `store.stale` |
| IND-LAB-08 | section ×6 | Growth · Profit · Reinvestment · Cost of capital · From business to shares · End value and survival | :272-291; lib/dcfLab.ts `LAB_GROUPS` (6) | One panel per group |
| IND-LAB-09 | input ×28 | One field per lib/dcfLab.ts `LAB_FIELDS` (28 fields: label, suffix, help sentence, def) | FieldRow :311-423 | `<label htmlFor>` with input id `dcf-lab-{key}`. Label is MT. Shows "Changed" badge, "Model: {value}", a "Reset" link-button, the help text, the invalid hint "Type a number. The last number you typed is still used.", an out-of-range hint, and kept-rule text (lib/dcfLab.ts `RULE_TEXT`, 13 entries). Choice fields (reinvestment, endValue) render a `<select>` with options from `CHOICE_LABELS` (4). Stored in localStorage `ifed.dcfLab.{TICKER}` (lib/dcfLabStore.ts:22) |
| IND-LAB-10 | toggle (checkbox) | Use one flat rate for every year | :364-377 | WACC field only. Unchecked hides the WACC text input |
| IND-LAB-11 | question-set | Your Reasons (3 questions, one under each of highGrowthYears, revenueGrowth, targetMargin) | :230-247 | QualitativeBlock, storageSuffix `dcf-lab`, defaultOpen, hideHeader. Data: lib/dcfLab.ts `LAB_REASON_QUESTIONS` (3), `LAB_REASONS_TITLE` = "Your Reasons" |
| IND-LAB-12 | metric panel | Value on your numbers | ResultHeader :425-477 | Sticky aside (`lg:sticky`), `aria-busy`. "Valuing your numbers" while pending, then error or refusal text. "Value per share on your numbers" (MT, gold 4xl). Rows (MT): The model's value per share · Current price · Margin of safety · Share of value in the end value. Price-refusal text |
| IND-LAB-13 | metric list | Numbers the site kept | :460-472 | h5 + one list item per kept input with its rule text |
| IND-LAB-14 | table | Year by year | YearTable :493-548 | Columns: Year · Revenue growth · Revenue · Operating margin · After-tax operating profit · Reinvestment · Free cash flow · Cost of capital · Present value (headers MT). Rows are years, oldest to newest. Dimmed to opacity-40 while pending. With zero rows it shows a stable-company sentence |
| IND-LAB-15 | metric list | From the business to the value per share | Bridge :550-578 | Rows (MT): Cost of capital, forecast years · Cost of capital after growth ends · Sum of the present values of the cash flows · Present value of the terminal value / ...of the sale of the assets · Enterprise value · + Cash · − Gross debt · − Minority interest · = Equity value · Value per share if the business survives · Chance the business fails · What owners get per share if it fails · Value per share on your numbers |

### Tab "Reverse DCF": ReverseDcfSection + ReverseDcfValuation + price deck

Rendered at ValuationSection.tsx:186-201.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-RDCF-01 | link | How market-implied growth works | ReverseDcfSection.tsx:53 | DefinitionLink 193, prominent. This tab has no heading of its own |
| IND-RDCF-02 | text/button | "Working out what today's price implies." / "Not applicable. {reason}" / error + Try again | :34-48 | |
| IND-RDCF-03 | text | Intro: "Today's price is ... a share; on the model's numbers ..." | :71-75 | |
| IND-RDCF-04 | table | What the price implies | :77-112 | Columns: Driver · Model's number · What today's price needs · Firm history · Peer median · Peer top decile. Rows: lib/reverseBreakeven.ts `BREAKEVEN_DRIVERS` (4: Revenue growth · Target operating margin · Return on capital after growth ends · Sales to capital). Driver label is MT. An unsolved driver shows its statusSentence in place of the number |
| IND-RDCF-05 | section | The valuation that justifies today's price | ReverseDcfValuation.tsx:40 | Returns null when there is no modelValuation |
| IND-RDCF-06 | toggle | Driver picker (one button per solvable driver, labels from BREAKEVEN_DRIVERS) | ReverseDcfValuation.tsx:43-59 | `role="group"` aria-label "Driver", `aria-pressed`. Kept in state only |
| IND-RDCF-07 | table ×2 | Two columns: "Model's numbers" and "At the price's assumption" | ReverseDcfValuation.tsx:60-65, 81-166 | Each column: h3 title; assumption rows (the changed row is highlighted gold); Stable growth rate (893); WACC (183); a year table with columns Year · Revenue · Operating margin · After-tax operating profit · Reinvestment · Free cash flow · Discount factor · Present value (rows are years in API order, `r.year`); Line rows Return on capital after growth ends · Terminal value + terminal formula · Present value of the terminal value · Sum of the present values of the cash flows · Enterprise value · + Cash · − Gross debt · − Minority interest · = Equity value · Diluted shares · Intrinsic / share (gold); verdict sentence |
| IND-RDCF-08 | text | "No single driver reaches today's price on its own, ..." + unsolved list | ReverseDcfValuation.tsx:67-76 | |
| IND-RDCF-09 | table ×2 | Value per share · {row driver} by {col driver} (growthMargin and growthRoic grids) | ReverseDcfSection.tsx:116-117, 128-177 | Corner header "{Row} ＼ {Col}" (both MT). The model cell is ringed, the model row and column are tinted, and cells are coloured by cellTint (green = at least the price). gridNote sentence below |
| IND-RDCF-10 | text | Plausibility lines | ReverseDcfSection.tsx:119-121 | From plausibilityLines |
| IND-RDCF-11 | deck | "What the Price Implies" deck | ValuationSection.tsx:190-199 | QualitativeBlock, storageSuffix `price`, hideHeader. Data: lib/questions.ts group `PRICE_DECK_TITLE` = "What the Price Implies" (questions.ts:35, group at :1075-1084, 7 questions indiv.price.*). Built by lib/story.ts `buildPriceDeck`. Excluded from the bottom bank (IndividualPage.tsx:510) |

### Tab "Equity models": EquityModelsSection + ResidualIncomeSection

Rendered at ValuationSection.tsx:203-214.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-EQ-01 | section | Dividend Discount & FCFE (+ "· recommended") | EquityModelsSection.tsx:43-45 | When DDM or FCFE exists |
| IND-EQ-02 | link | How the dividend discount and FCFE models work | :46 | DefinitionLink 74 |
| IND-EQ-03 | section | Method 2 · Dividend Discount | :72-74 | Banknote icon. NotApplicable component shows the reason, fallback "Not applicable." |
| IND-EQ-04 | toggle | StageToggle (DDM variants) | :79-86 | Same localStorage key as IND-STG-01 (`ifed.valuation.stages.{analysis.ticker}`) |
| IND-EQ-05 | metric (tiles) | Ke · Payout / Payout (aug.) · ROE · g → term | :87-95 | Plain labels, not MT |
| IND-EQ-06 | text | Augmented payout note | :96-103 | When buybacks are included |
| IND-EQ-07 | metric list | EPS₀ / DPS₀ · PV of dividends · + PV terminal price · DDM intrinsic / share · Current price · Margin of safety | :104-119 | Values follow the stage variant |
| IND-EQ-08 | table | Line · Y{n}... rows Growth · EPS · DPS · PV | :120-130, 209-245 | Columns are projection years Y1..Yn in API order. Sticky first column |
| IND-EQ-09 | text | H-model cross-check | :131-142 | h5 + sentence, when `ddm.hModel` |
| IND-EQ-10 | section | Method 3 · FCFE (regulatory capital) | :153-155 | Coins icon. NotApplicable |
| IND-EQ-11 | metric (tiles) | Ke · ROE · Equity/Assets · Reinvest g/ROE | :160-165 | |
| IND-EQ-12 | text | Growth source: {x}. | :166-170 | |
| IND-EQ-13 | metric list | Book value / share (BVPS₀) · PV of FCFE · + PV terminal · FCFE intrinsic / share · Current price · Margin of safety | :171-186 | |
| IND-EQ-14 | table | Line · Y{n}... rows EPS (ROE×BV) · − Equity reinvested · = FCFE · PV | :187-197 | |
| IND-RI-01 | section | Residual Income & P/B–ROE (+ "· recommended") | ResidualIncomeSection.tsx:152-161 | Not-applicable view :23-35 shows the reason plus "Actual P/B {x}." |
| IND-RI-02 | link | How residual income and justified P/B work | :158 | DefinitionLink 73 |
| IND-RI-03 | metric list | Valuation Bridge (per share): Book value / share (BVPS₀) · + PV of residual income · + PV terminal RI · RI intrinsic / share · Current price · Margin of safety | :55-73 | |
| IND-RI-04 | metric (tiles) | P/B vs ROE anchor: ROE (used) · Cost of equity · Justified P/B · Actual P/B · Fair value at justified multiple · verdict text | :76-90 | The verdict is green when it reads "cheap vs ROE" |
| IND-RI-05 | metric (tiles) | Projected Residual Income (per share): Ke · ROE current · Retention · Terminal g | :95-101 | |
| IND-RI-06 | table | Line · Y{n}... rows BVPS (begin) · − Equity charge · = Residual income · PV of RI | :102-140 | Shows "No projection rows." when empty |

### Tab "Economic profit": EVAValuationSection

Rendered at ValuationSection.tsx:216-218 when `forecast.eva`.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-EVA-01 | link | How the EVA valuation works | EVAValuationSection.tsx:69 | DefinitionLink 72. This tab has no heading |
| IND-EVA-02 | metric (tiles) | WACC · Invested Capital₀ · ROIC · ROIC − WACC · EVA₁ | :73-86 | MT |
| IND-EVA-03 | chart | ROIC − WACC spread · history | :88-93 | DefinitionChart (bar chart). Series: `metricHistory.roic_wacc_spread`, years ascending. X axis: year. Y axis: % (formatMetricValue). Tooltip. `isRateOfChange`, so the Value/YoY % toggle is hidden. Wrapper carries `data-definition-chart` (DefinitionChart.tsx:69). Needs at least 2 points |
| IND-EVA-04 | metric list | Valuation Bridge: Invested Capital₀ · + MVA (PV of future EVA) · = Enterprise value · + Cash & investments · − Gross debt · − Minority interest · = Equity value · EVA intrinsic / share · Current price · Margin of safety | :98-120 | MT |
| IND-EVA-05 | metric list | Three economic-profit forms: Perpetuity · EVA₁ / WACC · Constant-growth · EVA₁ / (WACC − g) · 2-stage (flat-EVA terminal), headline · "Cross-check vs FCFF DCF:" | :122-137 | |
| IND-EVA-06 | metric list | EV / NOPAT · actual vs justified: Actual EV / NOPAT · Justified EV / NOPAT · Actual ÷ justified · formula · "Below 1 means cheap." | :139, 193-209 | When `eva.evNopat` |
| IND-EVA-07 | table | Projected Economic Profit: Line · {years} with rows NOPAT · Invested capital · − Capital charge · = EVA · PV of EVA | :143-180 | Columns are `f.years`, oldest to newest. Row labels MT |
| IND-EVA-08 | text | Terminal EVA · PV · MVA footer | :181-184 | MT on "Terminal EVA" and "MVA" |

## Is This Growth Real? (anchor: `data-tour="growth-viability"`; IndividualPage.tsx:338-362)

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-GV-01 | section | Is This Growth Real? | IndividualPage.tsx:340-345 | Renders when `growthDeck.length > 0` (backend `analysis.growthViability.checks`) |
| IND-GV-02 | metric | {n} flagged | IndividualPage.tsx:346-350 | Count of checks with high or medium severity. Hidden at 0 |
| IND-GV-03 | link | How this section works | IndividualPage.tsx:352 | DefinitionLink 522, prominent |
| IND-GV-04 | deck | Growth-viability deck, grouped by `tier` | IndividualPage.tsx:354-360; lib/growthViability.ts `buildGrowthViabilityDeck` | QualitativeBlock, storageSuffix `growth`, hideHeader. The question text comes from the BACKEND (`c.question`, hint `c.detail`), not a frontend file, so the item count is dynamic. Question ids `growth-{ticker}-{check.id}`. Severity drives the flag |

## P/E vs growth and returns (section key: PeGrowthSection; no id; IndividualPage.tsx:366-370)

Renders when `analysis.peGrowth.applicable && ticker`, inside ErrorBoundary compact.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-PEG-01 | section | P/E vs growth and returns | PeGrowthSection.tsx:60-62 | h2 |
| IND-PEG-02 | link | How this panel works | :63-65 | DefinitionLink 910. Labels without a metric of their own open "P/E vs Growth and Returns" (:17) |
| IND-PEG-03 | metric card | Price and yield: P/E (forward) · Trailing P/E · Earnings yield · 10-year Treasury yield · Cost of equity · Earnings yield − cost of equity · source line | :70-82 | Every Figure label is MT. The source line reads either "Forward earnings: consensus, ..." or "No positive forward P/E in the analyst consensus, so the forward figures are n/a" |
| IND-PEG-04 | metric card | Growth: 5-year earnings growth · Historical 5-year growth (trend) · Consensus growth (next year) · PEG (quick glance only) · Sustainable growth (ROE × retention) · Reinvestment rate · Incremental ROIC | :84-92 | MT |
| IND-PEG-05 | metric card | Returns: Return on equity · Cost of equity · ROE − cost of equity · ROIC · WACC · ROIC − WACC | :94-101 | MT. Negative values render in the loss colour |
| IND-PEG-06 | table | Trend of both spreads · FY{first}–FY{last} | :104, 266-319 | When spreadHistory has more than 1 row. Columns: Spread, then the years in API order (ascending). Rows: ROE − cost of equity · ROIC − WACC (MT) |
| IND-PEG-07 | metric card | Fair P/E from growth and returns: formula line "Fair P/E = (1 − g ÷ ROE) ÷ (Ke − g) = x" · Stable growth (g in the formula) · Fair P/E · Actual P/E ÷ fair P/E · P/E with no value-adding growth (1 ÷ cost of equity) · Growth premium share of price | :108-123 | |
| IND-PEG-08 | metric card | What today's P/E implies: Growth the P/E implies (forever, at the ROE used) · Two-stage: growth for {n} years, then none that adds value · Implied return at consensus growth · Implied return − cost of equity · subhead "Implied growth vs deliverable growth" · Implied − sustainable growth · Implied − consensus growth | :125-142 | Bound fallback text at :31-35 |
| IND-PEG-09 | metric | Implied years of high growth (at {g}) | :146-155 | MT to the panel def |
| IND-PEG-10 | text | Your moat judgment · Does the company have a sustainable competitive advantage? | :156-163 | Reads the saved answer `ind.moat` (useSavedAnswer). Placeholder text when unanswered |
| IND-PEG-11 | table | Fair P/E sensitivity · cost of equity ＼ growth | :166-178, 330-375 | Corner header "Ke ＼ g". Columns: growthAxis. Rows: keAxis. Centre cell ringed. Gold log tint. Each cell has a `title` tooltip "Cost of equity X, growth Y: fair P/E Z" |
| IND-PEG-12 | metric (tiles) | Actual P/E · Rates −100 bp · Rates +100 bp | :172-176 | |
| IND-PEG-13 | table | Bear, base, bull · {n} years at each growth rate | :180-186, 383-413 | Columns: Case · Growth · Fair P/E · Actual ÷ fair. Rows are scenarios with a source sublabel (SOURCE_LABEL :377-381) |
| IND-PEG-14 | table | Peers{ · FY} · actual minus fair P/E, and P/E vs spread | :190, 415-476 | Columns: Company · P/E, FY-end · Fair P/E, trailing · Actual − fair · ROE − Ke. The subject row is highlighted. Tiles: Regression across peers · R² · peers in the fit · {ticker}: P/E minus the line. Notes for the no-fit and not-in-fit cases |
| IND-PEG-15 | question-set | P/E, Growth and Returns deck | :192-194 | QualitativeBlock, storageSuffix `pe-growth`, defaultOpen, hideHeader. Data: lib/peGrowthDeck.ts `PE_GROWTH_QUESTIONS` (3), `PE_GROWTH_DECK_TITLE`. Asserted by lib/peGrowthDeck.test.ts |


<!-- Part C: Credit Analysis through ESG. Paths relative to C:\Users\Zaki_Mir\Downloads\files\frontend\src. Page-order source: pages/IndividualPage.tsx:372-436. None of these sections carries a DOM id, anchor, or data-tour attribute; each is a bare <section className="animate-fade-up">. -->

## Credit Analysis (no anchor id; mounted pages/IndividualPage.tsx:372-374, condition `data.analysis.creditAnalysis`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-CRED-01 | section | Credit Analysis | components/individual/CreditAnalysisSection.tsx:64-67 | Returns null unless `credit.applicable`. h2. |
| IND-CRED-02 | metric (suffix) | · bank track | CreditAnalysisSection.tsx:67 | Only when `credit.kind === "bank"`. |
| IND-CRED-03 | link (definition) | How credit analysis works | CreditAnalysisSection.tsx:69 | `DefinitionLink number={545} prominent`. |
| IND-CRED-04 | metric | Composite credit score (score `/ 100`, band word, headline) | CreditAnalysisSection.tsx:74-88 | MetricTerm label (clickable). Card tint by `summary.band` (strong/adequate/weak/distressed/na, BAND_STYLE :26-32). Score toFixed(0). |
| IND-CRED-05 | metric | Synthetic rating | CreditAnalysisSection.tsx:90-118 | MetricTerm. Shows `rating.letter` or "n/a"; when `credit.notApplicable.syntheticRating` set, shows "Not applicable. {reason}" instead. |
| IND-CRED-06 | tooltip/badge | Investment grade / Below IG | CreditAnalysisSection.tsx:93-104 | Only when `rating.investmentGrade !== null`. |
| IND-CRED-07 | metric (card list) | one card per `metrics[]` item, label = `m.label` | CreditAnalysisSection.tsx:122-124, 176-192 | CreditMetricCard: MetricTerm label, severity badge "Pass"/"Watch"/"Fail"/"n/a" (SEV_LABEL :22-24), value (x unit = toFixed(3)+"x"), line "target >= / <= {threshold}". Count is data-driven. |
| IND-CRED-08 | metric | Debt capacity (headline + "Total debt / 3-yr avg free cash flow: {n}x") | CreditAnalysisSection.tsx:129-138 | Only `kind === "corporate"` and `debtCapacity`. |
| IND-CRED-09 | metric | Natural capital structure (headline + "Revenue-growth volatility: {pct}") | CreditAnalysisSection.tsx:139-160 | Only corporate + `capitalStructure`. Red tint + ShieldAlert icon when `mismatch`. Both labels are MetricTerm. pct toFixed(3). |
| IND-CRED-10 | metric (chip) | Altman Z-Score chip: `{label}: {value} · {headline}` | CreditAnalysisSection.tsx:165-168, 194-203 | Only when `forensic.altmanZ`. Label is MetricTerm. |
| IND-CRED-11 | metric (chip) | Beneish M-Score chip, same format | CreditAnalysisSection.tsx:165-169 | Only when `forensic.beneishM`. |

## Net Interest Margin (bank profitability; no anchor id; IndividualPage.tsx:376-378, condition `bankProfitability.applicable`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-BANK-01 | section | Net Interest Margin | components/individual/BankProfitabilitySection.tsx:31-34 | Null unless applicable. No DefinitionLink in this section (existing gap; keep as is). |
| IND-BANK-02 | metric | Latest Spread (eyebrow) / Net interest margin | BankProfitabilitySection.tsx:40-44 | Big gold figure, rate toFixed(3)%. |
| IND-BANK-03 | metric | Asset yield (interest income / assets) | BankProfitabilitySection.tsx:46 | Plain text label (not MetricTerm). |
| IND-BANK-04 | metric | − Funding cost (interest expense / assets) | BankProfitabilitySection.tsx:47 | Label starts with U+2212 minus (load-bearing char). |
| IND-BANK-05 | metric | Net interest income | BankProfitabilitySection.tsx:48 | `bn()` format $B/$M. |
| IND-BANK-06 | metric | Interest income / revenue | BankProfitabilitySection.tsx:49 | |
| IND-BANK-07 | chart (hand-built bars) | Net Interest Margin, history | BankProfitabilitySection.tsx:55-73 | div bars, one per `nimTrend` year, ascending as delivered; value label on top (NIM % toFixed(3)), x label `'YY`; height scaled to max NIM. No y axis. |
| IND-BANK-08 | tooltip | `{year}: NIM x% · yield y% · cost z%` | BankProfitabilitySection.tsx:65 | Native `title` on each bar. |
| IND-BANK-09 | metric (empty state) | No NIM history available. | BankProfitabilitySection.tsx:72 | When trend empty. |

## Deep Value (ValuationExtras; no anchor id; IndividualPage.tsx:380-382, condition `valuationAnchors`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-DEEP-01 | section | Deep Value | components/individual/ValuationExtrasSection.tsx:21-23 | |
| IND-DEEP-02 | link (definition) | How asset floors work | ValuationExtrasSection.tsx:25 | number 75. |
| IND-DEEP-03 | section (card) | Deep-Value Asset Floors | ValuationExtrasSection.tsx:43-45 | Anchor icon. |
| IND-DEEP-04 | metric | Current price | ValuationExtrasSection.tsx:47 | formatPerShare. Plain labels (not MetricTerm) throughout this card. |
| IND-DEEP-05 | metric | Graham Number (+ upside %) | ValuationExtrasSection.tsx:48-49 | Upside green/red, toFixed(3)%. |
| IND-DEEP-06 | metric | NCAV / share (+ upside %) | ValuationExtrasSection.tsx:50-51 | |
| IND-DEEP-07 | metric | Net-net / share (FMP) | ValuationExtrasSection.tsx:52 | |
| IND-DEEP-08 | metric (badge) | Passes net-net test → YES / no / n/a | ValuationExtrasSection.tsx:53-63 | |

## Earnings Power & Owner Value (ValueLenses: EPV, Tobin's Q, Owner Earnings; no anchor id; IndividualPage.tsx:384-390, condition any of epv/tobinsQ/ownerEarnings)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-LENS-01 | section | Earnings Power &amp; Owner Value | components/individual/ValueLensesSection.tsx:56-60 | |
| IND-LENS-02 | link (definition) | How earnings power value works | ValueLensesSection.tsx:62 | number 194. |
| IND-LENS-03 | link (definition) | How Tobin's Q works | ValueLensesSection.tsx:63 | number 195. |
| IND-LENS-04 | link (definition) | How owner earnings work | ValueLensesSection.tsx:64 | number 196. |
| IND-LENS-05 | section (card) | Earnings Power Value | ValueLensesSection.tsx:69-84 | Card title is MetricTerm; Gauge icon. Not applicable → `<NotApplicable reason>` (components/NotApplicable.tsx). |
| IND-LENS-06 | metric | EPV per share | ValueLensesSection.tsx:73 | Highlighted tile. All tile labels are MetricTerm (:40). |
| IND-LENS-07 | metric | Price / EPV | ValueLensesSection.tsx:74 | toFixed(3)x. |
| IND-LENS-08 | metric | DCF intrinsic | ValueLensesSection.tsx:75 | |
| IND-LENS-09 | metric | Growth premium /sh | ValueLensesSection.tsx:76 | |
| IND-LENS-10 | metric | Sustainable EBIT | ValueLensesSection.tsx:77 | compact currency. |
| IND-LENS-11 | metric | Capitalized at WACC | ValueLensesSection.tsx:78 | % toFixed(3). |
| IND-LENS-12 | section (card) | Tobin's Q | ValueLensesSection.tsx:86-123 | Factory icon; NotApplicable fallback. |
| IND-LENS-13 | metric | Q today | ValueLensesSection.tsx:91 | Highlighted. |
| IND-LENS-14 | metric | Reading → "above asset base" / "below asset base" | ValueLensesSection.tsx:92-95 | |
| IND-LENS-15 | chart (hand-built bars) | History | ValueLensesSection.tsx:97-117 | Only when trend length > 1. Last 10 years ascending; bar per year, height ∝ q / max(q,1); x labels: first and last year only. Native `title` tooltip `{year}: {q}x` (:104). |
| IND-LENS-16 | section (card) | Owner Earnings | ValueLensesSection.tsx:126-152 | HandCoins icon; NotApplicable fallback. |
| IND-LENS-17 | metric | Owner earnings | ValueLensesSection.tsx:134 | Highlighted. |
| IND-LENS-18 | metric | Per share | ValueLensesSection.tsx:135 | |
| IND-LENS-19 | metric | Free cash flow | ValueLensesSection.tsx:136 | |
| IND-LENS-20 | metric | Growth capex | ValueLensesSection.tsx:137 | |
| IND-LENS-21 | table (dl bridge) | Net income / + D&amp;A / − upkeep capex (est.) / ± working capital | ValueLensesSection.tsx:139-144 | Four rows, plain labels. "−" is U+2212. |
| IND-LENS-22 | metric (flag) | Look-through earnings flag | ValueLensesSection.tsx:145-147 | When `lookThroughFlag`. |

## Reinvestment and Value (no anchor id; IndividualPage.tsx:394-407, inside ErrorBoundary compact; condition capexSplit or rndAdjusted)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-REINV-01 | section | Reinvestment and Value | components/individual/ReinvestmentSection.tsx:116-118 | Null when neither capexSplit nor rnd. |
| IND-REINV-02 | link (definition) | How owner earnings work | ReinvestmentSection.tsx:120 | number 196. |
| IND-REINV-03 | link (definition) | How R&amp;D capitalization works | ReinvestmentSection.tsx:121 | number 76. |
| IND-REINV-04 | table | Capex split | ReinvestmentSection.tsx:126-148, rows :49-58, table :175-219 | Columns: "Line" (sticky first col) then `FY{year}` per `capexSplit.years` in delivered (ascending) order, then "5-year average". 8 rows, owner-worded labels (CAPEX_ROWS :49-58): Capital spending (MetricTerm "Capital Expenditure"); Equipment per $1 of sales (multi-year average of net PP&E ÷ revenue); Revenue change (excluding inflation and acquisitions); Growth spending (floored at zero when revenue falls); Upkeep spending (estimated); Depreciation (MetricTerm "Depreciation And Amortization"); Upkeep ÷ depreciation; Profit overstatement (upkeep − depreciation, in dollars). Non-USD prints ISO code for "$". minWidth 520, overflow-x-auto. NotApplicable when `!applicable`. |
| IND-REINV-05 | definition-set (notes) | Notes under capex table | ReinvestmentSection.tsx:142; lib/reinvestmentDeck.ts `capexSplitNotes` :89-105 | Copy from `REINVESTMENT_COPY` (lib/reinvestmentDeck.ts:42-75, 7 capex/R&D keys + 6 tax keys). Frozen. |
| IND-REINV-06 | table | R&amp;D capitalization | ReinvestmentSection.tsx:150-163, rows :61-73 | Only `rnd.applicable`. Columns: Line / As reported / R&D treated as an investment. 5 rows: Operating profit; After-tax operating profit; Capital invested (beginning of year, including last year's research asset); ROIC; ROIC − WACC (all MetricTerm). No period columns. |
| IND-REINV-07 | definition-set (notes) | Notes under R&D table | ReinvestmentSection.tsx:161; lib/reinvestmentDeck.ts `rndNotes` :108-122 | Frozen copy (REINVESTMENT_COPY). |
| IND-REINV-08 | deck | Reinvestment and Value (deck group title) | ReinvestmentSection.tsx:165-167 | QualitativeBlock section="individual" scopeKey=ticker storageSuffix="reinvestment" defaultOpen hideHeader. Data: lib/reinvestmentDeck.ts `REINVESTMENT_QUESTIONS` (7 items, ids `indiv.reinvest.*`), `REINVESTMENT_DECK_TITLE`, `buildReinvestmentDeck`. localStorage `ifed.qual.open.individual.reinvestment`. |

Not in this section: ForecastSection, NextTwoYearsSection and GrowthReconciliationSection are rendered from ValuationSection.tsx:155-163 (ForecastSection.tsx:515 renders NextTwoYears), not from Reinvestment or UsesOfCash. They belong to the Valuation section's inventory.

## Uses of Cash (no anchor id; IndividualPage.tsx:412-414, condition `analysis.usesOfCash`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-CASH-01 | section | Uses of Cash | components/individual/UsesOfCashSection.tsx:211-214 (applicable), :189-191 (not applicable) | Null if no `usesOfCash`. |
| IND-CASH-02 | section (intro) | What management actually did with each year's Operating Cash Flow. The chart is the record of the decision, not the narrative around it. | UsesOfCashSection.tsx:215-219 | "Operating Cash Flow" is MetricTerm. Applicable branch only. |
| IND-CASH-03 | link (definition) | How the uses-of-cash record works | UsesOfCashSection.tsx:192-194, 220-222 | number 800; both branches. |
| IND-CASH-04 | metric (empty state) | `data.reason` or "This company does not report the cash-flow lines needed to show how its operating cash flow was used." | UsesOfCashSection.tsx:196-198 | Not-applicable branch; deck still renders (:199). |
| IND-CASH-05 | chart | Share of Operating Cash Flow ("each use as a percent of operating cash flow") | UsesOfCashSection.tsx:228-248, chart :110-158 | Recharts stacked BarChart, stackId "uses", 6 series in order capex, rnd, acquisitions, buybacks, dividends, debtRepaid (USES :29-36, colors fixed hex); X = year (ascending as delivered), Y = percent `{n}%`, width 58. CartesianGrid dashed horizontal only. Legend shows short names (Capex, R&D, Acquisitions, Buybacks, Dividends, Debt repaid). `isAnimationActive={false}` (deliberate). Heading is MetricTerm. Null year when OCF not positive. |
| IND-CASH-06 | tooltip | Chart tooltip: year, then per-use swatch + short name + value | UsesOfCashSection.tsx:79-108, 127-130 | pct toFixed(3)% or usd ladder. |
| IND-CASH-07 | section (copy) | Read the drift across the years, not the level in any one of them. ... | UsesOfCashSection.tsx:235-239 | Component copy, keep verbatim. |
| IND-CASH-08 | metric (empty state) | Operating cash flow was never positive in the years on file, so no share can be computed. The dollar chart below still applies. | UsesOfCashSection.tsx:243-246 | When `!anyPositiveOcf`. |
| IND-CASH-09 | chart | Uses of cash in dollars ("reporting currency") | UsesOfCashSection.tsx:251-261 | Same stacked chart, Y = `usd()` compact ladder (T/B/M via `compactLadder`, :42-51; format.test.ts:110 asserts the file calls `compactLadder(`). |
| IND-CASH-10 | section (copy) | The same decisions in absolute terms. ... | UsesOfCashSection.tsx:256-259 | |
| IND-CASH-11 | metric (chip list) | 6 chips: swatch + MetricTerm label (Capital Expenditure, Research And Development Expenses, Acquisitions Net, Common Stock Repurchased, Dividends Paid, Debt Repayment) + total + (share %) | UsesOfCashSection.tsx:264-282 | Labels route to definitions 159, 085, 160, 167, 168, 165 (comment :26-28). Share shown only when `totalShareOfOcf`. |
| IND-CASH-12 | metric (note) | Cash that came in, not out. ... | UsesOfCashSection.tsx:288-302 | When any year has netDebtRaised/netDivestitures. |
| IND-CASH-13 | metric (note) | Not reported. ... | UsesOfCashSection.tsx:303-311 | When a use is unreported in any year. |
| IND-CASH-14 | metric (note) | No percentage shown. ... | UsesOfCashSection.tsx:312-325 | When a year has non-positive OCF. |
| IND-CASH-15 | deck | Capital Allocation | UsesOfCashSection.tsx:174-185, 330 | QualitativeBlock onlyTitles ["Capital Allocation"], storageSuffix="capalloc", hideHeader. Data: lib/questions.ts `QUALITATIVE_QUESTIONS.individual` group "Capital Allocation" (:779-827, 11 questions, ids `ind.capalloc_*`). Excluded from page-bottom bank (IndividualPage.tsx:505). localStorage `ifed.qual.open.individual.capalloc`. |

## Strategic Resources (no anchor id; IndividualPage.tsx:416-418, renders whenever analysis + ticker)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-STRAT-01 | section | Strategic Resources | components/individual/StrategicResourcesSection.tsx:35-37 | Always renders. |
| IND-STRAT-02 | link (definition) | How the strategic-resources lens works | StrategicResourcesSection.tsx:38 | number 560. |
| IND-STRAT-03 | metric (chip) | Research asset on file | StrategicResourcesSection.tsx:43-47 | MetricTerm; only when `rndAdjusted.applicable && researchAsset != null`. |
| IND-STRAT-04 | metric (chip) | R&amp;D / revenue {x}% | StrategicResourcesSection.tsx:48-52 | MetricTerm; toFixed(3). |
| IND-STRAT-05 | deck | Strategic Resources | StrategicResourcesSection.tsx:56-63 | onlyTitles ["Strategic Resources"], storageSuffix="strategic". Data: lib/questions.ts group "Strategic Resources" (:1121, 7 questions, ids `ind.sr.*`). localStorage `ifed.qual.open.individual.strategic`. |

## Normalized Earnings & Capital (no anchor id; IndividualPage.tsx:420-422, condition `normalizedEarnings`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-NORM-01 | section | Normalized Earnings &amp; Capital | components/individual/NormalizedEarningsSection.tsx:45-49 | |
| IND-NORM-02 | link (definition) | How earnings normalization works | NormalizedEarningsSection.tsx:50 | number 530. |
| IND-NORM-03 | section (card) | Operating Leases as Debt | NormalizedEarningsSection.tsx:96-135 | Card titles and all small labels are MetricTerm (Lbl :26-32, Bridge :83-94). NotApplicable fallback. |
| IND-NORM-04 | metric (bridge) | Operating income reported → adjusted | NormalizedEarningsSection.tsx:110 | |
| IND-NORM-05 | metric (bridge) | Debt (+ leases) reported → adjusted | NormalizedEarningsSection.tsx:111 | |
| IND-NORM-06 | metric | Debt value of leases | NormalizedEarningsSection.tsx:113-114 | |
| IND-NORM-07 | metric | Imputed interest | NormalizedEarningsSection.tsx:117-118 | |
| IND-NORM-08 | metric (badge) | 10-K footnote · in WACC / capital leases · context only | NormalizedEarningsSection.tsx:121-132 | By `leaseSource === "xbrl_footnote"`. |
| IND-NORM-09 | section (card) | Investment Income Removed | NormalizedEarningsSection.tsx:137-166 | NotApplicable fallback. |
| IND-NORM-10 | metric (bridge) | Net income reported → adjusted | NormalizedEarningsSection.tsx:150 | |
| IND-NORM-11 | metric | Investment income (after tax) | NormalizedEarningsSection.tsx:152-153 | |
| IND-NORM-12 | metric | Share of net income | NormalizedEarningsSection.tsx:156-157 | |
| IND-NORM-13 | metric | Securities held aside | NormalizedEarningsSection.tsx:160-161 | |
| IND-NORM-14 | section (card) | One-Time Item Normalization | NormalizedEarningsSection.tsx:168-216 | NotApplicable fallback. |
| IND-NORM-15 | metric (bridge) | Operating income reported → adjusted | NormalizedEarningsSection.tsx:185 | |
| IND-NORM-16 | metric | Margin (reported vs median) (+ pp deviation) | NormalizedEarningsSection.tsx:187-197 | Deviation shown if abs > 0.001. |
| IND-NORM-17 | metric (note) | Flagged years: {year} (+x.xxxpp), ... | NormalizedEarningsSection.tsx:200-207 | When `flaggedYears` non-empty; order as delivered. |
| IND-NORM-18 | metric (note) | Inferred goodwill impairment {year}: {money} ({pct} of assets) | NormalizedEarningsSection.tsx:208-213 | |
| IND-NORM-19 | section (card) | Goodwill &amp; Stock Comp | NormalizedEarningsSection.tsx:218-247 | Title string literally "Goodwill &amp; Stock Comp" passed as a JS string (:220), so it renders the entity text and MetricTerm resolves on it. Keep byte-identical. |
| IND-NORM-20 | metric | SBC (kept as expense) | NormalizedEarningsSection.tsx:223-224 | |
| IND-NORM-21 | metric | SBC / revenue | NormalizedEarningsSection.tsx:227-228 | |
| IND-NORM-22 | metric | SBC / operating cash flow | NormalizedEarningsSection.tsx:231-232 | |
| IND-NORM-23 | metric | Goodwill / assets | NormalizedEarningsSection.tsx:235-236 | |
| IND-NORM-24 | metric (note) | Inferred impairment {year}: {money} ({pct} of assets) | NormalizedEarningsSection.tsx:239-244 | |

## Earnings Bridge (no anchor id; IndividualPage.tsx:424-426, condition `earningsBridge` with steps)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-BRIDGE-01 | section | Earnings Bridge | components/individual/EarningsBridgeSection.tsx:37-39 | Null if no steps. |
| IND-BRIDGE-02 | metric | 10-K period ending {periodEnd} | EarningsBridgeSection.tsx:40-42 | |
| IND-BRIDGE-03 | link (definition) | How earnings normalization works | EarningsBridgeSection.tsx:43 | number 530. |
| IND-BRIDGE-04 | table (dl walk) | Income Statement Walk | EarningsBridgeSection.tsx:46-71 | One row per `steps[]` in delivered order: label (MetricTerm, "− " prefix when kind=subtract, indented unless total), value compact currency. Totals styled bolder. |
| IND-BRIDGE-05 | metric | Operating-lease liability: {money} | EarningsBridgeSection.tsx:72-79 | MetricTerm metric "Operating Leases as Debt", child text "Operating-lease liability". When `operatingLeasePV != null`. |
| IND-BRIDGE-06 | deck | Earnings Quality | EarningsBridgeSection.tsx:82-89 | onlyTitles ["Earnings Quality"], storageSuffix="earnings". lib/questions.ts has TWO groups titled "Earnings Quality" (:852, 2 questions `ind.earning_power`, `ind.earnings_source`; :1182, 7 questions `ind.eq.*`); onlyTitles matches both, so both render here (9 questions). localStorage `ifed.qual.open.individual.earnings`. |

## ESG Analysis (no anchor id; IndividualPage.tsx:428-436, condition `analysis.esg`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| IND-ESG-01 | section | ESG Analysis | components/individual/EsgSection.tsx:39-41 | Null if no esg block. |
| IND-ESG-02 | link (definition) | How ESG analysis works | EsgSection.tsx:42 | number 578. |
| IND-ESG-03 | deck | ESG Analysis | EsgSection.tsx:45-52 | onlyTitles ["ESG Analysis"], storageSuffix="esg". lib/questions.ts group "ESG Analysis" (:1146, 7 questions, ids `ind.esg.*`). localStorage `ifed.qual.open.individual.esg`. |
| IND-ESG-04 | link (external) | See this company's rating at MSCI | EsgSection.tsx:54-66; lib/esgRatingDeck.ts `ESG_RATING_LINKS` :72-75 | target _blank rel noopener noreferrer; ExternalLink icon. |
| IND-ESG-05 | link (external) | See this company's rating at Sustainalytics | same | 2 links total. esgRatingDeck.test.ts:67 asserts https-only. |
| IND-ESG-06 | deck | What Drives {company}'s ESG Risk | EsgSection.tsx:31-34, 68-74 | Runtime deck, storageSuffix="esg-rating", hideHeader. Data: lib/esgRatingDeck.ts `ESG_RATING_DECK_TITLE`, `ESG_RATING_QUESTIONS` (9 items, ids `ind.esgrating.*`), hidden `ESG_RATING_GUIDANCE` (1 string, never rendered), `buildEsgRatingDeck`. Question 8 refers to "the links above": links must stay above this deck. localStorage `ifed.qual.open.individual.esg-rating`. |

### Owner-copy files frozen by part C

| File | Export | Items |
|---|---|---|
| lib/reinvestmentDeck.ts | REINVESTMENT_DECK_TITLE, REINVESTMENT_QUESTIONS, REINVESTMENT_COPY | 1 title, 7 questions, 7 note keys + 6 tax keys |
| lib/esgRatingDeck.ts | ESG_RATING_DECK_TITLE, ESG_RATING_QUESTIONS, ESG_RATING_GUIDANCE, ESG_RATING_LINKS | 1, 9, 1, 2 |
| lib/questions.ts | QUALITATIVE_QUESTIONS.individual groups "Capital Allocation" (:779), "Strategic Resources" (:1121), "ESG Analysis" (:1146), "Earnings Quality" (:852 and :1182) | 11, 7, 7, 2 + 7 |
| components/individual/ReinvestmentSection.tsx | CAPEX_ROWS, RND_ROWS (row labels, owner's words per comment :48) | 8, 5 |


<!-- Part D: ManagementComp through the DefinitionPanel sidebar. Paths relative to C:\Users\Zaki_Mir\Downloads\files\frontend\src. -->

Shared conventions used by every deck row below (so they are not repeated):
- A deck = `QualitativeBlock` (components/QualitativeBlock.tsx). With `hideHeader` it shows only the "Expand all" / "Collapse all" pair (QualitativeBlock.tsx:130-147, wrapper carries `data-tour="ai-explain"`). Each group renders a toggle button (group title, `{answered}/{total}` counter, chevron; :172-193), body `id="qual-{section}-{slug(title)}"` (:168, :195), one `QuestionField` per question (:200-224). Open state persists in localStorage `ifed.qual.open.{section}[.{storageSuffix}]` (:68). Answers save to Convex `qualitative.saveAnswer` under (section, scopeKey=route ticker, questionId).
- `DefinitionLink prominent` = large gold "learn this" button that opens the sidebar at a definition number (components/individual/DefinitionsBlock.tsx:50-64). `MetricTerm` = dotted-underline clickable label with `title="What is {metric}? Click to open the definition"` tooltip (DefinitionsBlock.tsx:110-157); the `metric` string is load-bearing (resolved by `resolveDefNumber`, asserted in lib/moatDirectionDeck.test.ts:18-27 and lib/positionDeck.test.ts:22-26).

## D1. Executive Compensation (+ Board & Governance) · section key `analysis.managementComp` · no anchor id
Renders when `data.analysis.managementComp && ticker` (pages/IndividualPage.tsx:438-440). Component returns null when `data` is null (ManagementCompSection.tsx:25).

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-COMP-01 | section | Executive Compensation | components/individual/ManagementCompSection.tsx:38-40 | `<section className="animate-fade-up">`, h2 |
| IND-COMP-02 | link | What analyzing executive compensation means | ManagementCompSection.tsx:41 | DefinitionLink #583 prominent |
| IND-COMP-03 | section (panel) | Pay Proxy & Filing | ManagementCompSection.tsx:44-47 | `panel-soft`, eyebrow with Users icon |
| IND-COMP-04 | metric | SBC | ManagementCompSection.tsx:49-52 | MetricTerm "SBC"; value compact currency or "n/a" |
| IND-COMP-05 | metric | SBC / revenue | ManagementCompSection.tsx:53-56 | MetricTerm; pct to 3 dp or "n/a" |
| IND-COMP-06 | metric | SBC / net income | ManagementCompSection.tsx:57-60 | MetricTerm; pct to 3 dp |
| IND-COMP-07 | link | Latest DEF 14A proxy (filed {date}) | ManagementCompSection.tsx:62-71 | external, target _blank; only when `proxy.url`; "(filed …)" only when filedDate |
| IND-COMP-08 | metric (empty state) | No DEF 14A proxy located (foreign filer or unavailable). | ManagementCompSection.tsx:72-74 | when no proxy url |
| IND-COMP-09 | section (heading) | Compensation | ManagementCompSection.tsx:77 | h2 |
| IND-COMP-10 | deck | (group) Executive Compensation | ManagementCompSection.tsx:78-85 | onlyTitles ["Executive Compensation"], storageSuffix `comp` → localStorage `ifed.qual.open.individual.comp`; dataContext = SBC + proxy JSON |
| IND-COMP-11 | section (heading) | Board & Governance | ManagementCompSection.tsx:87-88 | h2 inside `mt-8` div |
| IND-COMP-12 | link | How board and governance analysis works | ManagementCompSection.tsx:89 | DefinitionLink #584 prominent |
| IND-COMP-13 | deck | (group) Board & Governance | ManagementCompSection.tsx:90-97 | onlyTitles ["Board & Governance"], storageSuffix `governance` |
| IND-COMP-14 | question-set | Executive Compensation; Board & Governance | lib/questions.ts:1158, :1170 | `QUALITATIVE_QUESTIONS.individual` groups; frozen owner copy |

## D2. Latest Filings (+ Past reports, Filing reader) · section key `analysis.events` · no anchor id
Renders when `data.analysis.events && ticker` (IndividualPage.tsx:442-444); null when events empty (EventsSection.tsx:150).

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-EVT-01 | section | Latest Filings | components/individual/EventsSection.tsx:182-184 | h2 |
| IND-EVT-02 | link | What a 10-K and 10-Q are | EventsSection.tsx:185 | DefinitionLink #596 prominent |
| IND-EVT-03 | table (list) | rows: form badge · filing date · form label | EventsSection.tsx:190-200 | `<ul>`, one `<li>` per event in backend order (newest first). Form label map `FORM_LABELS` (8 forms, :125-134) e.g. "Annual report (10-K)" |
| IND-EVT-04 | button | Read | EventsSection.tsx:202-209 | only when `ev.url`; opens FilingReader |
| IND-EVT-05 | link | filing | EventsSection.tsx:210-219 | external SEC link, only when `ev.url` |
| IND-EVT-06 | button | Explain / Redo | EventsSection.tsx:220-236 | AI summary via `askQuestion` (click only); disabled while any summary loads; spinner on the loading row; label flips to "Redo" once a summary exists |
| IND-EVT-07 | metric (AI output) | (markdown summary) | EventsSection.tsx:239-243 | rendered under the row via `Markdown`; not saved |
| IND-EVT-08 | metric (error) | {error} / "AI filing summary failed." | EventsSection.tsx:175, :189 | |
| IND-EVT-09 | toggle | Past reports | EventsSection.tsx:51-58 | `aria-expanded`; first open fetches `/api/filing-history/{ticker}` |
| IND-EVT-10 | toggle (segmented) | Quarterly / Annual / All | EventsSection.tsx:12-16, :68-82 | `role="group" aria-label="Report type"`, `aria-pressed`; default "quarterly" |
| IND-EVT-11 | table (list) | form badge · Period ended {reportDate} · filed {filingDate} | EventsSection.tsx:86-109 | newest first, scroll `max-h-96`; filtered by IND-EVT-10 |
| IND-EVT-12 | button | Read | EventsSection.tsx:101-106 | per past report, opens FilingReader |
| IND-EVT-13 | metric (empty/err) | No past reports on SEC EDGAR for this company. / No reports of this type. / Past reports failed ({status}). | EventsSection.tsx:36, :61-65, :83-84 | spinner while loading |
| IND-EVT-14 | section (modal) | {company} · {form label} · filed {date} | EventsSection.tsx:249-257; components/individual/FilingReader.tsx:66-68 | full-screen `role="dialog"` `aria-label={title}`, z-50; Escape closes (FilingReader.tsx:57-61) |
| IND-EVT-15 | toggle (segmented) | White / Sepia / Deep sepia | FilingReader.tsx:12-16, :70-84 | `role="group" aria-label="Page color"`; persists localStorage `ifed.reader.paper` (:19-29, :49-55) |
| IND-EVT-16 | toggle | Notes | FilingReader.tsx:85-91 | `aria-pressed`, shows/hides notes aside |
| IND-EVT-17 | link | SEC | FilingReader.tsx:92-99 | external original filing |
| IND-EVT-18 | button | (X icon) aria-label "Close reader" | FilingReader.tsx:100-102 | |
| IND-EVT-19 | section (iframe) | title = reader title | FilingReader.tsx:107-113 | `src=/api/filing-document?url=…`, `sandbox=""`, CSS filter from paper tone |
| IND-EVT-20 | input (notes) | Sign in to take notes on this report. / Your notes on this report save to the Notebook as "{ticker form date}". | FilingReader.tsx:133-135, :150-152 | Convex `notes.listNotes` / `createNote`; existing note renders `NoteEditor` (components/notebook/NoteEditor) |
| IND-EVT-21 | button | Start notes | FilingReader.tsx:153-159 | creates note titled `{ticker} {form} {filingDate}` |

## D3. The 7 Powers · section key always (`data.analysis && ticker`) · no anchor id
IndividualPage.tsx:446-448.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-PWR-01 | section | The 7 Powers | components/individual/PowersSection.tsx:41-43 | h2 |
| IND-PWR-02 | link | How the 7 Powers work | PowersSection.tsx:44 | DefinitionLink #567 prominent |
| IND-PWR-03 | definition-set | 7 chips: Scale Economies, Network Economies, Counter-Positioning, Switching Costs, Branding, Cornered Resource, Process Power | PowersSection.tsx:11-19, :47-56 | each chip is a MetricTerm (opens its definition when it resolves) |
| IND-PWR-04 | deck | (group) The 7 Powers | PowersSection.tsx:58-65; lib/questions.ts:1133 | storageSuffix `powers`; answers are also READ by Moat Direction (D4) via questionId |

## D4. Moat Direction · section key `analysis.moatDirection` · no anchor id
IndividualPage.tsx:450-457.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-MOAT-01 | section | Moat Direction | components/individual/MoatDirectionSection.tsx:68-70 | h2 + intro sentence naming {companyName} (:71-74) |
| IND-MOAT-02 | link | How the spread works | MoatDirectionSection.tsx:75-77 | DefinitionLink #44 (`SPREAD_DEF_NUMBER`) |
| IND-MOAT-03 | section (card) | Return spread · FY{yearThen}–FY{year} | MoatDirectionSection.tsx:81-82 | only when `d.spread`; label basis switches: "ROE − cost of equity" (basis equity) else "ROIC − WACC" (:60-63) |
| IND-MOAT-04 | metric | {spreadLabel} today | MoatDirectionSection.tsx:83 | MetricTerm "Excess Return" or "ROIC − WACC Spread"; signed %, red when <0, gold accent |
| IND-MOAT-05 | metric | {spreadLabel} five years ago | MoatDirectionSection.tsx:84 | |
| IND-MOAT-06 | metric | Average change per year ({n} years) | MoatDirectionSection.tsx:85-90 | "{signed} a year" |
| IND-MOAT-07 | metric | Change in ROE / Change in ROIC | MoatDirectionSection.tsx:92-97 | MetricTerm "Return On Equity" / "ROIC" |
| IND-MOAT-08 | metric | Change in cost of equity / Change in WACC | MoatDirectionSection.tsx:98-102 | MetricTerm "Cost Of Equity" / "WACC" |
| IND-MOAT-09 | metric | Change in the spread | MoatDirectionSection.tsx:103 | |
| IND-MOAT-10 | metric | At this pace the spread reaches zero in about {n} years. | MoatDirectionSection.tsx:105-109 | only when `yearsToZeroAtThisPace` |
| IND-MOAT-11 | metric | ROIC − WACC today, research treated as an investment | MoatDirectionSection.tsx:110-112 | only when `rndAdjusted.applicable` and value present |
| IND-MOAT-12 | metric | Return on capital added, FY{from}–FY{to} | MoatDirectionSection.tsx:113-119 | MetricTerm "Marginal ROIC" |
| IND-MOAT-13 | tooltip/note | (source line, equity vs ROIC variant) | MoatDirectionSection.tsx:120-124 | two fixed sentences |
| IND-MOAT-14 | table | Share and margins · FY{yearThen} against FY{year} | MoatDirectionSection.tsx:128-143 | columns: (row label) · Five years ago · Now (old → new, left to right). Rows: Share of industry revenue (MetricTerm "Market Share"), Gross margin (hidden for equity basis), Operating margin |
| IND-MOAT-15 | tooltip/note | Share: FY{a} against FY{b}, the industry peer set on the Industry page. / Share needs the company in the industry peer set in both years, which it is not. | MoatDirectionSection.tsx:144-148 | |
| IND-MOAT-16 | table | Sustainable growth · net margin × asset turnover × assets over equity × share of profit retained | MoatDirectionSection.tsx:153-186 | only when `sg.rows.length`; columns: Year · Net margin · Asset turnover · Assets / equity · Share retained · Sustainable growth (each header a MetricTerm: Net Margin, Asset Turnover, Equity Multiplier, Augmented Payout Ratio, Fundamental Growth). Rows in backend order (`sg.rows`, FY ascending). Negative cells red, last column gold. `minWidth: 560`, horizontal scroll |
| IND-MOAT-17 | metric | Revenue growth, FY{from}–FY{to} | MoatDirectionSection.tsx:188-193 | MetricTerm "Revenue Growth", "{pct} a year" |
| IND-MOAT-18 | metric | Average sustainable growth ({n} years) | MoatDirectionSection.tsx:194-200 | MetricTerm "Fundamental Growth" |
| IND-MOAT-19 | tooltip/note | (buybacks included / dividends only note) | MoatDirectionSection.tsx:202-206 | |
| IND-MOAT-20 | toggle (details) | Your 7 Powers answers ({n}) | MoatDirectionSection.tsx:210-226 | `<details>`; lists the reader's saved 7 Powers answers (question + answer) from Convex `getAnswersForScope`; empty text "Not answered yet. The 7 Powers questions are in the section above." |
| IND-MOAT-20b | deck | (group) Moat Direction | MoatDirectionSection.tsx:228-230 | runtime deck, storageSuffix `moat-direction`, `defaultOpen` |
| IND-MOAT-21 | question-set | Moat Direction deck | lib/moatDirectionDeck.ts `MOAT_DIRECTION_QUESTIONS` (5 items), `MOAT_DIRECTION_DECK_TITLE`, `buildMoatDirectionDeck` | frozen; ids `indiv.moat_dir.*`; `{company}` filled; tested lib/moatDirectionDeck.test.ts |

## D5. Rivals' Next Moves · section key `result.status === "ok"` · no anchor id
IndividualPage.tsx:461-465 (inside ErrorBoundary compact).

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-RIV-01 | section | Rivals' Next Moves | components/individual/RivalMovesSection.tsx:58-60 | h2 + intro naming {companyName} (:61-64). No DefinitionLink in this section |
| IND-RIV-02 | table | Rivals in {company}'s strategic group · {groupLabel} | RivalMovesSection.tsx:67-89 | columns: Company · Share of industry revenue. Rows: first 8 of `groupRivals` in backend order (largest revenue first). Company cell "{name} ({ticker})" |
| IND-RIV-03 | metric (empty) | No strategic group on file for {company}. Name the rivals you know from the Peer Ranking table above. | RivalMovesSection.tsx:90-94 | |
| IND-RIV-04 | tooltip/note | Listed companies in the same strategic group, largest revenue first. Rivals from other industries are not listed; add them in your answers. | RivalMovesSection.tsx:95-98 | |
| IND-RIV-05 | deck | (group) Rivals' Next Moves | RivalMovesSection.tsx:101-103 | storageSuffix `rival-moves`, defaultOpen. Data via `useResource(rivalsCacheKey(ticker))` → `/api/individual/{ticker}/rivals` (shared cache key with Peer Ranking) |
| IND-RIV-06 | question-set | Rivals' Next Moves deck | lib/rivalMovesDeck.ts `RIVAL_MOVES_QUESTIONS` (6 items), `RIVAL_MOVES_DECK_TITLE`, `buildRivalMovesDeck` | frozen; held by lib/porterGaps.conformance.test.ts |

## D6. Choose and Defend the Position · section key `data.analysis && ticker && analysis.industry` · no anchor id
IndividualPage.tsx:467-476 (ErrorBoundary compact).

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-POS-01 | section | Choose and Defend the Position | components/individual/PositionSection.tsx:68-70 | h2 + intro (:71-74) |
| IND-POS-02 | link | How gross margin works | PositionSection.tsx:75-77 | DefinitionLink #6 |
| IND-POS-03 | section (card) | Cost and margin in the industry · FY{fiscalYear} | PositionSection.tsx:81 | not-available text = `gs.reason` or "{company} is not in its industry's peer set, so no industry ranks are on file." (:82-85) |
| IND-POS-04 | metric | (financials) not-applicable reasons list | PositionSection.tsx:88-93 | when `gs.isFinancial` replaces the 4 cost/margin rows |
| IND-POS-05 | metric | Cost of goods plus SG&A as a share of revenue | PositionSection.tsx:96 | value + "rank N of M"; hidden when null |
| IND-POS-06 | metric | Gross margin | PositionSection.tsx:97-103 | MetricTerm `POSITION_METRICS.grossMargin` |
| IND-POS-07 | metric | Industry median gross margin | PositionSection.tsx:104-106 | |
| IND-POS-08 | metric | Gross margin less the industry median | PositionSection.tsx:107-109 | signed with U+2212 |
| IND-POS-09 | metric | R&D as a share of revenue | PositionSection.tsx:114 | missingText "Not reported" |
| IND-POS-10 | metric | SG&A as a share of revenue | PositionSection.tsx:115 | missingText "Not reported" |
| IND-POS-11 | metric | Share of industry revenue | PositionSection.tsx:116 | |
| IND-POS-12 | tooltip/note | Rank 1 is the highest value among the {n} companies … | PositionSection.tsx:117-119 | |
| IND-POS-13 | section (card) | Your five force ratings | PositionSection.tsx:124-144 | reads Industry page answers (`section:"industry"`, scopeKey = industry, ids `ind.forces.{entry,rivalry,substitutes,buyers,suppliers}.rating`, decoded by `decodeReasonedRating`); row = force title (`FORCE_TITLES`, lib/industryForcesCopy.ts) + "{n} of 5" / "not rated" + reason (line-clamp 3). Empty: "No force ratings saved yet. They come from the Five Forces cards on the Industry page for {industry}." |
| IND-POS-14 | deck | (group) Choose and Defend the Position | PositionSection.tsx:147-149 | storageSuffix `position`, defaultOpen |
| IND-POS-15 | question-set | Position deck | lib/positionDeck.ts `POSITION_QUESTIONS` (3 items), `POSITION_DECK_TITLE`, `POSITION_METRICS` (3 labels), `buildPositionDeck` | frozen; tested lib/positionDeck.test.ts + porterGaps.conformance.test.ts |

## D7. Financial Shenanigans · section key `analysis.shenanigans` (and `.applicable`) · no anchor id
IndividualPage.tsx:478-480; null unless applicable (ShenanigansSection.tsx:36).

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-SHN-01 | section | Financial Shenanigans | components/individual/ShenanigansSection.tsx:52-54 | h2 |
| IND-SHN-02 | link | How the financial shenanigans framework works | ShenanigansSection.tsx:55 | DefinitionLink #77 |
| IND-SHN-03 | metric (banner) | {summary} / "{h} high · {m} medium · {ok} clear · {na} n/a" | ShenanigansSection.tsx:58-69 | colour: red if high≥2, gold if high=1 or medium≥2, else green; ShieldCheck vs ShieldAlert icon |
| IND-SHN-04 | section | Composite scores | ShenanigansSection.tsx:72-81 | only when `scores.length`; one ScoreCard per score (Altman Z-Score, Beneish M-Score) |
| IND-SHN-05 | metric | {score.label} (MetricTerm, scope shenanigans) + value to 3 dp or "n/a" | ShenanigansSection.tsx:152-163 | |
| IND-SHN-06 | metric (pill) | {score.headline} | ShenanigansSection.tsx:164-171 | strips "n/a" prefix |
| IND-SHN-07 | metric | interpretation / reason; threshold_note; low-confidence note | ShenanigansSection.tsx:174-187 | conditional |
| IND-SHN-08 | toggle | Show / Hide the {n} inputs | ShenanigansSection.tsx:190-198 | per score card |
| IND-SHN-09 | chart (bars) | component rows: label (+ " (imputed)") · value · contribution | ShenanigansSection.tsx:199-223 | horizontal bar per input, width = |contribution| / max; optional note |
| IND-SHN-10 | metric (cards) | concerning flags: {flag.label} · High/Medium · detail · category | ShenanigansSection.tsx:84-88, :230-243 | sorted high, medium, na, ok; MetricTerm scope shenanigans |
| IND-SHN-11 | toggle | Show / Hide {n} checks that passed | ShenanigansSection.tsx:91-105 | collapsed by default; reveals ok + n/a FlagCards (labels "OK", "n/a") |
| IND-SHN-12 | question-set (read-only) | Qualitative checklist, questions to work through | ShenanigansSection.tsx:108-129 | backend `shenanigans.questions[]` (category + items), rendered as "?" bullet lists, NOT answerable |

## D8. Catalyst or Value Trap · section key `data.analysis && ticker` · no anchor id
IndividualPage.tsx:482-484.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-CAT-01 | section | Catalyst or Value Trap | components/individual/CatalystTrapSection.tsx:36-38 | h2 |
| IND-CAT-02 | link | How to tell a catalyst from a value trap | CatalystTrapSection.tsx:39 | DefinitionLink #591 |
| IND-CAT-03 | deck | (group) Catalyst & Value Trap | CatalystTrapSection.tsx:42-49; lib/questions.ts:1194 | storageSuffix `catalyst`; dataContext built from forecast, EPV, verdict, shenanigans, credit, anchors |

## D9. Frameworks & Open Questions (page-bottom bank) · always rendered · no anchor id
IndividualPage.tsx:486-514. `QualitativeBlock section="individual"` with header shown and NO storageSuffix → localStorage `ifed.qual.open.individual`.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-BANK-01 | section | Qualitative (eyebrow) / Frameworks & Open Questions (h2) | components/QualitativeBlock.tsx:153-160 | |
| IND-BANK-02 | button | Expand all | QualitativeBlock.tsx:132-138 | inside `data-tour="ai-explain"` |
| IND-BANK-03 | button | Collapse all | QualitativeBlock.tsx:139-145 | |
| IND-BANK-04 | deck | 27 groups (each a toggle + `{answered}/{total}` + QuestionFields) | QualitativeBlock.tsx:163-229 | all `QUALITATIVE_QUESTIONS.individual` groups MINUS excludeTitles |
| IND-BANK-05 | question-set | source deck | lib/questions.ts:697-1371 `QUALITATIVE_QUESTIONS.individual` | 41 groups, 241 question ids (incl. STORY_DECK_TITLE "Your Story" at :948 and PRICE_DECK_TITLE "What the Price Implies" at :1075). Title "Earnings Quality" appears twice (:852, :1182) |
| IND-BANK-06 | (contract) | excludeTitles | pages/IndividualPage.tsx:490-511 | 14 entries: What This Company Does, SWOT, Strategic Resources, The 7 Powers, ESG Analysis, Executive Compensation, Board & Governance, Earnings Quality (drops both groups of that title), Catalyst & Value Trap, ROE Sustainability & Leverage, Capital Allocation, CONNECT_DECK_TITLE.company, STORY_DECK_TITLE, PRICE_DECK_TITLE. Per CLAUDE.md every new individual group must be added here or it renders twice |
| IND-BANK-07 | (list) | groups rendered here, in order | lib/questions.ts | Hypothetical Competition Test; Product / Service Quality; Customer Orientation; Structural Disadvantages to Avoid; Competitive Advantage Durability; Cash Flow Drivers; Management Quality; CEO Evaluation; Bad Manager Red Flags; Workforce Quality; Risk / Reward; Earnings Quality & Forensics; Intangibles & Hidden Value; Concentration, Capital Intensity & Solvency; Process / Edge / Behavioral; Recent Price Moves; Valuation and Narrative; Earnings and Growth Quality; Capital Structure and Dilution; Debt Capacity and Liquidity; Hidden Obligations; Financing Stage; Macro Exposure; Pre-Revenue Credibility Test; Story Against Statements: The Judgment; Well-calibrated confidence…; Correctly-anticipated regret… (27). Verify by count if the bank changes |

## D10. Company Checklist · always rendered · tour anchor `data-tour="individual-checklist"`
Wrapper `div.pt-2[data-tour="individual-checklist"]` at IndividualPage.tsx:516-518.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-CHK-01 | section | Company Checklist (eyebrow) / Own the Best, Leave the Rest (h2) | components/individual/ChecklistBlock.tsx:48-55 | |
| IND-CHK-02 | metric | {done} / {total} done | ChecklistBlock.tsx:56-58 | `hidden md:block`; NOTE CLAUDE.md lists a removed "N / M answered" counter, this one is a different, still-live counter |
| IND-CHK-03 | (heading per category) | 6 category titles | ChecklistBlock.tsx:61-66 | gold h3 |
| IND-CHK-04 | toggle (checkbox x13) | item text | ChecklistBlock.tsx:68-94 | `<button role="checkbox" aria-checked>`; saves Convex answer "done" / "" under questionId = item id (`chk.*`), optimistic with rollback |
| IND-CHK-05 | question-set | checklist data | lib/checklist.ts `COMPANY_CHECKLIST` (6 categories, 13 items), `CHECKLIST_ITEM_COUNT`, `CHECKLIST_USAGE_NOTES` (2) | frozen. NOTE: category `note` fields (2) and `CHECKLIST_USAGE_NOTES` are NOT rendered by ChecklistBlock today (comment at :17 says they are); restyle must not "restore" or drop anything, flag to owner |

## D11. Next stage panel · always rendered · no anchor id
IndividualPage.tsx:520 `<NextStagePanel page="company" ticker={ticker} />`.

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-NEXT-01 | section | Connections (eyebrow) / Next: the Final Review (h3) | components/connections/NextStagePanel.tsx:204-210 | copy from lib/connectionsCopy.ts `PANEL.eyebrow` (:24), `NEXT_STAGE.company` (:55) |
| IND-NEXT-02 | link | Go to the Final Review | NextStagePanel.tsx:179-192 | `/app/report?ticker={ticker}`; copy `NEXT_STAGE_LINK.finalReview` (connectionsCopy.ts:71) |

## D12. Definition sidebar (DefinitionPanel) · always mounted as the right column · `aside[aria-label="Metric definition"]`
IndividualPage.tsx:523-527 passes `seriesIndex`, `benchmarks` (live data only), `formulaIndex`. `metricBlocks` is not passed on this route, so the MetricBlock / MetricTrendQuestion branch (DefinitionPanel.tsx:272-281) does not render here. Open state is a module store (lib/definitionPanelStore.ts `openDefinition` / `closeDefinition`), driven by every DefinitionLink, MetricTerm, FormulaTree name and the tour's `demoDef(2)` (lib/tours/pageTours.ts:21-24, step "define").

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-DEF-01 | button (backdrop) | aria-label "Close definition" | components/individual/DefinitionPanel.tsx:206-212 | mobile only (`lg:hidden`) |
| IND-DEF-02 | section | aside "Metric definition" | DefinitionPanel.tsx:213-231 | `aria-hidden={!open}`; desktop sticky `lg:top-20`, width 0 → 440 (720 expanded); mobile fixed overlay 440/640. Width/stickiness are behaviour, not just style |
| IND-DEF-03 | metric | {def number, 3 digits} + title (default "Definition") | DefinitionPanel.tsx:240-249 | |
| IND-DEF-04 | tooltip | HelpBadge "Help: The Definitions panel" + popover with "Learn more" link | DefinitionPanel.tsx:250; components/onboarding/HelpBadge.tsx:100-156 | topic `definitions` (lib/helpTopics.ts:34), link `/app/guide#tool-definitions`; popover id `help-popover-definitions` |
| IND-DEF-05 | toggle | Expand panel / Collapse panel (aria-label); title "Widen the panel for long definitions" / "Narrow the panel" | DefinitionPanel.tsx:251-260 | hidden below sm |
| IND-DEF-06 | button | aria-label "Close" | DefinitionPanel.tsx:261-268 | Escape also closes (:166-173) |
| IND-DEF-07 | chart | History (title only when percentOfBase) | DefinitionPanel.tsx:282-287; components/individual/DefinitionChart.tsx:47-162 | Recharts BarChart, h-44; X axis = fiscal year (first 4 chars of period, ascending as series is ordered); Y axis = series.format; series = one "value" bar series (gold) or YoY % (green/red cells). Header: latest value + "{±n}% over {n} yrs". Wrapper `data-definition-chart` |
| IND-DEF-08 | toggle (segmented) | Value / YoY % | DefinitionChart.tsx:90-120 | `role="group" aria-label="Chart units"`, `aria-pressed`; YoY button title "Percent change from a year ago"; hidden when `isRateOfChange` |
| IND-DEF-09 | tooltip (chart) | {formatted value}, name = series label or "YoY change" | DefinitionChart.tsx:142-152 | |
| IND-DEF-10 | chart | % of {baseLabel} | DefinitionPanel.tsx:288-298 | second DefinitionChart, only for common-size series (`percentOfBase`), no YoY toggle |
| IND-DEF-11 | chart (bars) | Against its industry and sector | DefinitionPanel.tsx:301-330 | rows: This company (gold) · {industryName or "Industry"} · {sectorName or "Sector"}; note "Group values are market-cap-weighted averages …". Only with live (`status==="ok"`) data |
| IND-DEF-12 | section | How {name} is calculated (or opener heading) | DefinitionPanel.tsx:331-353 | FormulaTree when a tree exists, else label/value `<dl>` rows + gold result row; optional note |
| IND-DEF-13 | toggle | (chevron) aria-label "Show/Hide how {name} is calculated" | components/individual/FormulaTree.tsx:44-53 | expands a variable's sub-formula in place |
| IND-DEF-14 | link | {variable name} (title "Open the definition of {name}") | FormulaTree.tsx:57-65 | opens that variable's definition; hover `title` carries source + "Rule: …" (:14-17). Font: Times New Roman bold is an owner choice (FormulaTree.tsx:94-95), keep |
| IND-DEF-15 | definition-set | markdown body | DefinitionPanel.tsx:355-383 | loads `def.load()`; states "loading definition…", "Could not load this definition. Check your connection and reopen to retry." |
| IND-DEF-16 | question-set | Precise Qualitative Questions · {n}/{m} answered | components/DefinitionQuestions.tsx:37-67 | Part 9 questions split from the markdown (`splitSurfaceDefinition`, lib/definitionQuestions.ts) when a scope exists (`derivePanelScope`); ids `q1..qN`, keyed by scope |
| IND-DEF-17 | definition-set | individual definitions | src/content/individual/*.md (263 definition files + 000-INDEX.md = 264; plus receipts/receipts.jsonl, review-receipts/receipts.jsonl) | frozen owner copy. Registry lib/individualDefinitions.ts: `SECTION_RANGES` (33 bands, :79-133), `TITLE_OVERRIDES`, `LABEL_ALIASES` (~79 entries, :231), `INDIVIDUAL_METRIC_DEFS`, `defsForSection`, `defByNumber`, `resolveDefNumber`; global lookup lib/allDefinitions.ts `anyDefByNumber` |

## D13. Shared launchers used across the page (DefinitionsBlock.tsx)

| ID | Type | Visible label (verbatim) | Source | Notes |
|---|---|---|---|---|
| IND-DLINK-01 | link | {children} default "Definition" | components/individual/DefinitionsBlock.tsx:38-80 | prominent (large rounded gold button) vs inline (small dotted-underline); both `openDefinition(number)` |
| IND-DLINK-02 | link/tooltip | {metric} with title "What is {metric}? Click to open the definition" | DefinitionsBlock.tsx:110-157 | `asSpan` variant is `span role="button" tabIndex=0` with Enter/Space and stopPropagation (needed inside other buttons). Unresolved label renders plain span |
| IND-DLINK-03 | (inert) | DefinitionsBlock renders null | DefinitionsBlock.tsx:23-31 | kept only for imports |


# Shared building blocks (rendered across the page)

## SH-QB. Shared: QualitativeBlock (components/QualitativeBlock.tsx)
Used on this page by: connect deck, Business Overview, Growth deck, LeverageRoe, UsesOfCash, StrategicResources, Powers, Esg, MgmtComp, CatalystTrap, Valuation tabs, bottom bank, etc.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SH-QB-01 | section | eyebrow "Qualitative", h2 "Frameworks & Open Questions" | QualitativeBlock.tsx:155-163 | Only when `hideHeader` false (on this page: the page-bottom bank). |
| SH-QB-02 | toggle | "Expand all" | QualitativeBlock.tsx:132-138 | wrapper `data-tour="ai-explain"` (tour target on other pages; present here too). |
| SH-QB-03 | toggle | "Collapse all" | QualitativeBlock.tsx:139-145 | |
| SH-QB-04 | toggle | group header button: chevron, h3 `{group.title}`, counter "{answered}/{total}" | QualitativeBlock.tsx:174-198 | `aria-expanded`, `aria-controls="qual-{section}-{slug(title)}"`; counter green when complete. Body id `qual-{section}-{slug}`. |
| SH-QB-05 | question-set | QuestionField per question | QualitativeBlock.tsx:201-228 | Keyed `{scopeKey}:{q.id}`. Convex `api.qualitative.saveAnswer` {section, scopeKey, questionId, answer}. |
| SH-QB-06 | button | "Check my reasons" / "Checking..." + reply panel "Ask AI on your reasons (your answer is unchanged)" | QualitativeBlock.tsx:229-237, 250-303 | Only when `reasonsCheck` prop given (not passed anywhere in part A scope). Disabled title "Write an answer first." |
| SH-QB-07 | toggle (state) | localStorage `ifed.qual.open.{section}[.{storageSuffix}]` (JSON array of open titles) | QualitativeBlock.tsx:68-119 | `defaultOpen` seeds all open only if key absent. |
| SH-QB-08 | deck | Owner copy: lib/questions.ts `QUALITATIVE_QUESTIONS.individual` (lines 697-1335, 39 groups, ~232 question ids) | lib/questions.ts:697 | Frozen. Also `STORY_DECK_TITLE` (:31), `PRICE_DECK_TITLE` (:35). |

## SH-QF. Shared: QuestionField (components/QuestionField.tsx)
| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SH-QF-01 | input (label) | question text (+ optional severity dot), hint line | QuestionField.tsx:94-105 | `<span>{question}</span>` test-asserted (questionPrompt.test.ts). Severity dot title "This check flagged something notable" / "...something to look at". |
| SH-QF-02 | metric | "Work it out in steps:" + numbered list, then `close` sentence | QuestionField.tsx:106-116 | Text test-asserted. |
| SH-QF-03 | button | "Explain using AI" | QuestionField.tsx:117-126 | Sparkles icon; disabled with title = budget wait message; sends `questionWithSteps(question, steps, close)` + hidden guidance (test-asserted). AI answer can be copied into the box. |
| SH-QF-04 | metric | budget wait line; `CONNECT_AI.gatherFailed` line | QuestionField.tsx:127-134 | |
| SH-QF-05 | input | textarea placeholder "Your analysis..." | QuestionField.tsx:135-142 | `id={questionId}`, class `textarea`, rows 3, autosave 650 ms. |
| SH-QF-06 | metric | "saving..." / "saved" / "save failed, try again" | QuestionField.tsx:143-155 | |

## SH-MT. Shared: MetricTerm / DefinitionLink (components/individual/DefinitionsBlock.tsx)
| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SH-MT-01 | tooltip/button | MetricTerm, title "What is {metric}? Click to open the definition" | DefinitionsBlock.tsx:110-158 | Resolves via lib/individualDefinitions.ts `resolveDefNumber`; unresolved = plain span. `asSpan` → `role="button"` span with stopPropagation. Dotted underline style. |
| SH-MT-02 | link | DefinitionLink (default "Definition"; prominent variant is a large rounded CTA) | DefinitionsBlock.tsx:38-80 | `openDefinition(number)`. |
| SH-MT-03 | definition-set | DefinitionsBlock (inert, returns null) | DefinitionsBlock.tsx:23-31 | Called by ValuationCard, PerShare, Dupont, MetricsTrends, HistoricalFinancials. |

## SH-DQ. Shared: DefinitionQuestions (components/DefinitionQuestions.tsx)
Rendered inside DefinitionPanel (part D), not in part A sections.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SH-DQ-01 | question-set | h4 "Precise Qualitative Questions" + "{saved}/{n} answered" | DefinitionQuestions.tsx:37-45 | Convex ids `q1..qN`; field ids `{scopeKey}-q{i}`. Questions are definition Part 9 text (content markdown, frozen). |

## SH-MQ. Shared: MetricQuestions (components/MetricQuestions.tsx)
Economic/credit surfaces; check part D for whether DefinitionPanel mounts it on this page.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SH-MQ-01 | question-set | h4 "Precise Qualitative Questions" + "{saved}/{total} answered"; q-sectors, q-exclude, q1..qN, q-history | MetricQuestions.tsx:83-157 | scopeKey `metric-{n}`; hints copy frozen in file. |

## SH-RR. Shared: ReasonedRating (components/ReasonedRating.tsx)
Not rendered by part A sections; used by later sections (see parts B-D).

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SH-RR-01 | input | prompt text + textarea placeholder "Write your summary here before setting a rating." | ReasonedRating.tsx:117-131 | Debounced save 600 ms; stored as "{reason} \|\| {rating}". `encodeReasonedRating`/`decodeReasonedRating`/`isRatingEnabled` are test-imported (industryStructure.test.ts, readerNotes.test.ts). |
| SH-RR-02 | toggle | 1-5 rating, `role="radiogroup"` aria-label = scaleLabel, buttons `role="radio"` aria-label "1".."5" | ReasonedRating.tsx:134-165 | Disabled until reason non-empty; click same value clears. |

## SH-NA. Shared: NotApplicable (components/NotApplicable.tsx)
| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SH-NA-01 | metric | `{reason ?? fallback}` | NotApplicable.tsx:18-20 | Used by later sections (EquityModels, NextTwoYears, NormalizedEarnings, Position, Reinvestment, ValueLenses). |

## SH-TOC. Shared: PageTOC (components/PageTOC.tsx, mounted in AppShell.tsx:239)
| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SH-TOC-01 | toggle | icon button, aria-label "Close page outline"/"Open page outline" | PageTOC.tsx:164-177 | lg+ only, fixed `z-30 right-4 top-20`. localStorage `ifed.toc.open` ("1"/"0", default open). |
| SH-TOC-02 | link | nav aria-label "Page outline", "On this page", one button per visible h1/h2 in `<main>` | PageTOC.tsx:180-219 | Assigns `id="toc-heading-N"` to headings without an id. Skips headings inside `[hidden]` or not laid out. Needs ≥2 headings. Restyle note: changing a section heading from h2 to another tag removes it from the outline; AiPanel uses lg:z-40 to sit above it (AiPanel.tsx:402). |

## SH-MISC. Other shared pieces in part A scope
| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SH-MISC-01 | chart | Sparkline line/bar; "no series" when <2 points | components/individual/Sparkline.tsx:19-108 | GAIN #7fb87c / LOSS #c87672 hex literals; last bar opacity 1. |
| SH-MISC-02 | section | ErrorBoundary fallback ("Something crashed", "The view hit an error", "Try to recover") | components/ErrorBoundary.tsx:40-55 | |
| SH-MISC-03 | section | MetricSkeleton | components/LoadingState.tsx:12-32 | `animate-pulse`. |

---


## Selectors that must survive

### Selectors (part A)
Referenced by tour code:
- `data-tour="ticker-search"` TickerSearchForm.tsx:79; target in lib/tours/pageTours.ts:281.
- `data-tour="individual-valuation"` IndividualPage.tsx:284; target pageTours.ts:288.
- `data-tour="individual-history"` IndividualPage.tsx:293; targets pageTours.ts:296 and :304 (the "define" step opens definition 2 via `demoDef(2)`).
- `data-tour="individual-checklist"` IndividualPage.tsx:516; target pageTours.ts:314 (ChecklistBlock itself is part D).
- `data-tour="ai-explain"` QualitativeBlock.tsx:130; target pageTours.ts:96 and :337 (other pages' tours; the attribute renders on every QualitativeBlock here too).
- Tour id `individual` → `INDIVIDUAL_TOUR` (lib/tours/index.ts:23, 34, 60; route match `/app/individual`); started by PageTourButton (TickerSearchForm.tsx:69).

Referenced by vitest tests (static source reads):
- pages/IndividualPage.tsx: `<PeerRankingTable`, `collapsible`, `highlightTicker={resolvedTicker}`, `analysis?.ticker?.toUpperCase() ?? ticker` (lib/peerRanking.test.ts:482-496); `excludeTitles={[` block must contain `STORY_DECK_TITLE` and `PRICE_DECK_TITLE` (lib/story.test.ts:16, 67-70).
- components/PeerRankingTable.tsx: `<div id={bodyId} hidden={!expanded}>`, `role="switch"`, `aria-labelledby={developedLabelId}`, h2 wrapping button (no `<button…><h2`), `if (!open || !industry) return;`, `open && withExposures && industry ?`, `open && ticker ?`, no `IntersectionObserver`, `forgetResource(cacheKey)`, `PEER_RANKING.developedOnly|minMcap|billions|loading|noneAfterFilters` and no inline literals for those strings, cache-key literals only in this file (lib/peerRanking.test.ts:164-180, 498-545).
- components/CompanyScorecardTable.tsx: `highlightTicker?: string;`, `const marked = highlightTicker?.toUpperCase();`, `isMarked ? "font-bold text-gold"` (class string asserted), `box.scrollTop +=`, no loss/gain class on marked row (lib/peerRanking.test.ts:470-478).
- components/QuestionField.tsx: `<span>{question}</span>`, `Work it out in steps:`, `question: questionWithSteps(question, steps, close),` followed by `guidance,`, no `{guidance}` rendered (lib/questionPrompt.test.ts:19, 112-180).
- components/MetricBlock.tsx: must use `compactLadder(` and not divide by tiers (lib/format.test.ts:106-118).
- components/ReasonedRating.tsx exports `encodeReasonedRating`, `decodeReasonedRating` (lib/industryStructure.test.ts:29-32; lib/stageContext/readerNotes.test.ts:7).

DOM ids (runtime, used by aria-controls / labels / PageTOC):
- `ticker-input` TickerSearchForm.tsx:74, 82.
- `peer-ranking-{industry-slug}` PeerRankingTable.tsx:183, 305 (aria-controls target).
- `{useId}-developed` PeerRankingTable.tsx:187, 225.
- `qual-{section}-{slug(title)}` QualitativeBlock.tsx:171, 200 (aria-controls target).
- `{questionId}` textarea id QuestionField.tsx:136 (label htmlFor 94).
- `{ticker}-{q.id}` ComparisonSection.tsx:284, 288.
- `stmt-{metric.id}-q-history` (via MetricTrendQuestion.tsx:95).
- `g-{metric.id}` SVG gradient MetricBlock.tsx:566, 596.
- `help-popover-tickerSearch` HelpBadge.tsx:56.
- `toc-heading-N` assigned by PageTOC.tsx:61-63 to any h1/h2 lacking an id.

localStorage keys in part A scope:
- `ifed.qual.open.individual.connect` (QualitativeBlock.tsx:68 via IndividualPage.tsx:206)
- `ifed.qual.open.individual.overview` (IndividualPage.tsx:278)
- `ifed.qual.open.individual.leverage-roe` (LeverageRoeSection.tsx:302)
- `ifed.qual.open.individual` (bottom bank, no suffix, IndividualPage.tsx:487) and `ifed.qual.open.individual.growth` (IndividualPage.tsx:358)
- `ifed.principles.open.individual` (PrinciplesBlock.tsx:29)
- `ifed.valuation.stages.{ticker}` (lib/stageStore.ts:15; used by StageToggle/useActiveVariant)
- `ifed.toc.open` (PageTOC.tsx:12)

Convex answer keys (not DOM, but must keep working): section `individual`, scopeKey = route ticker (connect, overview, decks, comparison decks incl. `{q.id}.attempts`); scopeKey `stmt-{metricId}` + questionId `q-history` (statement trend question).

Classes asserted by tests in part A scope: only `font-bold text-gold` on the marked ranking row (CompanyScorecardTable.tsx:224). No test or script outside `src` references any part A selector (checked repo root for `.py/.mjs/.js/.ps1/.ts`).

### Selectors (part B)

DOM attributes:
- `data-tour="growth-viability"`: IndividualPage.tsx:340. No tour step references it (pageTours.ts only targets individual-valuation, individual-history and individual-checklist), so it is present but currently unused. Keep it.
- `data-tour="individual-valuation"`: IndividualPage.tsx:284, targeted by src/lib/tours/pageTours.ts:288. It wraps ValuationCard, not ValuationSection; listed here for cross-reference with part A.
- `data-definition-chart`: DefinitionChart.tsx:69 (rendered in the EVA tab). Part D owns the component; confirm consumers there.
- `role="tablist"` / `role="tab"` / `aria-selected` / `role="tabpanel"`: ValuationSection.tsx:133-151, the tab semantics.
- `id="dcf-lab-{key}"` with `<label htmlFor>`: DcfLabPanel.tsx:322, 352, 381, 396. No test reference found.
- Classes `.btn-gold`, `.btn-outline`, `.panel`, `.panel-soft`, `.eyebrow`, `.label` are used throughout. None are referenced by tests or tour code in this scope.

localStorage keys (all tested unless noted):
- `ifed.valuationTab.{ticker}`: lib/valuationStrip.ts:190; asserted by valuationStrip.test.ts:131.
- `ifed.valuation.stages.{ticker}`: lib/stageStore.ts:15. No test found that asserts the key string.
- `ifed.valuation.stableGrowth.{TICKER}`: lib/stableGrowthChoice.ts:11; asserted by dcfAccuracyDisplay.test.ts:77-84.
- `ifed.story.conversion.{key}` and `ifed.story.mode.{key}`: lib/storyStore.ts:35-36. storyStore.test.ts exists but no literal key assertion was found.
- `ifed.dcfLab.{TICKER}`: lib/dcfLabStore.ts:22; asserted by dcfLabStore.test.ts:36-37.

Text asserted by a component test: GrowthReconciliationSection.test.tsx:25-41 ("Organic revenue trend", "What its reinvestment supports", "Efficiency term (shown, not projected)", "far", the absence of "What its fundamentals fund", and the 3dp % formatting).

Convex answer ids (Convex, not localStorage):
- `indiv.projections.growth_source`
- `indiv.projections.your_estimate`
- `indiv.story.*`, `indiv.price.*`
- `indiv.lab.why_*`
- `indiv.pe_growth.*`
- `growth-{ticker}-{id}`
- `ind.moat` (read only)

QualitativeBlock storageSuffix values: `projections-open`, `projections`, `story`, `price`, `dcf-lab`, `pe-growth`, `growth`.

### Selectors (part C)

- No DOM id, data-tour, or data-* attribute exists in any part C file. pageTours.ts targets on this page (`individual-valuation`, `individual-history`, `individual-checklist`, lib/tours/pageTours.ts:288-314) live outside part C.
- localStorage keys (built at components/QualitativeBlock.tsx:68 as `ifed.qual.open.individual.<suffix>`): `.reinvestment` (ReinvestmentSection.tsx:166), `.capalloc` (UsesOfCashSection.tsx:181), `.strategic` (StrategicResourcesSection.tsx:60), `.earnings` (EarningsBridgeSection.tsx:86), `.esg` (EsgSection.tsx:49), `.esg-rating` (EsgSection.tsx:72). Not referenced by tests, but renaming a suffix resets readers' open state.
- Saved-answer keys (Convex): question ids above (`indiv.reinvest.*`, `ind.capalloc_*`, `ind.sr.*`, `ind.esg.*`, `ind.esgrating.*`, `ind.eq.*`, `ind.earning_power`, `ind.earnings_source`) are the answer keys; must not change.
- Tests that read part C code: lib/format.test.ts:105-116 reads `components/individual/UsesOfCashSection.tsx` source and requires `compactLadder(` and no `/ 1e(12|9|6|3)).toFixed`; lib/reinvestmentDeck.test.ts (deck title "Reinvestment and Value", question wording); lib/esgRatingDeck.test.ts:12-67 (wording, guidance, https links, no collision with static bank).
- Page-bottom exclusion strings that must stay matched to deck titles: "Capital Allocation", "Strategic Resources", "ESG Analysis", "Earnings Quality" (IndividualPage.tsx:490-511).

### Selectors (part D)
- `data-tour="individual-checklist"`: pages/IndividualPage.tsx:516 (wraps ChecklistBlock); referenced lib/tours/pageTours.ts:314.
- `data-tour="ai-explain"`: components/QualitativeBlock.tsx:130 (every deck's Expand/Collapse wrapper, so every deck above and the bottom bank); referenced lib/tours/pageTours.ts:96 and :337 (econ and report tours; first match wins via `document.querySelector`, components/tour/useTargetRect.ts:22, TourOverlay.tsx:57).
- Tour step "define" calls `openDefinition(2)` / `closeDefinition()` (lib/tours/pageTours.ts:21-24, :302-311): DefinitionPanel must stay mounted and open from the store.
- `data-definition-chart`: components/individual/DefinitionChart.tsx:69. No test, tour or script reference found in src/ or frontend/scripts (safe but keep).
- localStorage `ifed.reader.paper`: components/individual/FilingReader.tsx:19.
- localStorage `ifed.qual.open.individual` (bottom bank) and `ifed.qual.open.individual.{comp|governance|powers|moat-direction|rival-moves|position|catalyst}`: components/QualitativeBlock.tsx:68 with suffixes at ManagementCompSection.tsx:82, :94; PowersSection.tsx:62; MoatDirectionSection.tsx:229; RivalMovesSection.tsx:102; PositionSection.tsx:148; CatalystTrapSection.tsx:46.
- DOM ids `qual-individual-{slug(groupTitle)}`: QualitativeBlock.tsx:168 (aria-controls target). `help-popover-definitions`: HelpBadge.tsx:56.
- Convex question ids that other code reads: `ind.forces.{k}.rating` (industry scope, read at PositionSection.tsx:22); 7 Powers group ids read by MoatDirectionSection.tsx:25-41; `chk.*` ids (lib/checklist.ts) read by ChecklistBlock and, per tour copy, the Final Report.
- Test-locked strings (vitest, data-level, not DOM): MoatDirectionSection MetricTerm labels listed in lib/moatDirectionDeck.test.ts:19-22; `POSITION_METRICS` lib/positionDeck.test.ts:23; deck text/titles/ids lib/porterGaps.conformance.test.ts:30-57; definition 890-894 registration lib/individualDefinitions.test.ts:13-45.
