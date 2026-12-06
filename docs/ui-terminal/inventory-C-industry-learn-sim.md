# Content inventory C: Industry, Comparative, Learn, Simulator, Global AI

Contract for the presentation-only restyle. Every row must still render, with the same label, in the same condition, and still work after the restyle. Paths are relative to `C:\Users\Zaki_Mir\Downloads\files\frontend\src` unless absolute. Read from the working tree as found on 2026-12-06 (uncommitted and untracked files included). Line numbers are from that read.

Global rules that bind every row below:
- Heading levels matter. `components/PageTOC.tsx:49-69` scans every visible `h1` and `h2` inside `<main>` to build the page table of contents and stamps `id="toc-heading-N"` on any heading without an id. Changing an `h2` to a `div` (or an `h3` to an `h2`) changes the TOC. Rows note `h1`/`h2` where it applies.
- No em dash (U+2014) in any new copy; U+2212 minus is load-bearing (`SectorMetricsPanel.tsx:85` prints it). `lib/copyHygiene.test.ts` and the `*.conformance.test.ts` files freeze the copy modules listed as owner copy.
- Every metric label stays clickable through `MetricTerm` and opens the shared `DefinitionPanel` (CLAUDE.md education-first contract).

Owner-copy files used by this scope (frozen; text not copied here):

| File | Export | Items |
|---|---|---|
| lib/industryForcesCopy.ts | `FORCE_TITLES` :324 | 6 titles (5 forces + factors) |
| lib/industryForcesCopy.ts | `buildEntryQuestions` :170, `buildRivalryQuestions` :195, `buildSubstitutesQuestions` :220, `buildBuyersQuestions` :237, `buildSuppliersQuestions` :262, `buildFactorsQuestions` :287 | 5, 5, 3, 5, 5, 4 questions |
| lib/industryForcesCopy.ts | `FORCES_SYNTHESIS` :309 (+ `FORCES_SYNTHESIS_TITLE` :333) | 1 question |
| lib/industryForcesCopy.ts | `TILE_LABELS` :19 | 21 labels |
| lib/industryForcesCopy.ts | `SCALE_LABELS` :136, `SUMMARY_PROMPTS` :147, `BARRIER_CELLS` :128, `BARRIER_PROMPTS` :161, `DIAGRAM_LABELS` :337, `DIAGRAM_CENTER` :336, `LEADER_COGS_COLUMNS` :104, `SECTION_STATUS` :353 | 7, 5, 4, 2, 4, 1, 3, 4 |
| lib/industryForcesCopy.ts | `HHI_REFERENCE` :72, `SHARE_STABILITY_REFERENCE` :77, `FINANCIAL_INDUSTRY_NOTE` :63, `KEY_PLAYERS_NOTE` :84, `BARRIER_GRID_NOTE` :88, `LEADER_COGS_TITLE/NOTE/EMPTY` :94-101, `FACTORS_INTRO` :315, `netEntryWindowSentence` :111, `duplicateListingsSentence` :119, `peerCountLabel` :361 | single strings / sentence builders |
| lib/forceForecastCopy.ts | `FORCE_FORECAST_QUESTIONS` :35 | 2 questions (rivalry, substitutes) |
| lib/forceForecastCopy.ts | `FIVE_YEARS_OUT` :24, `FUTURE_RATING_IDS` :27 | 1 string, 5 ids |
| lib/industryDecksB.ts | `buildGroupMapDeck` :176 | 1 group "Reading the Strategic Group Map", 6 questions (only when the map has groups) |
| lib/industryDecksB.ts | `buildShareReturnDeck` :271 | 1 group "Return Against Market Share", 1 question |
| lib/industryDecksB.ts | `buildValueSystemDeck` :351 | 1 group "The Value System Around This Industry", 3 questions (only once value-system data exists) |
| lib/industryDecksB.ts | `buildEvolutionDeck` :541 | 1 group "Industry Evolution", 8 questions |
| lib/industryDecksB.ts | `buildEnvironmentDecks` :622 | 5 groups: Fragmented 6, Emerging 7, Transition to Maturity 8, Declining 6, Global 5 questions |
| lib/industryDecksB.ts | `GROUP_MAP_COPY` :133, `SHARE_RETURN_COPY` :239, `VALUE_SYSTEM_COPY` :297, `EVOLUTION_COPY` :408 (6 card titles), `ENVIRONMENT_SECTION` :590, `buildEvolutionSentences` :453, `buildEnvironmentHeaderNotes` :600, `correlationSentence` :169, `plottedSentence` :151, `shareReturnFitSentence` :251, `shareReturnQuartileSentence` :263, `valueSystemIntro` :313 | 8, 3, 6, 4 keys; 2 keys; builders |
| lib/questions.ts | `QUALITATIVE_QUESTIONS.industry` :541-657 | 8 groups, 38 questions (exact, counted at runtime) |
| lib/questions.ts | `QUALITATIVE_QUESTIONS.comparative` :658-696 | 4 groups, 16 questions |
| lib/questions.ts | `INDUSTRY_DEFINE_TITLE` :26, `HEAD_TO_HEAD_TITLE` :1433, `headToHeadBefore` :1436, `headToHeadAfter` :1450 | 1 + 7 questions (after), 1 (before) |
| lib/connectQuestions.ts | `buildConnectDeck` :372, `CONNECT_DECK_TITLE` :35 | industry 8 questions, comparative 7 |
| lib/connectionsCopy.ts | `STAGE_GOALS` :29, `NEXT_STAGE` :48, `NEXT_STAGE_NOTE` :58, `NEXT_STAGE_LINK` :67, `PEER_RANKING` :79, `PANEL` :23 | 7, 5, 3, 2, 10, 1 keys |
| lib/headToHead.ts | `HEAD_TO_HEAD_ROWS` :105, `ROE_TEACHING` :123, `NOT_COMPARABLE` :126 | 12 rows |
| lib/relationshipMap.ts | `GROUP_ORDER` :10, `BUILD_BUTTON` :76, `BUILDING_TEXT` :75, `SUGGEST_BUTTON` :239, `FALLBACK_LABEL` :240, `SUGGEST_GAVE_UP` :241, `ADDED_ON_REQUEST` :220 | 5 groups |
| lib/valueChain.ts | `CHAIN_COLUMNS` :43, `CHAIN_SIDES` :50 | 4 columns, 3 sides |
| lib/sectorMetrics.ts | `buildIntegrityDeck` | data-driven integrity checks per industry |
| components/ScoreExplainer.tsx | `COPY` :14-34 (inline owner copy) | sector 5 paragraphs, industry 4 paragraphs |
| content/principles/industry.md, comparative.md | via `lib/principlesContent.ts` `getPrinciples` | 1 markdown doc each |
| content/industry/*.md | industry definitions 301-399 | 30 files |
| content/comparative/*.md | comparative definitions 201-299 | 43 files |
| lib/tours/pageTours.ts | `PICKER_TOUR` :376, `INDUSTRY_TOUR` :205, `COMPARATIVE_TOUR` :236 | 4, 3, 3 steps |

## /app/industry and /app/comparative · Picker (pages/IndustryPicker.tsx)

Routes: `App.tsx:113-124` (industry: eyebrow "Stage 03", title "Industry Analysis") and `App.tsx:126-137` (comparative: eyebrow "Stage 04", title "Comparative Stock Analysis"). Both pass `kind="industry"`, so the sector-only scorecard block (lines 102-117) never renders on these two routes.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| INDP-01 | section | eyebrow "Stage 03" / "Stage 04" | App.tsx:119,132; components/SectionHeader.tsx:16 | `.eyebrow` |
| INDP-02 | section | h1 "Industry Analysis" / "Comparative Stock Analysis" | App.tsx:120,133; SectionHeader.tsx:17 | h1, TOC entry. `subtitle` prop is passed but deliberately NOT rendered (SectionHeader.tsx:6-8); keep it unrendered |
| INDP-03 | button | "Show me this page" (Compass icon) | IndustryPicker.tsx:95; onboarding/PageTourButton.tsx:15-26 | starts tour "picker" (`PICKER_TOUR`, id `page-picker` v2) |
| INDP-04 | section | Principles block: eyebrow "Principles", h2 = H1 of content/principles/industry.md (prefix "Principles:" stripped), right tag "Read" / "Hide" | IndustryPicker.tsx:99; PrinciplesBlock.tsx:50-79 | collapsed by default; localStorage `ifed.principles.open.industry` ("1"/"0"); body via Markdown, max-h 72vh scroll. h2 enters the TOC |
| INDP-05 | section | panel wrapping search | IndustryPicker.tsx:119 | `data-tour="picker-list"` (tour step "list") |
| INDP-06 | input | label "Search industries"; placeholder "Type to filter, e.g. Semiconductors, Insurance, Pharmaceuticals" | IndustryPicker.tsx:120-135 | `id="industry-search"` (label `htmlFor`); class `field`; Search icon |
| INDP-07 | metric | `{filtered} of {total} industries` + ` · {n} sectors` | IndustryPicker.tsx:138-141 | the suffix only when grouped |
| INDP-08 | button | "Expand all" / "Collapse all" | IndustryPicker.tsx:142-150 | only when grouped, groups exist, and not searching |
| INDP-09 | section | sector group header button: h3 `{sector}`; line `{n} industry\|industries · {n} companies`; chevron | IndustryPicker.tsx:203-226 | collapsed by default; `aria-expanded`, `aria-controls="sector-{slug}"`; all open while a search is typed; sorted by company count, "Other" last |
| INDP-10 | link | industry card: h3 `{name}`, `{n} listed companies`, ArrowUpRight | IndustryPicker.tsx:252-268 | links to `{basePath}/{name}`; staggered `animate-fade-up` delay |
| INDP-11 | section | body `id="sector-{slug}"` grid of cards | IndustryPicker.tsx:229-236 | |
| INDP-12 | section | ungrouped grid of cards (fallback when entries carry no sector) | IndustryPicker.tsx:168-173 | |
| INDP-13 | section | `No industries match "{query}".` | IndustryPicker.tsx:272-279 | |
| INDP-14 | section | DefinitionPanel sidebar mounted | IndustryPicker.tsx:179 | see SHARED-DEF |

## /app/industry/:industry · Page shell (pages/IndustryDetail.tsx, mode="industry")

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| INDU-HDR-01 | link | "Back to industries" (ChevronLeft) | IndustryDetail.tsx:278-284 | to `/app/industry`; class `btn-ghost` |
| INDU-HDR-02 | section | eyebrow "Industry Analysis"; h1 `{industry}` | IndustryDetail.tsx:286-295 | h1 TOC; subtitle passed but not rendered |
| INDU-HDR-03 | button | "Show me this page" | IndustryDetail.tsx:294 | tour "industry" (`INDUSTRY_TOUR`, id `page-industry` v1; steps target `[data-tour="industry-scorecard"]`, demo opens def 306) |
| INDU-HDR-04 | section | Stage goal panel (text = `STAGE_GOALS.industry`) | IndustryDetail.tsx:297; StageGoalPanel.tsx:20-28 | gold left border |
| INDU-HDR-05 | deck | Connect deck "Connect the Earlier Stages to This Industry" (8 questions) | IndustryDetail.tsx:299-311 | only once the parent sector is known; `defaultOpen`, `hideHeader`; localStorage `ifed.qual.open.industry.connect` |
| INDU-HDR-06 | section | DataStatusBanner "Live data unavailable - showing simulated placeholder data" + "The analysis backend could not be reached, so every figure on this page is a synthetic example. Do not use these numbers for real analysis." | IndustryDetail.tsx:314; DataStatusBanner.tsx:10-27 | only when `!isLive`; `role="alert"`; the hyphen in the title is existing copy |
| INDU-HDR-07 | section | Principles block for topic "industry" | IndustryDetail.tsx:316 | localStorage `ifed.principles.open.industry` (shared with picker) |
| INDU-DEF-01 | section | h2 "Define This Industry First" | IndustryDetail.tsx:320-323 | h2 TOC; gold mono label + rule |
| INDU-DEF-02 | section | "Before judging any average, establish how this industry actually works: what it does, who the players are, the unit economics of one sale, and what is driving growth. Aim to know it the way a specialist researcher would." | IndustryDetail.tsx:324-328 | |
| INDU-DEF-03 | button | "How to read an industry" (prominent DefinitionLink, BookOpen) | IndustryDetail.tsx:329-331 | opens definition 329 |
| INDU-DEF-04 | deck | "Define This Industry First" (8 questions, `QUALITATIVE_QUESTIONS.industry`) | IndustryDetail.tsx:333-340 | localStorage `ifed.qual.open.industry.define` |
| INDU-LOAD-01 | section | PanelSkeleton "Loading the industry structure figures…" | IndustryDetail.tsx:345-347, 354 | structure loading, and Suspense fallback for the lazy chunk |
| INDU-LOAD-02 | section | PanelLoadError "Couldn't load the industry structure figures." + "Retry" | IndustryDetail.tsx:349-351; DataStatusBanner.tsx:40-55 | |
| INDU-SC-01 | section | wrapper for the scorecard | IndustryDetail.tsx:373 | `data-tour="industry-scorecard"` (two tour steps) |
| INDU-SC-02 | section | ScorecardSkeleton "Loading industry scorecard…" | IndustryDetail.tsx:375 | `role="status"` |
| INDU-SC-03 | section | PanelLoadError "Couldn't load the industry scorecard." (or backend message) + "Retry" | IndustryDetail.tsx:376-381 | |
| INDU-SC-04 | section | eyebrow "Current-Year Fundamentals"; h2 "Industry Scorecard"; right `{n} companies · FY{year}` | IndustryDetail.tsx:384-391; SectorMetricsPanel.tsx:54-62 | h2 TOC |
| INDU-SC-05 | metric | "ROIC − WACC spread" with sentence "Capital employed earns above its cost, growth creates value." or "Returns sit below the cost of capital, growth destroys value."; value `+x.xxx pp` / `−x.xxx pp` | SectorMetricsPanel.tsx:64-89 | only when roic and wacc both exist; gain/loss colour; U+2212 |
| INDU-SC-06 | metric | grouped metric tiles: h3 group name (eyebrow), MetricTerm label (prefix "DuPont · " stripped), value button | SectorMetricsPanel.tsx:91-137 | metric set from payload `data.metrics`; value button `title` = `{industry} · {label}, click for history` or the metric definition; click opens history + Part 9 question deck saved under section "industry" |
| INDU-GS-01 | section | eyebrow "Value Discipline"; h3 "Scorecard Verdict" | GroupScorePanel.tsx:53-60 | `data-tour="group-score"` (no tour step targets it today); renders only when score or integrity checks exist |
| INDU-GS-02 | metric | `{industry} scores {score} / 100, ranking #{rank} of {peers} industries.` | GroupScorePanel.tsx:61-89 | score is a button opening def 323, `title="What is the Value Score?"`; colour by band |
| INDU-GS-03 | toggle | "How the industry Value Score works" (Info icon, chevron) | GroupScorePanel.tsx:93; ScoreExplainer.tsx:41-71 | collapsed; `aria-expanded`; 4 paragraphs of inline owner copy |
| INDU-GS-04 | section | eyebrow "Integrity Questions"; h4 "Do the numbers hold up?" | GroupScorePanel.tsx:97-103 | |
| INDU-GS-05 | deck | integrity deck (data-driven checks, severity dots) | GroupScorePanel.tsx:105-111 | localStorage `ifed.qual.open.industry.integrity`; severity dot `title` "This check flagged something notable" / "This check flagged something to look at" (QuestionField.tsx:99) |
| INDU-LC-01 | section | eyebrow "Industry Life Cycle" + stage chip "Emerging" / "Growth" / "Mature" / "Declining" (+ " · low confidence") | IndustryDetail.tsx:403; industry/LifecyclePanel.tsx:57-72 | only when `data.lifecycle`; `data-tour="industry-lifecycle"` (no tour step today); stage icons Sprout / TrendingUp / Landmark / TrendingDown |
| INDU-LC-02 | section | reading sentence (payload `lifecycle.reading`) | LifecyclePanel.tsx:73 | |
| INDU-LC-03 | metric | "Median growth (5y)", "Margin slope" (`+Npp/yr`), "Down years (of 3)", "Years used"; "n/a" fallbacks | LifecyclePanel.tsx:74-93 | 4 tiles |
| INDU-LC-04 | section | note (payload `lifecycle.note`) | LifecyclePanel.tsx:94 | |
| INDU-LC-05 | section | not-applicable form: eyebrow "Industry Life Cycle" (HelpCircle) + reason | LifecyclePanel.tsx:46-55 | |
| INDU-QB-01 | deck | page-bottom bank, header eyebrow "Qualitative", h2 "Frameworks & Open Questions" | IndustryDetail.tsx:470-485; QualitativeBlock.tsx:155-163 | h2 TOC. Renders industry groups EXCEPT "Define This Industry First", the connect deck, "The Five Competitive Forces", "Entry and Exit Barrier Grid". Shows 7 groups: Strategic Groups (10), Investor Psychology (4), ESG & Sustainability (1), Strategic Position (4), Consumer & Resource Dynamics (3), Money Flow (2), Industry Mechanics & KPIs (6). The static "Strategic Groups" deck must stay here (comment :476-479). localStorage `ifed.qual.open.industry` |
| INDU-NX-01 | link | "Compare the companies in this industry" (ArrowRight) | IndustryDetail.tsx:487-497 | to `/app/comparative/{industry}`; `btn-outline` |
| INDU-NX-02 | section | Next stage panel: eyebrow "Connections"; h3 "Next: the largest companies in this industry" | IndustryDetail.tsx:499; connections/NextStagePanel.tsx:204-224 | |
| INDU-NX-03 | link | up to 10 company links `TICKER (Name)` | NextStagePanel.tsx:119-155 | to `/app/individual/{ticker}`; from structure top10 or scorecard tickers |
| INDU-NX-04 | link | `Compare all companies in {industry}` | NextStagePanel.tsx:143-152 | |
| INDU-NX-05 | section | "No companies have been returned for this industry yet. Search for one by ticker instead." | NextStagePanel.tsx:141 | when list empty |
| INDU-SIDE-01 | section | DefinitionPanel with `seriesIndex` | IndustryDetail.tsx:502 | see SHARED-DEF |
| INDU-AI-01 | section | page AI context published (`setPageAiContext`) | IndustryDetail.tsx:182-190 | not DOM; keeps "Explain using AI" grounded |

## /app/industry/:industry · Structure sections (components/industry/*, lazy chunk IndustryStructureSections.tsx)

Rendered only in industry mode once the structure payload exists (IndustryDetail.tsx:353-370). Order in the DOM: Key Players, Five Forces, Barrier Grid, Group Map, Share and Return, Value System, Evolution, Evolution deck, Environment decks.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| INDU-KP-01 | section | h3 "Key Players" | industry/KeyPlayersPanel.tsx:34-37 | hidden when top10 empty |
| INDU-KP-02 | table | columns "#", "Company", "Ticker", "Revenue (USD)", "Share", "Relative share" | KeyPlayersPanel.tsx:40-76 | up to 10 rows; Ticker is a link to `/app/individual/{ticker}`; revenue `$xB`/`$xM`; share `x.x%` |
| INDU-KP-03 | section | `KEY_PLAYERS_NOTE` + duplicate-listings sentence | KeyPlayersPanel.tsx:79-82 | |
| INDU-FF-01 | section | h2 "The Five Competitive Forces" | industry/FiveForcesSection.tsx:219-222 | h2 TOC |
| INDU-FF-02 | chart | Forces diagram (desktop 3x5 grid): "Potential entrants" top, "Suppliers" left, "Industry competitors: rivalry among existing firms" centre, "Buyers" right, "Substitutes" bottom, SVG arrows between | forces/ForcesDiagram.tsx:78-148 | each box is a button `aria-pressed`, shows the reader's saved 1-5 rating under the label; click toggles URL param `?force=entry\|rivalry\|substitutes\|buyers\|suppliers` (replace) |
| INDU-FF-03 | chart | Forces diagram mobile stack (`sm:hidden`): entry, rivalry, suppliers, buyers, substitutes, labelled with FORCE_TITLES (rivalry uses the centre label) | ForcesDiagram.tsx:151-163 | |
| INDU-FF-04 | chart | Radar "Your Ratings": axes Entry, Rivalry, Buyers, Substitutes, Suppliers; series `value` (today, gold solid) and `future` (white dashed) | forces/ForcesRadar.tsx:36-101 | hidden until any rating exists; dashed series only when all five future ratings exist; legend "Solid: today · Dashed: five years out"; partial line `Five years out: {list}. The dashed outline appears once all five are rated.`; sr-only text `Force ratings today: ...` |
| INDU-FF-05 | section | Force card h4 = `FORCE_TITLES[force]` | forces/ForceCard.tsx:52-53 | only the selected force |
| INDU-FF-06 | section | Entry card evidence tiles (TILE_LABELS via buildEntryTiles) | ForceCard.tsx:56; forces/EvidenceTile.tsx:12-41 | each tile label is a MetricTerm (industry resolver); value, suffix, percentile line; unavailable shown italic |
| INDU-FF-07 | section | Entry card reference text (HHI + share stability + net entry window + duplicates + financial note) | FiveForcesSection.tsx:178; ForceCard.tsx:59-61 | |
| INDU-FF-08 | table | Leader COGS table: title "The four largest companies' cost of goods as a share of revenue"; columns from LEADER_COGS_COLUMNS (company, first, last) + sparkline column | forces/LeaderCogsTable.tsx:56-113 | ticker link to individual page; name hidden below sm; sparkline `role="img"` aria-label `{name} cost of goods as a share of revenue, {y1} to {y2}`; empty text LEADER_COGS_EMPTY; note LEADER_COGS_NOTE. Rendered in Entry card AND in Barrier Grid |
| INDU-FF-09 | section | Rivalry card tiles (buildRivalryTiles) | FiveForcesSection.tsx:181 | |
| INDU-FF-10 | input | Substitutes card: label "Pick the substitute industry"; select with first option "Select an industry", options `{name} ({n} companies)` | forces/SubstitutesPicker.tsx:87-101 | saves Convex answer `ind.forces.substitutes.pick` |
| INDU-FF-11 | section | "Loading the substitute industry's figures." | SubstitutesPicker.tsx:104-106 | |
| INDU-FF-12 | metric | `{industry} compared with {pick}` + comparison tiles "Revenue growth over five years", "Median operating margin" (two rows each: focal, other) | SubstitutesPicker.tsx:108-130; forces/ComparisonTile.tsx | |
| INDU-FF-13 | metric | "Gross margin spread between companies, {industry}, year by year" with `{year}: {x} pp` list, or "Fewer than five years of gross margin spread data available for {industry}." | SubstitutesPicker.tsx:133-151 | needs 5+ years |
| INDU-FF-14 | section | Buyers / Suppliers card: "No {buyer\|supplier} industry selected yet. Pick one in the Value System section below, and the comparison will appear here." | forces/AdjacentIndustryTiles.tsx:55-65 | reads Convex `ind.chain.buyer` / `ind.chain.supplier` |
| INDU-FF-15 | section | "Loading the chosen industry's figures." | AdjacentIndustryTiles.tsx:67-71 | |
| INDU-FF-16 | metric | `{industry} compared with {partner}` + 5 tiles: "Companies behind these figures", "Herfindahl-Hirschman Index (HHI)", "Herfindahl-Hirschman Index five years ago", "Median operating margin", "Revenue growth over five years" | AdjacentIndustryTiles.tsx:93-124 | |
| INDU-FF-17 | metric | "Days payable (this industry)" / "Days receivable (this industry)" with `{year}: {n} days` lists | AdjacentIndustryTiles.tsx:127-161 | when series exist |
| INDU-FF-18 | deck | force question group (title = force title; counts in owner-copy table; rivalry and substitutes end with their five-years-out question) | ForceCard.tsx:72-79 | localStorage `ifed.qual.open.industry.forces-{first-id-3-parts}` |
| INDU-FF-19 | input | ReasonedRating today: prompt SUMMARY_PROMPTS[force]; textarea placeholder "Write your summary here before setting a rating."; scale label; 1-5 radio buttons | ForceCard.tsx:82-90; ReasonedRating.tsx:115-166 | Convex id `ind.forces.{force}.rating`; buttons disabled until the reason has text; `role="radiogroup"` `aria-label={scaleLabel}`, each `role="radio"` `aria-label="{n}"`; stored as `reason || n`; autosave 600 ms; drives diagram numbers and radar |
| INDU-FF-20 | input | ReasonedRating five years out: prompt "Five years out" | ForceCard.tsx:93-101 | Convex id `ind.forces.{force}.future_rating` |
| INDU-FF-21 | section | Factors card h4 "Factors That Act Through the Forces"; italic intro FACTORS_INTRO; 4 questions | FiveForcesSection.tsx:258-269 | only while a force is selected; no rating |
| INDU-FF-22 | deck | "Industry Forces Account" synthesis (1 question) in a panel | FiveForcesSection.tsx:272-283 | only while a force is selected; localStorage `ifed.qual.open.industry.forces-synthesis` |
| INDU-BAR-01 | section | h3 "Entry and Exit Barrier Grid" | industry/BarrierGrid.tsx:63-66 | |
| INDU-BAR-02 | chart | 2x2 grid: cell labels BARRIER_CELLS with axis captions "High entry, low exit", "High entry, high exit", "Low entry, low exit", "Low entry, high exit"; axis labels "Entry barriers" / "high at top", "Exit barriers" / "low at left, high at right" | BarrierGrid.tsx:27-94 | quadrant order is reading order |
| INDU-BAR-03 | section | eyebrow "Entry evidence" + entry tiles + Leader COGS table + net entry / duplicates sentence | BarrierGrid.tsx:97-105 | |
| INDU-BAR-04 | section | eyebrow "Exit evidence" + exit tiles | BarrierGrid.tsx:108-111 | |
| INDU-BAR-05 | input | two ReasonedRatings: BARRIER_PROMPTS.entry / .exit with SCALE_LABELS.entryBarrier / .exitBarrier | BarrierGrid.tsx:114-128 | Convex ids `ind.forces.barrier.entry`, `ind.forces.barrier.exit` |
| INDU-BAR-06 | section | BARRIER_GRID_NOTE | BarrierGrid.tsx:130 | |
| INDU-GM-01 | section | PanelSkeleton "Loading the strategic group map." / PanelLoadError (WHAT.groupMap) + "Retry" | IndustryStructureSections.tsx:141-145 | |
| INDU-GM-02 | section | eyebrow "Strategic Group Map" (Grid2x2) | industry/StrategicGroupMap.tsx:146-148 | `data-tour="strategic-group-map"` (no tour step today) |
| INDU-GM-03 | button | "How the strategic-group map works" (prominent DefinitionLink) | StrategicGroupMap.tsx:150-152 | opens def 328 |
| INDU-GM-04 | input | "Horizontal axis" select + meaning line; "Vertical axis" select + meaning line | groupmap/AxisSelector.tsx:28-65 | `id="groupmap-axis-x"`, `id="groupmap-axis-y"`; picking the other side's axis swaps them; options limited to axes with coverage; writes URL params `gx`, `gy` (replace); deep link read once on mount |
| INDU-GM-05 | section | correlation sentence | StrategicGroupMap.tsx:156 | |
| INDU-GM-06 | section | legend: shape swatch + group label per group | StrategicGroupMap.tsx:159-166; groupmap/palette.tsx:36-64 | shape AND colour encode the group (circle, square, diamond, triangle; 6 neutral colours, never gain/loss) |
| INDU-GM-07 | toggle | checkbox "Show five-year movement" | StrategicGroupMap.tsx:167-175 | off by default |
| INDU-GM-08 | chart | Bubble scatter: X = chosen axis (label, % ticks), Y = chosen axis (label, % ticks), Z = revenue share (bubble AREA 36-1100 px); one Scatter series per group + "Unclassified"; highlighted ticker white stroke | groupmap/BubbleChart.tsx:123-188 | `h-80`, min width 320 with horizontal scroll; animation off under reduced motion; tooltip: `{ticker} {name}`, `{x}: n%`, `{y}: n%`, "Revenue share: n%", "Pre-tax return on capital: n%", group |
| INDU-GM-09 | chart | five-year arrows overlay (line + arrowhead marker) | groupmap/FiveYearArrows.tsx:47-62 | marker `id="groupmap-five-year-arrowhead"`; only firms with both past coordinates |
| INDU-GM-10 | section | bubble note + plotted sentence + pre-tax note | StrategicGroupMap.tsx:189-192 | |
| INDU-GM-11 | table | group cards: label (shape + colour), `{n} company\|companies`; "Combined share", "Median pre-tax return", "Range" (`a% to b%` or "Not reported"); member list `TICKER name  x% return · y% share` | groupmap/GroupTable.tsx:19-90 | members sorted by pre-tax return; ticker links to individual page; highlighted ticker gold bold; empty "No companies mapped to this group." |
| INDU-GM-12 | deck | "Reading the Strategic Group Map" (6 questions) | StrategicGroupMap.tsx:71-93,196 | localStorage `ifed.qual.open.industry.groupmap`; AI dataContext is the map JSON |
| INDU-GM-13 | section | not-applicable form: title + reason (fallback GROUP_MAP_COPY.noMap) + definition link + deck | StrategicGroupMap.tsx:95-110 | |
| INDU-GM-14 | section | no-firms form: "No companies in this industry have both {x} and {y} on file." + " Try a dimension with more coverage:" + axis selector + deck | StrategicGroupMap.tsx:119-139 | |
| INDU-GM-15 | section | `?ticker=` highlight | IndustryDetail.tsx:165-171 | highlight only when the ticker is plotted |
| INDU-SR-01 | section | eyebrow "Share and Return" (TrendingUp) | industry/ShareReturnCurve.tsx:136-138 | `data-tour="share-return-curve"` (no tour step today) |
| INDU-SR-02 | chart | ComposedChart: X "Revenue share (percent, log scale)" (log scale, `n%` ticks), Y "Pre-tax return on capital" (`n%`); Scatter "Companies" (gold) + Line quadratic fit (white, 50 points, no dots) | ShareReturnCurve.tsx:140-190 | `h-72`, min width 320; tooltip `{ticker}`, "Revenue share: x.xx%", "Pre-tax return on capital: x.xx%" (companies only) |
| INDU-SR-03 | section | fit sentence; quartile sentence; caveat paragraph | ShareReturnCurve.tsx:192-207 | fit only with `fit`; quartile only with both medians |
| INDU-SR-04 | deck | "Return Against Market Share" (1 question) | ShareReturnCurve.tsx:87-104,209 | localStorage `ifed.qual.open.industry.sharereturn` |
| INDU-SR-05 | section | empty form: title + reason or "Not enough companies here carry both a revenue share and a return on capital to draw this curve." + deck | ShareReturnCurve.tsx:106-118 | |
| INDU-VS-01 | section | PanelSkeleton / PanelLoadError (WHAT.valueSystem) | IndustryStructureSections.tsx:165-169 | |
| INDU-VS-02 | section | eyebrow "Value System" (Link2) + intro `valueSystemIntro(industry)` | industry/ValueSystemSection.tsx:233-238 | `data-tour="value-system"` (no tour step today) |
| INDU-VS-03 | input | "Which industry supplies the most important input?" select; "Which industry buys the output?" select; first option "Select an industry…"; options `{name} ({n} companies)` | ValueSystemSection.tsx:36-70,247-260 | Convex saves `ind.chain.supplier`, `ind.chain.buyer`; restored once per industry; loading line "Loading industries…" |
| INDU-VS-04 | table | columns "Metric", `{supplier}` (or "Supplier"), `{industry} (focal)`, `{buyer}` (or "Buyer"); rows "Companies behind these figures", "Herfindahl-Hirschman Index (HHI) now", "Herfindahl-Hirschman Index (HHI) five years ago", "Median operating margin", "Revenue growth over five years" | ValueSystemSection.tsx:265-323 | only when both picks set and data back; row labels are MetricTerms; HHI as `n pts`; focal column gold |
| INDU-VS-05 | chart | "Days payable / Days receivable for {industry}" LineChart: X year, Y days (`nd`), series "Days payable" (gold) and "Days receivable" (steel blue), legend, tooltip `x.x days` | ValueSystemSection.tsx:73-111,325-339 | `h-56`; label words are MetricTerms |
| INDU-VS-06 | deck | "The Value System Around This Industry" (3 questions) | ValueSystemSection.tsx:341-351 | localStorage `ifed.qual.open.industry.valuesystem` |
| INDU-EVO-01 | section | eyebrow "Industry Evolution" | industry/EvolutionDashboard.tsx:79-80 | `data-tour="industry-evolution"` (no tour step today) |
| INDU-EVO-02 | chart | 6 cards, titles "Revenue and growth" (area, `nB`), "Companies and net entry" (line), "Concentration (HHI)" (line, points), "Gross margin spread between companies" (line, `pt`), "Research and development spread between companies" (line, `pt`), "Capital spending against depreciation" (line, `x`) | EvolutionDashboard.tsx:65-91; evolution/MiniChart.tsx | each: X year, Y formatted, tooltip, height 120, `role="img"` with alt text "Line chart, {y1} to {y2}: ..."; sentence under each; fewer than 2 points shows "Not available for this industry"; gradient `id="miniChartFill"` |
| INDU-EVO-03 | section | life-cycle note paragraph | EvolutionDashboard.tsx:93-95 | |
| INDU-EVO-04 | deck | "Industry Evolution" (8 questions) directly under the charts | IndustryStructureSections.tsx:188-197 | localStorage `ifed.qual.open.industry.evolution` |
| INDU-ENV-01 | section | eyebrow "Structural Fit"; h2 "Which Environment Is This?" | industry/EnvironmentDecks.tsx:93-99 | h2 TOC; `data-tour="industry-environment"` (no tour step today) |
| INDU-ENV-02 | deck | 5 collapsible decks, each header h3 = title + indicator note line: "Competing in a Fragmented Industry", "Competing in an Emerging Industry", "The Transition to Maturity", "Competing in a Declining Industry", "Competing in a Global Industry" | EnvironmentDecks.tsx:33-70,100-110 | all collapsed (state not persisted); header button `aria-expanded`, `aria-controls="env-deck-{slug}"`; inner QualitativeBlock localStorage `ifed.qual.open.industry.env-{slug}` |

## /app/comparative/:industry · Page (pages/IndustryDetail.tsx, mode="comparative")

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| COMP-HDR-01 | link | "Back to industries" | IndustryDetail.tsx:278-284 | to `/app/comparative` (label is the same in both modes) |
| COMP-HDR-02 | section | eyebrow "Comparative Stock Analysis"; h1 `{industry}` | IndustryDetail.tsx:286-295 | |
| COMP-HDR-03 | button | "Show me this page" | IndustryDetail.tsx:294 | tour "comparative" (`COMPARATIVE_TOUR`, steps target `[data-tour="comparative-scorecard"]`, demo def 205) |
| COMP-HDR-04 | section | Stage goal panel `STAGE_GOALS.comparative` | IndustryDetail.tsx:297 | |
| COMP-HDR-05 | deck | "Connect the Earlier Stages to This Peer Group" (7 questions) | IndustryDetail.tsx:299-311 | once the parent sector is known (comes from the company payload); localStorage `ifed.qual.open.comparative.connect` |
| COMP-HDR-06 | section | DataStatusBanner | IndustryDetail.tsx:314 | when not live |
| COMP-HDR-07 | section | Principles block topic "comparative" | IndustryDetail.tsx:316 | localStorage `ifed.principles.open.comparative` |
| COMP-PR-01 | section | h2 "Per-Ticker Value Ranking" | IndustryDetail.tsx:405-411; PeerRankingTable.tsx:271-298 | h2 TOC; not collapsible here, so it fetches on mount |
| COMP-PR-02 | toggle | switch "US / developed only" | PeerRankingTable.tsx:224-246 | `role="switch"` `aria-checked` `aria-labelledby` (useId) |
| COMP-PR-03 | input | "Min mkt cap" number input, placeholder "0", suffix "$B" | PeerRankingTable.tsx:247-265 | `aria-label="Minimum market cap in billions"`; 400 ms debounce |
| COMP-PR-04 | toggle | "Whole industry" / "Its strategic group only" | PeerRankingTable.tsx:198-223 | company page only (needs highlightTicker); not on this route |
| COMP-PR-05 | section | MatrixSkeleton "Loading value ranking…"; PanelLoadError "Couldn't load the value ranking." + Retry; empty "No companies are left once these filters are applied. ..." | PeerRankingTable.tsx:305-327 | body `id="peer-ranking-{slug}"` |
| COMP-PR-06 | table | CompanyScorecardTable over the ranking, with ROIC − WACC spread column and the "Exposure" column group appended | PeerRankingTable.tsx:316-321 | see COMP-SC rows for the table contract |
| COMP-SC-01 | section | h2 "Company Scorecard" (over loading, error and table states) | IndustryDetail.tsx:72-77,413-432 | h2 TOC |
| COMP-SC-02 | section | MatrixSkeleton "Loading company scorecard…" / PanelLoadError "Couldn't load the company scorecard." + Retry | IndustryDetail.tsx:413-428 | |
| COMP-SC-03 | section | wrapper | IndustryDetail.tsx:431 | `data-tour="comparative-scorecard"` (two tour steps) |
| COMP-SC-04 | table | CompanyScorecardTable: sticky "Company" column; group header row (one `colgroup` per metric group, eyebrow); metric header row (MetricTerm label + sort button); rows = companies with `FY {year} · {market cap}` sub-line; heat-tinted value cells; footer `as of {date}`; sr-only caption "Per-company fundamentals. {universe}." | CompanyScorecardTable.tsx:122-289 | max-h 75vh scroll box; metric set from payload plus derived "ROIC − WACC Spread" (`withRoicWaccSpread`); header `title` = metric definition |
| COMP-SC-05 | button | sort button per metric: aria-label "Rank companies by {label}"; title cycles "Rank companies by {label}, high to low" / "Ranked high to low, click for low to high" / "Ranked low to high, click to restore the source order" | CompanyScorecardTable.tsx:173-199 | `aria-pressed`; ArrowUpDown / ArrowDown / ArrowUp |
| COMP-SC-06 | link | company ticker per row | CompanyScorecardTable.tsx:218-229 | to `/app/individual/{ticker}` |
| COMP-SC-07 | button | each value cell `role="button"` `tabIndex=0`; title = cell note, or `{ticker} · {label}, click for history`, or definition | CompanyScorecardTable.tsx:252-277 | click / Enter / Space opens the sidebar with that company's history and the metric's full definition |
| COMP-SC-08 | button | "Load more companies" (spinner while loading) | IndustryDetail.tsx:440-450 | +8 up to 20 |
| COMP-SC-09 | button | `Show top 8` | IndustryDetail.tsx:451-460 | when more than 8 loaded |
| COMP-H2H-01 | section | h2 "Head to Head" + "Pick a company and up to three rivals from this industry. Answer the first question before you look at the figures." | HeadToHeadSection.tsx:141-148 | h2 TOC; only when the scorecard has companies |
| COMP-H2H-02 | input | "Base company" select; "Rival 1", "Rival 2", "Rival 3" selects (first option "None"; map-sourced options suffixed " (from relationship map)") | HeadToHeadSection.tsx:150-184 | changing base resets rivals and hides the table; default rivals from the strategic group |
| COMP-H2H-03 | deck | "Head to Head" before deck (1 question) with "Check my reasons" | HeadToHeadSection.tsx:188-197 | defaultOpen; localStorage `ifed.qual.open.comparative.h2h-before` |
| COMP-H2H-04 | button | "Show the table" / "Hide the table" | HeadToHeadSection.tsx:199-207 | disabled until a rival exists |
| COMP-H2H-05 | toggle | checkbox "Use the whole competitor group" | HeadToHeadSection.tsx:208-217 | only once the relationship map is ready |
| COMP-H2H-06 | section | "Pick at least one rival first." | HeadToHeadSection.tsx:218 | |
| COMP-H2H-07 | section | MatrixSkeleton "Loading the head to head figures…" / PanelLoadError "head to head figures" | HeadToHeadSection.tsx:221-230 | |
| COMP-H2H-08 | table | Head to Head table: note `Fiscal year {y}. {dataNote}` (+ cross-industry sentence); columns "Figure" + one per ticker (sub-line `FY {y} · {industry}` for map rivals, header `title` = name); 12 rows from HEAD_TO_HEAD_ROWS (MetricTerm labels), each followed by `gap to {BASE}` row; after the 4th row "ROE as margin × turnover × multiplier" row and ROE_TEACHING row; then "Share of group revenue, {now\|5 years ago\|10 years ago} ({year})" rows with gap rows or NOT_COMPARABLE; footer "Share of group revenue uses {basis}." | HeadToHeadSection.tsx:252-378 | not-applicable text: reason or "A head to head comparison is not available for this company." |
| COMP-H2H-09 | deck | "Head to Head" after deck (7 questions) with "Check my reasons" | HeadToHeadSection.tsx:234-247 | only when table data applicable; localStorage `ifed.qual.open.comparative.h2h-after` |
| COMP-H2H-10 | button | "Check my reasons" / "Checking..." per question; reply box "Ask AI on your reasons (your answer is unchanged)" | QualitativeBlock.tsx:250-302 | disabled with `title="Write an answer first."` when the answer is empty |
| COMP-RM-01 | section | h3 "Relationship map for {company}" + "Who competes with {company}, what could replace it, who it buys from and sells to, and who could move in." | RelationshipMapPanel.tsx:130-137 | `aria-labelledby="relmap-{ticker}"`, h3 `id="relmap-{ticker}"` |
| COMP-RM-02 | section | status lines: "Checking for a saved map…", BUILDING_TEXT, "The map is still being built. Come back to this page later.", error text | RelationshipMapPanel.tsx:139-146 | `aria-live="polite"`; polls every POLL_MS up to MAX_POLLS |
| COMP-RM-03 | button | "Build the relationship map with Ask AI" + "The last build did not finish: {error}." + `{reason}.` | RelationshipMapPanel.tsx:148-158 | status none or failed; AI runs only on click |
| COMP-RM-04 | section | groups h4 "Competitors", "Substitutes", "Suppliers", "Customers", "Potential entrants" (+ "suggestion" tag on suggestion groups); category sub-headings; link items `name (TICKER) {data label} {added at a reader's request} · product · geography · note · Source: {title link}` + field lines | RelationshipMapPanel.tsx:160-187,379-413 | source links `target="_blank" rel="noopener noreferrer"` through `safeHref` |
| COMP-RM-05 | button | footer: built-at text, dropped text, "Rebuild", rebuild reason | RelationshipMapPanel.tsx:188-195 | |
| COMP-RM-06 | input | "Add a company": input placeholder "Company name" (`aria-label="Company name"`, maxLength 120); group select (`aria-label="Group"`); button "Ask AI to check and add" | RelationshipMapPanel.tsx:288-321 | status "Ask AI is checking. This can take a few minutes."; gave-up text; fallback answer box "Ask AI's full answer (not added to the map)" |
| COMP-RM-07 | input | label "Ask AI about this map"; textarea placeholder "Your question..."; button "Ask AI" / "Asking..."; answer box "Ask AI's answer (not saved to the map)" | RelationshipMapPanel.tsx:352-376 | textarea `id="ask-map-{ticker}"` |
| COMP-VC-01 | section | h3 "Along the value chain"; "Each cell shows now · 5 years ago ({now} · {then} for {ticker}; every other firm uses its own fiscal years)." | ValueChainTable.tsx:50-61 | only with the table open and the map ready |
| COMP-VC-02 | table | columns "Firm", "Gross margin", "Operating margin", "Days receivable", "Days payable" (MetricTerms); side rows "Company", "Suppliers", "Customers"; firm cell `name (TICKER)` + category + `FY a · b` | ValueChainTable.tsx:62-111 | |
| COMP-VC-03 | section | h4 "Substitutes" list: `{category} · {examples with operating margin} · median operating margin {x}` | ValueChainTable.tsx:113-139 | |
| COMP-VC-04 | section | note; loading "Loading the value chain figures…"; error "value chain figures"; not-applicable "The value chain is not available." | ValueChainTable.tsx:33-42,141 | |
| COMP-QB-01 | deck | page-bottom bank "Frameworks & Open Questions": Business Comparison (2), Industry-Specific Success Factors (2), Relative Valuation Discipline (6), Relative Quality, Moat & Resilience (6) | IndustryDetail.tsx:470-485 | excludes only the connect deck; localStorage `ifed.qual.open.comparative` |
| COMP-NX-01 | section | Next stage: eyebrow "Connections", h3 "Next: individual company pages", ticker links (or "No companies have been returned for this industry yet. Search for one by ticker instead.") | IndustryDetail.tsx:499; NextStagePanel.tsx:157-177 | |
| COMP-SIDE-01 | section | DefinitionPanel with seriesIndex | IndustryDetail.tsx:502 | |

## Shared components rendered by the Industry and Comparative pages

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SHARED-QB-01 | toggle | "Expand all" / "Collapse all" pair on every deck | QualitativeBlock.tsx:129-148 | wrapper `data-tour="ai-explain"` (targeted by ECONOMIC and REPORT tours; on these pages it is the first deck found) |
| SHARED-QB-02 | toggle | group header button: chevron, h3 title (gold), counter `{answered}/{total}` (green when complete) | QualitativeBlock.tsx:173-198 | `aria-expanded`, `aria-controls="qual-{section}-{slug}"`; open set stored in localStorage `ifed.qual.open.{section}[.{suffix}]` |
| SHARED-QF-01 | input | question label (with optional severity dot and hint), "Work it out in steps:" ordered list, closing sentence | QuestionField.tsx:94-116 | label `htmlFor={questionId}` |
| SHARED-QF-02 | button | "Explain using AI" (Sparkles) | QuestionField.tsx:117-126 | disabled under the ask budget with `title` = budget wait message; message line repeated under it; `CONNECT_AI.gatherFailed` line on gather failure |
| SHARED-QF-03 | input | textarea placeholder "Your analysis..." | QuestionField.tsx:135-142 | `id={questionId}`, class `textarea`; autosave 650 ms |
| SHARED-QF-04 | section | status "saving...", "saved", "save failed, try again" | QuestionField.tsx:143-155 | |
| SHARED-RR-01 | input | ReasonedRating (see INDU-FF-19) | ReasonedRating.tsx:63-168 | rating never coloured or checked by the app |
| SHARED-MT-01 | tooltip | MetricTerm `title="What is {metric}? Click to open the definition"` | individual/DefinitionsBlock.tsx:126-156 | dotted underline; span form is `role="button"` with Enter/Space; unresolvable labels render as plain text |
| SHARED-DL-01 | button | DefinitionLink default text "Definition" (BookOpen); prominent variant used for "How to read an industry" and "How the strategic-group map works" | DefinitionsBlock.tsx:38-80 | |
| SHARED-DEF-01 | section | DefinitionPanel `<aside aria-label="Metric definition">`: number badge `NNN`, h3 title, HelpBadge, expand button (`aria-label` "Expand panel"/"Collapse panel", title "Widen the panel for long definitions"/"Narrow the panel"), close (`aria-label="Close"`), mobile scrim (`aria-label="Close definition"`) | individual/DefinitionPanel.tsx:204-269 | Escape closes; desktop sticky column 440/720 px; the tours' demo steps call `openDefinition(n)` and need this panel mounted |
| SHARED-DEF-02 | section | panel body: history chart (DefinitionChart) for a clicked cell, "Against its industry and sector" benchmark (individual only), calculation block, markdown body, Part 9 DefinitionQuestions deck; states "loading definition…", "Could not load this definition. Check your connection and reopen to retry." | DefinitionPanel.tsx:271-384 | |
| SHARED-ERR-01 | button | PanelLoadError "Retry" (RefreshCw) with `Couldn't load the {what}.` | DataStatusBanner.tsx:40-55 | |
| SHARED-SK-01 | section | skeleton defaults "Loading…", "Loading data table…", "Loading scorecard…" | Skeletons.tsx:85,138,175-179 | `role="status"` `aria-busy` `aria-live="polite"`; `.shimmer` keyframes must stay reduced-motion safe (CLAUDE.md) |
| SHARED-NA-01 | section | NotApplicable reason line | NotApplicable.tsx:18-20 | |

Not rendered on these routes (checked, out of scope): `GroupValuationBadge`, `connections/SynthesisReview` (only `pages/ReportPage.tsx`), `SectorMetricsTable` and the sector `ScoreExplainer` (picker renders them only for `kind="sector"`).

# Learn (/app/learn)

Scope: `src/pages/LearnPage.tsx`, `src/components/learn/*`. Paths relative to `C:\Users\Zaki_Mir\Downloads\files\frontend`. Route registered at `src/App.tsx:144`, nav item `src/components/AppShell.tsx:46` (label "Learn", inventoried by shell agent).

Owner-copy data: none in this scope. Learn has no question arrays, definitions or markdown. All decks, cards, tests and chats are per-user Convex data (`convex/learn.ts`, `convex/learnTests.ts`, `convex/learnChats.ts`) or AI-generated at runtime. Every label below is UI chrome.

Rendered here, inventoried under Global AI surfaces: `components/AiChat.tsx` (Ask AI tab, props `active companion persist={...}`; Tutor review in TestRunner, props `active companion tutorSeed`). The Socratic tutor lives inside AiChat (`AiChat.tsx:96,173`, `tutorSeed` prop) and is also reached via the "Socratic questions" checkbox in TestBuilder (LEARN-TBLD-08). `BookPicker.tsx` (in scope, below) is also rendered by `AiChat.tsx:630`. `ChatList.tsx` (in scope) is also rendered by `AiPanel.tsx:484`. Any restyle of those two must keep both callers working.

Lib text rendered in this scope (not owner copy): `lib/learnSchedule.ts:9` RATINGS (4 labels), `formatWait`/`describeDue` strings, `lib/learnApi.ts:619` `countText`, `:623` `formatScore` (`{s} of {total} ({pct}%)`), `lib/chatHistory.ts:53` `groupChats` group labels (Today, Yesterday, Previous 7 days, Previous 30 days, Older).

## /app/learn · page shell

| ID | Type | Visible label or heading | Source file:line | Notes |
|---|---|---|---|---|
| LEARN-PAGE-01 | section | eyebrow "Learn" | pages/LearnPage.tsx:110 | class `eyebrow` |
| LEARN-PAGE-02 | section | h1 "Learn" | pages/LearnPage.tsx:111 | |
| LEARN-PAGE-03 | section | "Study with flashcards and tests, and ask the AI about what you are learning." | pages/LearnPage.tsx:112-114 | intro paragraph |
| LEARN-PAGE-04 | tab | tablist `aria-label="Learn sections"` | pages/LearnPage.tsx:117 | role=tablist |
| LEARN-PAGE-05 | tab | "Decks" | pages/LearnPage.tsx:62,119 | role=tab, aria-selected; default tab |
| LEARN-PAGE-06 | tab | "Study" | pages/LearnPage.tsx:63 | role=tab |
| LEARN-PAGE-07 | tab | "Tests" | pages/LearnPage.tsx:64 | role=tab |
| LEARN-PAGE-08 | tab | "Ask AI" | pages/LearnPage.tsx:65 | role=tab |
| LEARN-PAGE-09 | section | tabpanel (`role="tabpanel"`) wrapping the active tab | pages/LearnPage.tsx:135 | tab choice persisted in localStorage `ifed.learn.tab` (LearnPage.tsx:69,73,85); Decks "Study" jump calls `choose("study")` (:136) |
| LEARN-PAGE-10 | section | Ask AI pane: sidebar `ChatList` + `AiChat` in one `panel` | pages/LearnPage.tsx:141-152 | height `h-[calc(100vh-16rem)] min-h-[28rem]`, row at md, column below; list box `md:w-64`, `max-h-48` on mobile; open chat id in localStorage `ifed.learn.chat` (:14,18,94,96) validated by `/^[a-z0-9]{20,40}$/` |
| LEARN-PAGE-11 | section | ChatBoundary error state "This chat could not be shown." | pages/LearnPage.tsx:45 | renders only if AiChat throws; logs `[LearnPage] Ask AI crashed:` |
| LEARN-PAGE-12 | button | "Start a new chat" | pages/LearnPage.tsx:54 | in the error state; resets chat id |
| LEARN-PAGE-13 | section | AiChat (companion mode, persisted chats, `newChatSignal`) | pages/LearnPage.tsx:146-150 | inventoried under Global AI surfaces |

## /app/learn · Decks tab (DecksTab)

| ID | Type | Visible label or heading | Source file:line | Notes |
|---|---|---|---|---|
| LEARN-DECK-01 | button | "New deck" (Plus icon) | components/learn/DecksTab.tsx:68 | toggles the new-deck form; `min-h-[44px]`, class `btn-outline` |
| LEARN-DECK-02 | button | "Import" (FileUp icon) | DecksTab.tsx:75 | toggles ImportPanel |
| LEARN-DECK-03 | input | placeholder "Deck name" | DecksTab.tsx:91 | maxLength 200, autoFocus; shown when panel=new |
| LEARN-DECK-04 | button | "Create" | DecksTab.tsx:96 | submit; disabled when name blank; error toast "Could not create the deck"; opens the new deck |
| LEARN-DECK-05 | section | collapsible "Make a deck with AI" (Sparkles icon, chevron) | DecksTab.tsx:111-128 | button has `aria-expanded`; hosts AiDeckGenerator when open |
| LEARN-DECK-06 | section | `<section aria-label="Your decks">` heading "Your decks" | DecksTab.tsx:130-131 | class `label` |
| LEARN-DECK-07 | section | loading state: 3 shimmer placeholders (`shimmer`, aria-hidden) | DecksTab.tsx:133-139 | while decks undefined |
| LEARN-DECK-08 | section | empty state "No decks yet. Create one, import a file, or make one with AI." (Layers icon) | DecksTab.tsx:141-146 | when decks.length==0 |
| LEARN-DECK-09 | deck | deck row: name button (opens DeckDetail) | DecksTab.tsx:222-223 | hover:text-gold |
| LEARN-DECK-10 | metric | deck row meta line `{n} card(s) · {n} due \| nothing due · {Imported \| Made with AI \| Made by you}` | DecksTab.tsx:224-234, SOURCE_LABEL :24-28 | `{n}` may carry `+` when capped; "card" singular when 1 and not capped; due part gold; hidden until stats load |
| LEARN-DECK-11 | button | "Study" (GraduationCap) | DecksTab.tsx:245 | disabled while stats missing or 0 cards; sets study deck + switches to Study tab |
| LEARN-DECK-12 | button | aria-label "Rename deck" (Pencil icon) | DecksTab.tsx:250 | swaps name for inline input (maxLength 200; Enter commits, Escape cancels, blur commits); error toast "Could not rename the deck" |
| LEARN-DECK-13 | button | aria-label "Delete deck" / armed "Tap again to delete the deck and its cards"; visible text "Delete?" when armed | DecksTab.tsx:258-262 | two-tap confirm, auto-disarms after 3000 ms; toasts `Deleted "{name}"`, "Could not delete the deck"; armed class `text-loss` |
| LEARN-DECK-14 | input | inline rename input (no placeholder) | DecksTab.tsx:206-220 | |

## /app/learn · Deck detail (DeckDetail, opened from Decks tab)

| ID | Type | Visible label or heading | Source file:line | Notes |
|---|---|---|---|---|
| LEARN-DDET-01 | button | "All decks" (ArrowLeft) | components/learn/DeckDetail.tsx:93 | back to list |
| LEARN-DDET-02 | section | missing-deck state "This deck no longer exists." | DeckDetail.tsx:31 | deck===null |
| LEARN-DDET-03 | section | h2 `{deck.name}` | DeckDetail.tsx:42 | |
| LEARN-DDET-04 | metric | `{n} card(s) · {n} due · {n} new` | DeckDetail.tsx:44-47 | "new" part only when `stats.new !== null`; counts may carry `+` |
| LEARN-DDET-05 | button | "Add card" (Plus) | DeckDetail.tsx:52 | toggles CardForm |
| LEARN-DDET-06 | button | "Study" (GraduationCap) | DeckDetail.tsx:55 | disabled with no cards |
| LEARN-DDET-07 | input | CardForm label "Front" (textarea, rows 2) | DeckDetail.tsx:142-143 | class `textarea` |
| LEARN-DDET-08 | input | CardForm label "Back" (textarea, rows 3) | DeckDetail.tsx:146-147 | |
| LEARN-DDET-09 | input | CardForm label "Tags (separated by spaces)" | DeckDetail.tsx:150-151 | |
| LEARN-DDET-10 | button | "Close" (add mode) / "Cancel" (edit mode) | DeckDetail.tsx:155 | |
| LEARN-DDET-11 | button | "Add card" (add mode) / "Save" (edit mode) | DeckDetail.tsx:163 | disabled when saving or both sides blank; toasts "Card added", "Could not save the card" |
| LEARN-DDET-12 | section | loading skeleton, 3 shimmer rows | DeckDetail.tsx:62-68 | status LoadingFirstPage |
| LEARN-DDET-13 | section | empty state "No cards yet. Add one above." | DeckDetail.tsx:71 | |
| LEARN-DDET-14 | deck | card list `<ul>` of CardRow: front text, back text (2-column at md, line-clamp-4) | DeckDetail.tsx:74-78, 203-206 | |
| LEARN-DDET-15 | metric | card status line `New \| Due now \| Due in {wait}` + ` · {tags}` | DeckDetail.tsx:207-210 | `{wait}` from formatWait (`n min`, `n h`, `n day(s)`, `n mo`, years) |
| LEARN-DDET-16 | button | aria-label "Edit card" (Pencil) | DeckDetail.tsx:213 | swaps row for CardForm |
| LEARN-DDET-17 | button | aria-label "Delete card" / armed "Tap again to delete"; text "Delete?" when armed | DeckDetail.tsx:219-223 | two-tap, 3000 ms; toast "Could not delete the card" |
| LEARN-DDET-18 | button | "Show more cards" | DeckDetail.tsx:82 | status CanLoadMore, pages of 50 |
| LEARN-DDET-19 | section | "Loading..." | DeckDetail.tsx:85 | status LoadingMore |

## /app/learn · Import panel (ImportPanel, inside Decks tab)

| ID | Type | Visible label or heading | Source file:line | Notes |
|---|---|---|---|---|
| LEARN-IMP-01 | section | `<section aria-label="Import cards">` h2 "Import cards" | components/learn/ImportPanel.tsx:116,118 | |
| LEARN-IMP-02 | button | aria-label "Close import" (X) | ImportPanel.tsx:119 | |
| LEARN-IMP-03 | section | "CSV, TSV, an Anki text export (.txt), a spreadsheet (.xlsx) or an Anki deck (.apkg, up to 25 MB)." | ImportPanel.tsx:124-126 | |
| LEARN-IMP-04 | input | file chooser label "Choose a file" / "Reading..." (FileUp) | ImportPanel.tsx:128-139 | `<input type="file" class="sr-only">`, deliberately no `accept` (iPad Safari); disabled while reading or saving |
| LEARN-IMP-05 | section | error "Choose a .csv, .tsv, .txt (Anki text export), .xlsx or .apkg file." and parser error messages | ImportPanel.tsx:58,73,141 | class `text-loss` |
| LEARN-IMP-06 | metric | `{n} cards found in {fileName}` + ` ({separator} separated[, HTML turned into text]).` | ImportPanel.tsx:145-149 | n gold; suffix only for text files |
| LEARN-IMP-07 | input | selects "Front", "Back", "Tags" (Tags has "None" option; option labels = header or `Column {n}`) | ImportPanel.tsx:153-170, 235-262 | text imports only |
| LEARN-IMP-08 | table | preview table, columns "Front" \| "Back" (tags shown under back) | ImportPanel.tsx:176-198 | first 5 rows; empty cell shows "(empty)"; text clipped at 240 chars |
| LEARN-IMP-09 | section | "Showing the first 5 of {n}." | ImportPanel.tsx:200-202 | when > 5 cards |
| LEARN-IMP-10 | input | label "Deck name", placeholder "Deck name" | ImportPanel.tsx:209-216 | maxLength 200 |
| LEARN-IMP-11 | button | `Save {n} cards` / `Saving {done} of {total}...` | ImportPanel.tsx:218-227 | toasts `Saved {n} cards to "{name}"`, "Could not save every card. Check the deck and try again."; saves in chunks of 300 |

## /app/learn · AI deck generator (AiDeckGenerator, inside Decks tab collapsible)

| ID | Type | Visible label or heading | Source file:line | Notes |
|---|---|---|---|---|
| LEARN-AIDK-01 | section | eyebrow "Make a deck with AI" | components/learn/AiDeckGenerator.tsx:138 | |
| LEARN-AIDK-02 | section | "Say what to study and how many cards you want. The AI uses the book library first, then the web." | AiDeckGenerator.tsx:139-141 | |
| LEARN-AIDK-03 | input | label "What to study", textarea, placeholder "For example: CFA Level 1 Volume 1 topics" | AiDeckGenerator.tsx:145-153 | disabled while busy |
| LEARN-AIDK-04 | section | BookPicker (see Book picker section) | AiDeckGenerator.tsx:156 | rendered only when `useLocalShelf()` returns books (local site only; renders nothing on live site) |
| LEARN-AIDK-05 | input | label "Number of cards" (number, default 20, min 1) | AiDeckGenerator.tsx:160-170 | |
| LEARN-AIDK-06 | input | label "Deck name", placeholder "Named after your request if left blank" | AiDeckGenerator.tsx:173-181 | |
| LEARN-AIDK-07 | section | "Large decks are made 25 cards at a time and take about a minute per batch. Keep this page open." | AiDeckGenerator.tsx:185-187 | when count > 100 |
| LEARN-AIDK-08 | button | "Make cards" / "Making cards" (RefreshCw spinning while busy) | AiDeckGenerator.tsx:191-194 | |
| LEARN-AIDK-09 | button | "Stop after this batch" | AiDeckGenerator.tsx:197 | busy only |
| LEARN-AIDK-10 | metric | `{n} of {target} cards` (aria-live polite) | AiDeckGenerator.tsx:201-203 | |
| LEARN-AIDK-11 | chart | progress bar (gold fill, width = made/target, aria-hidden) | AiDeckGenerator.tsx:206-210 | busy only |
| LEARN-AIDK-12 | section | error line (generic "The AI could not make the cards. Try again." / "The deck could not be saved. Try again." / `Saved {n} of {m} cards. Press Save again to send the rest.`) and note `The AI made {n} cards before it ran out of new ones for this request.` | AiDeckGenerator.tsx:79,82,125-126,212-213 | |
| LEARN-AIDK-13 | section | heading "Preview" | AiDeckGenerator.tsx:218 | when cards exist |
| LEARN-AIDK-14 | button | `Save {n} cards as a deck` / `Saving {a} of {b}` / `Save the other {n} cards` | AiDeckGenerator.tsx:219-225 | |
| LEARN-AIDK-15 | deck | preview `<ol>`: `{i}. {front}`, back, tags joined ", " | AiDeckGenerator.tsx:227-251 | |
| LEARN-AIDK-16 | button | aria-label `Remove card {i}`, title "Remove this card" (X) | AiDeckGenerator.tsx:240-241 | hidden while busy, saving or partial |

## /app/learn · Book picker (BookPicker, shared with AiChat)

| ID | Type | Visible label or heading | Source file:line | Notes |
|---|---|---|---|---|
| LEARN-BOOK-01 | input | label "Book on this computer (optional)" (compact: "Book"); placeholder "Type to search your Books folder"; aria-label "Book for the AI to read" | components/learn/BookPicker.tsx:61,69,70 | combobox with `<datalist id={useId()}>` of book names (`.pdf` stripped); renders only on local site with a Books shelf |
| LEARN-BOOK-02 | button | "Clear book" | BookPicker.tsx:88 | only when a book is chosen |
| LEARN-BOOK-03 | input | label "Pages or chapter (optional)", placeholder "For example: Chapter 1, or pages 1-40" | BookPicker.tsx:93,100 | maxLength 60; only `withPages` and a book chosen |

## /app/learn · Study tab (StudyTab: setup, session, done)

| ID | Type | Visible label or heading | Source file:line | Notes |
|---|---|---|---|---|
| LEARN-STUDY-01 | section | empty state "Make or import a deck in the Decks tab first." (GraduationCap) | components/learn/StudyTab.tsx:109 | decks.length==0 |
| LEARN-STUDY-02 | input | select, label "Deck": "All decks" + one option per deck | StudyTab.tsx:117-134 | choice stored in localStorage `ifed.learn.studyDeck` via StudyDeckChoice.ts:7; a deleted remembered deck falls back to All |
| LEARN-STUDY-03 | metric | `{n} card is \| cards are due now.` (n gold, `+` if capped) | StudyTab.tsx:137-146 | blank until loaded |
| LEARN-STUDY-04 | toggle | fieldset legend "How many cards this session" with two radios (`name="study-count"`) | StudyTab.tsx:149-181 | |
| LEARN-STUDY-05 | toggle | radio "All due" | StudyTab.tsx:159 | |
| LEARN-STUDY-06 | toggle | radio "This many:" + number input `aria-label="Number of cards"` (default 20, min 1, focusing it selects this radio) | StudyTab.tsx:169-180 | |
| LEARN-STUDY-07 | button | "Start studying" / "Loading..." (GraduationCap) | StudyTab.tsx:191 | disabled when starting, due 0, or invalid number; toasts "Nothing is due right now.", "Could not load the cards" |
| LEARN-STUDY-08 | section | counter `{n} left · {n} done` (`+` after left while more pages remain) | StudyTab.tsx:351-353 | |
| LEARN-STUDY-09 | button | "End session" | StudyTab.tsx:359 | |
| LEARN-STUDY-10 | deck | card panel: eyebrow "Review" or "New card"; front text | StudyTab.tsx:364-365 | |
| LEARN-STUDY-11 | button | "Show answer" | StudyTab.tsx:390 | keyboard: Space or Enter reveals (window keydown, ignored in input/textarea/contenteditable) |
| LEARN-STUDY-12 | deck | revealed back text under `divider-gold` | StudyTab.tsx:367-369 | |
| LEARN-STUDY-13 | button | "Ask AI about this card" | StudyTab.tsx:382 | calls `openAi({mode:"chat", title:"Ask AI", draft:"Explain this flashcard to me in more depth.\n\nFront: ...\n\nBack: ..."})` (global AI panel, other agent) |
| LEARN-STUDY-14 | button | rating buttons "Again", "Hard", "Good", "Easy" each with interval sub-label (`formatWait`) | StudyTab.tsx:394-410, lib/learnSchedule.ts:9-14 | keyboard 1 to 4; colors loss/neutral/gold/gain; 4-up grid at sm |
| LEARN-STUDY-15 | section | "Previous card: {Back in ... .}" | StudyTab.tsx:415 | `describeDue`: "Back in under a minute." / `Back in {wait}.` / `Back in {wait} ({Ddd, Mmm d}).` |
| LEARN-STUDY-16 | section | loading "Loading the next cards..." | StudyTab.tsx:323 | |
| LEARN-STUDY-17 | section | fetch failure "The next cards could not be loaded." + buttons "Try again", "End session"; toast "Could not load more cards" | StudyTab.tsx:308-318,243 | |
| LEARN-STUDY-18 | section | done state h2 "Session done" | StudyTab.tsx:333 | |
| LEARN-STUDY-19 | metric | `You rated {n} card(s): {a} Again · {b} Hard · {c} Good · {d} Easy.` | StudyTab.tsx:334-337 | |
| LEARN-STUDY-20 | section | "Last card: {Back in ...}" | StudyTab.tsx:338 | |
| LEARN-STUDY-21 | button | "Study more" (RotateCcw) | StudyTab.tsx:340 | |
| LEARN-STUDY-22 | section | toast "Could not save that rating. Try again." | StudyTab.tsx:263 | |

## /app/learn · Tests tab (TestsTab list)

| ID | Type | Visible label or heading | Source file:line | Notes |
|---|---|---|---|---|
| LEARN-TEST-01 | section | TestBuilder (see next section) | components/learn/TestsTab.tsx:22 | |
| LEARN-TEST-02 | section | heading "Your tests" | TestsTab.tsx:25 | class `label` |
| LEARN-TEST-03 | section | "Loading" / "No tests yet. Make one above." | TestsTab.tsx:27,29 | |
| LEARN-TEST-04 | deck | test row: title button | TestsTab.tsx:35 | opens TestRunner |
| LEARN-TEST-05 | metric | `{mc} multiple choice · {short} short answer · {locale date}` + ` · last score {formatScore}` | TestsTab.tsx:37-38 | last score only after an attempt |
| LEARN-TEST-06 | button | "Open" | TestsTab.tsx:42 | |
| LEARN-TEST-07 | button | aria-label `Delete {title}`, title="Delete" (Trash2) | TestsTab.tsx:65-66 | first click shows confirm |
| LEARN-TEST-08 | button | confirm "Delete test and attempts" and "Keep" | TestsTab.tsx:54,57 | |

## /app/learn · Test builder (TestBuilder)

| ID | Type | Visible label or heading | Source file:line | Notes |
|---|---|---|---|---|
| LEARN-TBLD-01 | section | eyebrow "New test" | components/learn/TestBuilder.tsx:160 | |
| LEARN-TBLD-02 | section | "Type what to be tested on, or pick one of your decks. The AI writes the questions." | TestBuilder.tsx:161-163 | |
| LEARN-TBLD-03 | toggle | radiogroup `aria-label="Test source"`: "From a request", "From a deck" | TestBuilder.tsx:166-187 | role=radio buttons, aria-checked |
| LEARN-TBLD-04 | input | deck select (label "Deck"; first option "Choose a deck") | TestBuilder.tsx:191-205 | source=deck only |
| LEARN-TBLD-05 | section | hints "You have no decks yet.", "This deck has no cards.", "The test uses the first 400 cards of this deck." | TestBuilder.tsx:206-212 | conditional |
| LEARN-TBLD-06 | input | textarea, label "What to be tested on" (request) or "Focus (optional)" (deck); placeholder "For example: bond duration and convexity" / "For example: only the formulas" | TestBuilder.tsx:217-225 | |
| LEARN-TBLD-07 | section | BookPicker (`withPages`) | TestBuilder.tsx:228 | local site only |
| LEARN-TBLD-08 | toggle | checkbox "Socratic questions" + "The questions ask you to predict, explain why, find the flaw in a claim, or apply an idea to a new case." | TestBuilder.tsx:229-245 | local site only (needs shelf); sends `style:"socratic"` to `/local/learn/quiz` |
| LEARN-TBLD-09 | input | number "Multiple choice" (default 10, min 0) | TestBuilder.tsx:249-250 | |
| LEARN-TBLD-10 | input | number "Short answer" (default 3, min 0) | TestBuilder.tsx:253-254 | |
| LEARN-TBLD-11 | input | "Test name", placeholder "Named for you if left blank" | TestBuilder.tsx:257-258 | |
| LEARN-TBLD-12 | section | validation "Ask for at least one question." (text-loss) | TestBuilder.tsx:261 | |
| LEARN-TBLD-13 | button | "Make test" / "Writing questions" / "Saving" | TestBuilder.tsx:264-267 | |
| LEARN-TBLD-14 | button | `Save what was made ({n} questions)` (Save icon) | TestBuilder.tsx:269-271 | after a failed save |
| LEARN-TBLD-15 | button | "Stop and keep what is made" | TestBuilder.tsx:275 | busy only |
| LEARN-TBLD-16 | metric | `{n} of {target} questions` (aria-live) | TestBuilder.tsx:279-281 | |
| LEARN-TBLD-17 | chart | progress bar (gold, aria-hidden) | TestBuilder.tsx:284-288 | |
| LEARN-TBLD-18 | section | error line: "The AI could not write the test. Try again." / `The test could not be saved[ ({n} of {m} parts saved)]. Your questions are kept here.` | TestBuilder.tsx:136,93-95,289 | multi-part titles `{title} (part {i} of {n})` |

## /app/learn · Test runner (TestRunner)

| ID | Type | Visible label or heading | Source file:line | Notes |
|---|---|---|---|---|
| LEARN-RUN-01 | section | loading "Loading the test" | components/learn/TestRunner.tsx:339 | |
| LEARN-RUN-02 | section | "This test is no longer available." + button "Back to tests" | TestRunner.tsx:343-346 | |
| LEARN-RUN-03 | button | "Back to tests" (ArrowLeft) | TestRunner.tsx:410 | |
| LEARN-RUN-04 | section | h2 `{test.title}`; subtitle `{test.prompt}` | TestRunner.tsx:413-414 | |
| LEARN-RUN-05 | section | group heading "Multiple choice" with numbered `<ol>` | TestRunner.tsx:419 | |
| LEARN-RUN-06 | question-set | MC card: `{n}. {prompt}`; radiogroup `aria-label="Question {n} choices"`; choices as `role=radio` buttons with letters A to F | TestRunner.tsx:109-140 | check mark aria-label "Correct answer", X aria-label "Your choice"; colors gain/loss when revealed |
| LEARN-RUN-07 | button | "Check" (disabled until a choice) and "Show answer" | TestRunner.tsx:149,152 | |
| LEARN-RUN-08 | section | result line "Correct." / `Not quite. The answer is {L}.` / `The answer is {L}.`; explanation text | TestRunner.tsx:158-160 | |
| LEARN-RUN-09 | section | group heading "Short answer" | TestRunner.tsx:430 | |
| LEARN-RUN-10 | question-set | short card: `{n}. {prompt}`; textarea placeholder "Your answer", aria-label `Your answer to question {n}` | TestRunner.tsx:219-229 | |
| LEARN-RUN-11 | button | "Show model answer" | TestRunner.tsx:232 | |
| LEARN-RUN-12 | section | "Model answer" label + text | TestRunner.tsx:237-238 | |
| LEARN-RUN-13 | toggle | "Grade yourself" radiogroup `aria-label="Grade your answer to question {n}"`: "I got it right", "Partly right", "I got it wrong" | TestRunner.tsx:84-88,241-258 | |
| LEARN-RUN-14 | button | "Ask the AI to grade" / "Ask the AI to grade again" / "The AI is grading" | TestRunner.tsx:264 | after a self grade |
| LEARN-RUN-15 | section | AI grade box `AI grade: {Right\|Partly right\|Wrong}` + feedback; error fallback "The AI could not grade this answer. Try again." | TestRunner.tsx:210,266-271 | |
| LEARN-RUN-16 | metric | `So far: {formatScore}` + ` · {n} not answered or graded yet` | TestRunner.tsx:462-465 | |
| LEARN-RUN-17 | section | "A short answer counts the AI grade when you asked for one, otherwise your own grade." | TestRunner.tsx:466-468 | |
| LEARN-RUN-18 | button | "Finish and save score" / "Saving" | TestRunner.tsx:469-471 | error fallback "The attempt could not be saved. Try again." |
| LEARN-RUN-19 | metric | `Your score: {formatScore}` (gold) | TestRunner.tsx:442-444 | after finish |
| LEARN-RUN-20 | button | "Review my wrong answers with AI" | TestRunner.tsx:452 | only if score < total; calls `openAi({mode:"chat", title:"Ask AI", draft: wrongAnswersPrompt(...), book?})` |
| LEARN-RUN-21 | button | "Take it again" | TestRunner.tsx:456 | clears draft, scrolls top |
| LEARN-RUN-22 | section | "Tutor review" heading + "The tutor reads your results, summarizes what you know and where the gaps are, and offers more questions on the weak areas." + embedded AiChat (`h-[36rem]` panel, `tutorSeed`) | TestRunner.tsx:477-487 | only when result and debrief and local shelf; this is the Socratic tutor debrief; AiChat inventoried under Global AI surfaces |
| LEARN-RUN-23 | section | "Past attempts" heading; "Loading"; "No attempts yet." | TestRunner.tsx:490-494 | |
| LEARN-RUN-24 | table | attempts list (not a `<table>`): locale date-time \| optional "Review wrong answers" link-button \| `{formatScore}` | TestRunner.tsx:497-511 | review button only when score < total |

Draft behaviour (must keep working): answers autosave to Convex `learnDrafts` 800 ms after change (`DRAFT_DELAY_MS`, TestRunner.tsx:32) and restore on reload.

## /app/learn · Ask AI tab (ChatList sidebar)

| ID | Type | Visible label or heading | Source file:line | Notes |
|---|---|---|---|---|
| LEARN-CHAT-01 | button | "New chat" (Plus) | components/learn/ChatList.tsx:51 | |
| LEARN-CHAT-02 | input | search, placeholder "Search chats", aria-label "Search chats" | ChatList.tsx:57-59 | 250 ms debounce |
| LEARN-CHAT-03 | section | `<nav aria-label="Saved chats">` | ChatList.tsx:65 | |
| LEARN-CHAT-04 | section | states: "Sign in to save your chats." / "Loading chats" / "No chat title matches." / "Your chats appear here after the first question." | ChatList.tsx:67,69,72 | |
| LEARN-CHAT-05 | section | date group labels "Today", "Yesterday", "Previous 7 days", "Previous 30 days", "Older" | lib/chatHistory.ts:53-60, ChatList.tsx:77 | uppercase tracking small caps |
| LEARN-CHAT-06 | button | chat row: title (truncate), `title={c.title}`, `aria-current="page"` when selected | ChatList.tsx:110-122 | |
| LEARN-CHAT-07 | button | aria-label `Rename {title}` (Pencil) | ChatList.tsx:127 | revealed on `group-hover` / `group-focus-within` (hidden by default) |
| LEARN-CHAT-08 | button | aria-label `Delete {title}` (Trash2) | ChatList.tsx:135 | same hover reveal |
| LEARN-CHAT-09 | input | rename input aria-label "Chat title" + save button aria-label "Save title" | ChatList.tsx:91,94 | Enter saves, Escape cancels |
| LEARN-CHAT-10 | section | delete confirm "Delete this chat?" + "Delete" + button aria-label "Cancel" | ChatList.tsx:100-104 | |

# Simulator (/app/simulator) and Global AI surfaces

Root: `C:\Users\Zaki_Mir\Downloads\files\frontend\src` (paths below are relative to it). Read-only pass, uncommitted files included. Line numbers are from the files as read.

Mount map
- Route `/app/simulator` -> `pages/SimulatorPage.tsx` (App.tsx:142, import App.tsx:17). Sidebar nav link "Stock Simulator" AppShell.tsx:45.
- `AppShell.tsx`: NotebookPanel :231 (inside ErrorBoundary compact), AiPanel :233, SourcePanel :235 (ErrorBoundary compact), SelectionExplainButton :237. Header toggles: AI chat button :190-199, Notebook button :202-214.
- AiChat is also mounted outside the panel: `pages/LearnPage.tsx:146` (active, companion, persist) and `components/learn/TestRunner.tsx:484` (active companion tutorSeed).
- Markdown mounted in: simulator LessonsReader, AiPanel, AiChat, individual/DefinitionPanel:366,381, individual/EventsSection:241, onboarding/GuideContent:14, onboarding/HelpBadge:147, PrinciplesBlock:76, QualitativeBlock:298, RelationshipMapPanel:212.
- AI panel opened by `openAi(` in: learn/StudyTab, learn/TestRunner, MetricTrendQuestion, SelectionExplainButton, lib/useAskAi.ts (store: lib/aiPanelStore.ts).

Shared chrome used by these surfaces (outside scope, listed so it is not lost): `.panel`, `.panel-soft`, `.btn-gold`, `.btn-outline`, `.btn-ghost`, `.field`, `.eyebrow`, `.label` classes (index.css); `SectionHeader`; `PageTourButton` ("Show me this page", components/onboarding/PageTourButton.tsx:15); sonner `toast`.


## /app/simulator · Page shell and tabs

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| SIM-PAGE-01 | section | SectionHeader: eyebrow "Practice", title "Stock Simulator", subtitle "Manage a virtual global portfolio with real prices, learn the index-fund and portfolio-management principles behind it, and run your holdings through the questions every stage of this software asks." | pages/SimulatorPage.tsx:49-54 | |
| SIM-PAGE-02 | button | "Show me this page" (PageTourButton tourId="simulator") | pages/SimulatorPage.tsx:53 | Starts SIMULATOR_TOUR (lib/tours/pageTours.ts:346). Tour id "page-simulator" version 1 |
| SIM-PAGE-03 | tab | "Portfolio" (LayoutDashboard icon) | SimulatorPage.tsx:15,57-78 | `role="tab"`, `aria-selected`, parent `role="tablist"`. Default tab |
| SIM-PAGE-04 | tab | "Lessons" (BookOpen icon) | SimulatorPage.tsx:16 | same |
| SIM-PAGE-05 | tab | "Investor's Questions" (ListChecks icon) | SimulatorPage.tsx:17 | same |
| SIM-PAGE-06 | toggle | Active tab persistence | SimulatorPage.tsx:12,20-28,38-46 | localStorage `ifed.sim.tab` = portfolio / lessons / questions; try/catch guarded |

## /app/simulator · Portfolio dashboard (components/simulator/PortfolioDashboard.tsx)

Data: Convex `api.simulator.getPortfolio/getPositions/getTrades({limit:15})/getNavHistory`, mutations `recordNavSnapshot`, `resetPortfolio`; `fetchFxRates`, `fetchQuotes` (lib/api.ts); math in lib/simulator.ts (STARTING_CASH = 100_000).

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| SIM-DASH-01 | section | Offline banner: "The price API is offline, so trading is paused. Start the FastAPI backend on port 8000 to trade. Your holdings and lessons still work." | PortfolioDashboard.tsx:137-142 | Only when `useApiHealth().status === "offline"`. `.panel-soft border-loss/30` |
| SIM-DASH-02 | metric | KPI "Portfolio value" = formatUsd(NAV); sub "{+x.xx%} all time" (gain/loss colored) | :146-152, Kpi :241-263 | accent border-gold/30 |
| SIM-DASH-03 | metric | KPI "Cash"; sub "Buying power" | :153 | |
| SIM-DASH-04 | metric | KPI "Holdings"; sub "{n} position(s)" (singular/plural) | :154-158 | |
| SIM-DASH-05 | metric | KPI "Unrealized P&L" signed USD, gain/loss colored; sub "Versus cost basis" | :159-164 | |
| SIM-DASH-06 | button | "Trade" (Plus icon) | :169-177 | `data-tour="sim-trade"` (tour step "trade"). Disabled+opacity-50 when backend offline. Opens ticket with side buy |
| SIM-DASH-07 | button | "Refresh prices" (RefreshCw) | :178-181 | Disabled when offline. Bumps refreshKey (refetch FX+quotes, NAV snapshot) |
| SIM-DASH-08 | tooltip | "Some holdings could not be priced and show at cost." | :182-184 | Only when `valuation.hasUnpriced` |
| SIM-DASH-09 | button | "Reset account" (RotateCcw) then confirm row | :185-201 | Confirm state: text "Reset to $100,000?" + buttons "Yes, reset" (btn-outline) and "Cancel" (btn-ghost). Success toast "Portfolio reset to {usd}"; error toast err.message or "Reset failed" |
| SIM-DASH-10 | section | Loading state "Loading your portfolio…" | :205-206 | `.panel p-10 text-center` while queries undefined |
| SIM-DASH-11 | section | Empty state (EmptyState :265-289): Wallet icon, h3 "You have {usd} to practice with", body "Buy a broad index fund as your core, then test individual names and sectors against it. Nothing here is real money, so try the ideas you would not risk live." | :207-208 | Only when loaded and zero positions |
| SIM-DASH-12 | button | "Place your first trade" | :278-281 | Disabled when offline |
| SIM-DASH-13 | tooltip | Footnote "Open a trade and choose Browse funds for a catalog of 150+ verified index funds: the 11 sectors and their leveraged versions, stock indices, emerging markets, commodities, currencies, and bonds. Or search any stock, US or international." ("Browse funds" in a span) | :282-286 | Catalog actually has 157 funds (SIM-FUND-05) |
| SIM-DASH-14 | table | Holdings table, heading "Holdings" (TrendingUp icon). Columns: Ticker, Shares, Last, Value, Weight, P&L, (blank action column) | :291-357 | Shown when positions exist. Ticker cell: ticker + non-USD currency code suffix. Last = formatLocalPrice or "n/a" (unpriced). Weight = `{x.xxx}%` of NAV. P&L = signed USD + signed % beneath, or "n/a". `overflow-x-auto` wrapper |
| SIM-DASH-15 | button | Row "Sell" (per holding) | :345-347 | Opens ticket prefilled ticker + side sell |
| SIM-DASH-16 | chart | Allocation donut (AllocationCard :359-420), heading "Allocation". Recharts PieChart: dataKey valueUsd, nameKey label, innerRadius 48, outerRadius 80, paddingAngle 2, no animation. Series = each holding + "Cash" slice (value>0 only) | :359-420 | Colors SLICE_COLORS `#c9a84c #d9b85c #7fb87c #6f9fce #b98fcf #c87672 #a98e3a`, Cash `rgba(255,255,255,0.18)`. Tooltip dark `#15161a`, gold border; formatter [usd, name] |
| SIM-DASH-17 | table | Allocation legend list: swatch + label + weight `{x.xxx}%` per slice | :400-415 | |
| SIM-DASH-18 | section | Allocation empty text "No holdings yet." | :364-366 | |
| SIM-DASH-19 | chart | Line chart "Portfolio value over time" (EquityCurve :422-463). One series `nav` (stroke #c9a84c, 1.8, no dots). X axis dataKey `t` = "Mon D" date, minTickGap 32; Y axis width 64, domain auto, ticks `$Nk`; CartesianGrid dashed "2 4" horizontal only; Tooltip formatter [usd, "Value"] | :428-460 | Requires >= 2 snapshots |
| SIM-DASH-20 | section | Equity curve empty: "The equity curve builds as you trade and revisit. Come back after a few sessions to see it grow." | :430-433 | |
| SIM-DASH-21 | table | "Recent trades" list (RecentTrades :465-497): per row side badge (buy green / sell red, uppercase), ticker (mono gold), "{shares} @ {usd}", date "Mon D" | :465-497 | Whole card hidden when 0 trades. Up to 15 |

## /app/simulator · Trade ticket (components/simulator/TradeTicket.tsx)

Modal rendered by PortfolioDashboard :222-234 (returns null when closed). Convex `api.simulator.executeTrade`; `fetchQuote`, `searchTickers`; `fundByTicker`.

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| SIM-TRADE-01 | section | Dialog: eyebrow "Paper trade", h2 "Trade ticket" | TradeTicket.tsx:194-211 | `role="dialog"` `aria-modal="true"` `aria-label="Trade ticket"` `data-tour="sim-trade-ticket"`. Fixed overlay z-50, class `animate-fade-up` |
| SIM-TRADE-02 | button | Backdrop close | :195 | `aria-label="Close"` full-screen button |
| SIM-TRADE-03 | button | X close icon | :208 | `aria-label="Close"` |
| SIM-TRADE-04 | toggle | Side toggle "buy" / "sell" (capitalized via CSS, icons ArrowDownToLine / ArrowUpFromLine) | :214-232 | Buy active = green ghost, Sell active = red ghost |
| SIM-TRADE-05 | tab | Picker mode "Search any symbol" / "Browse funds" | :237-252 | Only while no ticker chosen |
| SIM-TRADE-06 | input | Search box, placeholder "Search a symbol or company (e.g. VOO, TSM, 2330.TW)" | :257-263 | autoFocus, class `field`; debounce 220 ms; dropdown list of hits (ticker mono gold + name) |
| SIM-TRADE-07 | tooltip | "International local-exchange tickers use a suffix, e.g. 2330.TW (Taiwan), 7203.T (Tokyo), 005930.KS (Korea)." | :279-282 | |
| SIM-TRADE-08 | section | FundBrowser embedded when mode = browse | :285 | See SIM-FUND |
| SIM-TRADE-09 | section | Selected ticker card: ticker (display font), LeverageBadge, spinner while loading, fund name | :289-302 | |
| SIM-TRADE-10 | button | "Change" | :299-301 | Clears selection |
| SIM-TRADE-11 | tooltip | Leverage warning: "{Inverse\|Leveraged} daily fund. It targets {leverage} the index for a single day and decays over longer holds. See Lesson 3 before holding it." | :304-310 | Only when fund.leverage non-empty; amber text |
| SIM-TRADE-12 | metric | Stat "Last price" | :314 | local currency formatted |
| SIM-TRADE-13 | metric | Stat "In USD" (value "n/a" if currency USD) | :315-318 | |
| SIM-TRADE-14 | metric | Stat "Shares held" (sell) / "Buying power" (buy) | :319-321 | |
| SIM-TRADE-15 | metric | Stat "Day" = `{x.xxx}%` or "n/a" | :322-325 | |
| SIM-TRADE-16 | section | Error: "No live quote for {ticker} on Yahoo Finance." | :329-331 | quote.kind not_found |
| SIM-TRADE-17 | section | Error: "Could not reach the price API. Is the backend running on port 8000?" | :332-336 | quote.kind error |
| SIM-TRADE-18 | input | Label "Shares" + number input (min 0, step any, placeholder "0") | :343-355 | Only when quote ok |
| SIM-TRADE-19 | button | "Max" | :356-358 | sell: all held; buy: floor(cash / price) |
| SIM-TRADE-20 | metric | "Estimated cost" (buy) / "Estimated proceeds" (sell) = usd or "n/a" | :361-364 | |
| SIM-TRADE-21 | section | Validation: "Order exceeds your buying power of {usd}." / "You only hold {n} shares." / "You do not hold any {ticker} to sell." | :366-374 | |
| SIM-TRADE-22 | button | Submit "Buy {TICKER}" / "Sell {TICKER}" (spinner while submitting) | :376-390 | btn-gold when buy, btn-outline when sell; disabled unless canSubmit. Toasts: "Bought\|Sold {shares} {ticker} at {usd}" / err.message / "Trade failed" |
| SIM-TRADE-23 | tooltip | "Fills use the latest cached price (up to 15 min old). Practice money only." | :391-393 | |
| SIM-TRADE-24 | tooltip | LeverageBadge `title` (see SIM-FUND-03) | FundBrowser.tsx:21 | |

## /app/simulator · Fund browser (components/simulator/FundBrowser.tsx)

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| SIM-FUND-01 | input | Filter box, placeholder "Filter funds (e.g. gold, treasury, TECL)" | FundBrowser.tsx:58-63 | Case-insensitive match on ticker or name; while filtering all groups with hits are open and chevrons hidden |
| SIM-FUND-02 | section | Category accordions: header button = group `label` + fund count (mono) + ChevronDown; open body shows `blurb` and fund rows | :66-104 | First group open by default. 12 groups, see SIM-FUND-05 |
| SIM-FUND-03 | tooltip | LeverageBadge pill (value e.g. "3x", "-2x"); `title="Inverse (bear) daily fund"` or `title="Leveraged daily fund"` | :11-26 | red for inverse, gold for leveraged; exported, also used by TradeTicket |
| SIM-FUND-04 | button | Fund row: ticker (mono gold, w-16), name (truncate), LeverageBadge | :89-97 | Calls onPick(ticker) |
| SIM-FUND-05 | definition-set | Fund catalog `FUND_GROUPS` in lib/fundCatalog.ts:27 (exports FUND_GROUPS, ALL_FUNDS :272, fundByTicker :276; types FundCategory, FundLeverage "" / 2x / 3x / -2x / -3x). 12 groups, 157 funds. Group label (line) and fund count: US stock indices (30) 13; Leveraged index daily (50) 12; International & emerging (69) 18; Leveraged international daily (94) 9; The 11 sectors & key industries (110) 16; Leveraged sectors daily (133) 30; Bonds (170) 11; Leveraged bonds daily (188) 2; Commodities (197) 16; Leveraged commodities daily (220) 11; Currencies (238) 11; Factor & dividend (256) 8 | lib/fundCatalog.ts | Owner copy; text not copied. Counts by order of `funds: [` blocks |
| SIM-FUND-06 | section | Empty filter: `No funds match "{filter}".` | :105-107 | |

## /app/simulator · Lessons (components/simulator/LessonsReader.tsx)

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| SIM-LESS-01 | section | Lesson rail `<nav data-tour="sim-lessons">`; one card button per lesson: number "01".."05", read check icon, title, summary | LessonsReader.tsx:43-69 | Active card gold border/title. Tour step "lessons" has no target; the data attribute is unused by the tour today |
| SIM-LESS-02 | section | Lesson body `<article>`: BookOpen icon + eyebrow "Lesson {NN}", h2 title, summary paragraph, `<Markdown content={body}>` | :72-79 | |
| SIM-LESS-03 | tooltip | Footer "Highlight any sentence and choose Explain using AI for a sourced, plain-language explanation." | :80-82 | Relies on SelectionExplainButton working inside `<main>` |
| SIM-LESS-04 | toggle | Read tracking: after 1.5 s open, calls `api.simulator.setProgress({kind:"lesson", key:id, state:"read"})`; check icon on rail | :25-34, :60 | Convex table simProgress |
| SIM-LESS-05 | section | Empty "No lessons available." | :36-38 | |
| SIM-LESS-06 | definition-set | `LESSONS` (lib/simulatorContent.ts:49): 5 lessons. META titles + summaries in `META` (:24-47); bodies in `content/simulator/01-why-index-funds.md`, `02-diversification-and-allocation.md`, `03-sector-tilts-and-leveraged-etfs.md`, `04-global-investing-and-conflict.md`, `05-when-to-buy-and-sell.md` (glob, eager, ?raw). Id "NN-slug" is the Convex progress key | lib/simulatorContent.ts | Owner copy. A file without a META entry is dropped; `lessonById` export :60. TradeTicket text refers to "Lesson 3" |

## /app/simulator · Investor's Questions (components/simulator/InvestorQuestions.tsx)

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| SIM-IQ-01 | section | Intro panel "These are the exact questions this software asks at each stage of the analysis workflow, surfaced here unchanged. Treat them as a standing checklist while you manage the simulated portfolio. Tick the ones you have genuinely thought through for your current holdings. Highlight any question and choose Explain using AI for a sourced answer." | InvestorQuestions.tsx:53-60 | Verbatim |
| SIM-IQ-02 | section | Six stage accordions (section + header button): eyebrow "Stage" + label "Final Review", "Individual Stock", "Economic", "Sector", "Industry", "Comparative" (this order); right side "{done}/{total}" counter + chevron | :13-20, 62-83 | First three open by default (DEFAULT_OPEN :22). The "credit" SectionKey is not shown |
| SIM-IQ-03 | section | Group headings (h4, gold, leading rule) = each group `title` | :87-92 | |
| SIM-IQ-04 | question-set | Checkbox rows: text of each question with "{company}" replaced by "the company"; checked = struck through | :94-117 | `<label>` wraps `<input type="checkbox">` (accent-gold). Convex `api.simulator.getProgress({kind:"question"})`, `setProgress({kind:"question", key:id, state:"checked" or ""})` |
| SIM-IQ-05 | question-set | Source deck `QUALITATIVE_QUESTIONS` (lib/questions.ts:37); exact counts from a runtime import: final_review 2 groups / 9 questions, individual 39 / 232, economic 29 / 220, sector 7 / 31, industry 8 / 38, comparative 4 / 16 (credit 4 / 30 is not shown here) | lib/questions.ts | Owner copy; same ids as the stage pages, so ticks are per question id |


## Global AI · Header toggles (AppShell entry points)

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| AI-HDR-01 | toggle | Chat button (MessageSquare icon) | components/AppShell.tsx:190-199 | `aria-label="Toggle AI chat"` `title="Ask AI"` `aria-pressed={chatOpen}`; calls toggleChat |
| NOTE-HDR-01 | toggle | Notebook button (NotebookPen icon) | AppShell.tsx:202-214 | `aria-label="Toggle notebook"` `title="Notebook"` `aria-pressed` `data-tour="notebook-toggle"` (welcomeTour.ts:35). Open state persisted `ifed.notebook.open` |

## Global AI · AiPanel (components/AiPanel.tsx)

`<aside data-ai-panel aria-label="AI assistant" aria-hidden inert>`; slides from right on mobile, sticky column on lg+; width 480 or 760 (expanded).

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| AI-PANEL-01 | button | Mobile scrim | AiPanel.tsx:382-388 | `aria-label="Close AI panel"`, only when open, `lg:hidden` |
| AI-PANEL-02 | section | Header: Sparkles icon, h3 = `req.title` or "AI" | :413-417 | |
| AI-PANEL-03 | metric | Mode tag text "Explain" / "Chat" / "Answer" | :418-420 | |
| AI-PANEL-04 | toggle | Model switch "Opus" / "Haiku" | :421-441 | `role="group" aria-label="AI model"`, buttons `aria-pressed`, `title` "Opus 5.5: deeper answers" / "Haiku 5.5: faster answers". localStorage `ifed.ai.model` (lib/aiModelStore.ts:8) |
| AI-PANEL-05 | button | History icon (chat mode only) | :442-453 | `aria-label`/`title` "Previous chats" / "Back to the chat"; `aria-pressed` |
| AI-PANEL-06 | button | MessageSquare icon (open and not chat) | :454-466 | `aria-label="Open the chat"` `title="Open the chat"` |
| AI-PANEL-07 | button | Expand / collapse (sm+ only) | :467-476 | `aria-label` "Expand panel"/"Collapse panel", `title` "Widen the panel for long answers"/"Narrow the panel", `aria-pressed` |
| AI-PANEL-08 | button | Close X | :477-479 | `aria-label="Close"`; Escape also closes (window keydown :357-364) |
| AI-PANEL-09 | section | Saved chat list (chat mode + History toggled): `<ChatList>` | :482-486 | See AI-CLIST |
| AI-PANEL-10 | section | `<AiChat active={isChat && !showChats} persist=...>` always mounted | :487-490 | See AI-CHAT. localStorage `ifed.panel.chat` (PANEL_CHAT_KEY :68) holds last chat id, validated /^[a-z0-9]{20,40}$/ |
| AI-PANEL-11 | section | Loading state "Explaining from the vault…" (explain) / "Researching the vault and web…" (answer) / `CONNECT_AI.gathering` ("Gathering the figures") while gathering data | :493-502 | Spinner RefreshCw |
| AI-PANEL-12 | section | Error state: `{errorMsg}` + button "Retry" | :504-515 | |
| AI-PANEL-13 | metric | Saved line "Saved · {locale date time}" (Save icon) | :519-526 | Only when answer came from cache |
| AI-PANEL-14 | section | Verification strip + detail (see AI-VERIFY) | :527-543 | Only when `VITE_AI_VERIFY=on` |
| AI-PANEL-15 | section | Answer body `<Markdown>` (original vs revised via toggle) | :541 | |
| AI-PANEL-16 | button | "Copy to my answer" then "Copied to your answer" | :546-555 | Only when `req.onCopy` provided; copies with source tags stripped |
| AI-PANEL-17 | button | "Regenerate", `title="Run a fresh answer and replace the saved one"` | :556-565 | Only answer mode with cache keys |
| AI-PANEL-18 | toggle | Answer persistence: Convex `aiAnswers.getAiAnswer`, `saveAiAnswer`, `saveVerification` | :110-112 | Not DOM |

## Global AI · ChatList (components/learn/ChatList.tsx, rendered by AiPanel and LearnPage)

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| AI-CLIST-01 | button | "New chat" (Plus) | ChatList.tsx:58-60 | |
| AI-CLIST-02 | input | Search, placeholder "Search chats" | :61-69 | `aria-label="Search chats"`; 250 ms debounce |
| AI-CLIST-03 | section | `<nav aria-label="Saved chats">` with date-group labels (uppercase) from groupChats | :72 on | |
| AI-CLIST-04 | section | States: "Sign in to save your chats." / "Loading chats" / "No chat title matches." / "Your chats appear here after the first question." | :74-81 | |
| AI-CLIST-05 | button | Chat row (MessageSquare, title) | :99-112 | `aria-current="page"` when selected; `title={chat title}` |
| AI-CLIST-06 | button | Rename pencil / Delete trash (hover or focus-within) | :114-131 | `aria-label="Rename {title}"`, `"Delete {title}"` |
| AI-CLIST-07 | input | Rename input | :88-96 | `aria-label="Chat title"`; Enter saves, Escape cancels; save check button `aria-label="Save title"` |
| AI-CLIST-08 | section | Delete confirm: "Delete this chat?" + "Delete" + cancel X (`aria-label="Cancel"`) | :104-108 | |

## Global AI · AiChat (components/AiChat.tsx)

Props: `active`, `companion` (Learn page), `tutorSeed`, `persist`. Hidden via `hidden` class when not active (stays mounted so the conversation survives).

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| AI-CHAT-01 | section | Message log `role="log" aria-live="polite"` | AiChat.tsx:524 | |
| AI-CHAT-02 | section | "Opening the chat…" (spinner) | :525-530 | switching saved chats |
| AI-CHAT-03 | section | Empty-state intros (6 variants): tutor "Tutor mode. Name a topic (for example "tutor me on WACC"). The tutor first asks a few questions, one at a time, to find your level, then teaches by questions and tracks each subskill from 0 to 5. Type "show progress" at any time, or "just tell me" for a direct answer."; companion+shelf "Your study companion. Ask about anything you are learning. The AI looks in your books, the library and the web, and checks its arithmetic. Type @ to point it at a specific book. Switch to Haiku for a quick conversation."; companion no shelf "Your study companion. Ask about anything you are learning; the AI uses the library and the web. Switch to Haiku for a quick conversation."; book chosen "Ask anything about {book}. The AI reads the book on this computer before it answers."; shelf "Ask anything about the app or the page you are on. Type @ to bring in a book from your Books folder; the AI then reads it before it answers."; default "Ask anything about the app or the page you are on. The answer uses the figures on this page and your last three questions." | :532-546 | Shown when no messages |
| AI-CHAT-04 | section | User bubble (label or question), right aligned gold | :550-552 | |
| AI-CHAT-05 | section | Loading line: "Reading {bookName}…" or "Researching the vault and web…" | :554-559 | |
| AI-CHAT-06 | section | Error line `{error}` + button "Edit and resend" (or "Send again" for labelled test results) | :561-572 | |
| AI-CHAT-07 | section | Answer rendered with `<Markdown>` | :576 | Source tag chips render |
| AI-CHAT-08 | button | "Copy" then "Copied", `title="Copy the answer"` | :579-582 | Only with `persist` |
| AI-CHAT-09 | button | "Retry", `title="Ask the same question again for a new answer"` | :585-593 | Last message only, persist only |
| AI-CHAT-10 | button | "Edit question", `title="Change the question and send it again"` | :594-604 | Last message, not for labelled |
| AI-CHAT-11 | toggle | ModeSwitch "Ask" / "Tutor" | :97-118, :626 | `role="group" aria-label="Chat mode"`, `aria-pressed`; titles "Ask: answers your question directly" / "Tutor: teaches you by asking questions, one at a time, and tracks your level". Only companion + local shelf + no tutorSeed |
| AI-CHAT-12 | toggle | ModelSwitch "Opus 5.5" / "Haiku 5.5" | :120-138, :625 | `role="group" aria-label="AI model"`, titles "Opus 5.5: deeper answers" / "Haiku 5.5: faster answers, for a quick conversation". Only companion. Same `ifed.ai.model` |
| AI-CHAT-13 | input | BookPicker (local site only; see AI-BOOK) | :629-637 | |
| AI-CHAT-14 | tooltip | Rate limit text `budgetWaitMessage(seconds)`: "You have asked the limit of {N} questions a minute. The next one is allowed in {s} seconds." | :638; lib/askBudget.ts:22 | When not using books and seconds > 0 |
| AI-CHAT-15 | section | @-mention list `role="listbox" aria-label="Books"`; options `role="option" aria-selected`, `title={book name}` | :639-661 | Keys: ArrowUp/Down move, Enter or Tab pick, Escape close |
| AI-CHAT-16 | input | Textarea `aria-label="Your question"`, rows 2. Placeholder: tutor "Your answer, or a topic to learn (type @ to reference a book)"; shelf "Ask a question (type @ to reference a book)"; else "Ask a question" | :663-678 | Enter sends, Shift+Enter newline, IME composing ignored |
| AI-CHAT-17 | button | Send (Send icon) | :679-687 | `aria-label="Send"` `title="Send (Enter)"` `type=submit` |
| AI-CHAT-18 | button | "Show the answer" (tutor mode, has messages) | :692-701 | sends "Show me the answer to this question." |
| AI-CHAT-19 | button | "New chat" (Plus icon with persist, Trash2 otherwise) | :702-709 | |
| AI-CHAT-20 | toggle | Persistence: Convex `learnChats.getChat/createChat/addMessage/finishMessage/deleteMessage/setChatMode` | :143-148 | Not DOM |
| AI-CHAT-21 | link | exported `mentionLabel(b)` | :32 | helper for @-mentions (lib/localBooks.test.ts area) |

## Global AI · BookPicker (components/learn/BookPicker.tsx; local site only, renders nothing otherwise)

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| AI-BOOK-01 | input | Label "Book" (compact) / "Book on this computer (optional)"; input placeholder "Type to search your Books folder", `aria-label="Book for the AI to read"`, `<datalist>` of books | BookPicker.tsx:57-85 | |
| AI-BOOK-02 | button | "Clear book" | :86-99 | When a book is chosen |
| AI-BOOK-03 | input | "Pages or chapter (optional)", placeholder "For example: Chapter 1, or pages 1-40" | :100-112 | Only `withPages` (not used by AiChat) |

## Global AI · SelectionExplainButton (components/SelectionExplainButton.tsx)

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| AI-SEL-01 | button | "Explain using AI" (Sparkles) floating above selected text | SelectionExplainButton.tsx:87-111 | `fixed z-[60]`, positioned by selection rect; opens panel `mode:"explain", title:"Explanation"`. Shown for selections 3 to 2000 chars inside `<main>`; hidden when selection is inside `input, textarea, [contenteditable='true'], [data-ai-panel], [data-notebook], button`. Hides on scroll/resize. Listens mouseup + keyup on document |
| AI-SEL-02 | tooltip | Page copy that tells the reader to use it: LessonsReader footer, InvestorQuestions intro, welcomeTour step "tools" | SIM-LESS-03, SIM-IQ-01, lib/tours/welcomeTour.ts:~28 | Label text must stay "Explain using AI" |

## Global AI · SourceLink and SourcePanel

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| AI-SRC-01 | link | Inline source chip for a tag `[S:abc]`: BookOpen icon + book name + pages text; renders nothing for unknown tags and on the live site | components/SourceLink.tsx:9-36 | `title="{book}, {chapter}[, {pages}]. Open the passage in the book."`; max width 16rem; click calls openSource(tag) |
| AI-SRC-02 | section | SourcePanel `<aside aria-label="Source in the book">`, left side, 34rem, z-60; returns null when no tag open | components/SourcePanel.tsx:64-117 | Local site only. Mounted AppShell.tsx:235 |
| AI-SRC-03 | section | Header: eyebrow "Source", h3 book, chapter line, mono page line ("Page N (chapter pages A to B)", "Page N", "Chapter page(s) ..."); while loading h3 "Opening the book…" | :69-82, pageLine :16-25 | |
| AI-SRC-04 | button | Close X | :83-85 | `aria-label="Close the source"`; Escape closes (:51-58) |
| AI-SRC-05 | section | Loading "Finding the page…"; error text (or "Source lookup failed.") | :89-94, :41 | |
| AI-SRC-06 | section | Chapter text with `<mark>` highlight on the passage (scrolled to center); fallback mark of `detail.passage` | :96-113 | `<mark>` is the scroll anchor (markRef) |

## Global AI · AiVerification (components/AiVerification.tsx)

Everything below renders only when `VITE_AI_VERIFY === "on"` (const AI_VERIFY_UI :22). Off by default.

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| AI-VERIFY-01 | metric | Strip: ShieldCheck + "Figures checked" + " · {ok} of {total} match" + " · {n} to review" | AiVerification.tsx:90-128 | Hidden if total 0 and nothing to review and not revised |
| AI-VERIFY-02 | metric | "Revised · {n} figure(s) corrected against the app's own data" | :130-137 | When revised |
| AI-VERIFY-03 | button | "Show original" / "Show revised" (Undo2) | :138-148 | `aria-pressed` |
| AI-VERIFY-04 | section | Detail accordion button "{n} figure(s) to review" or "Figures to review" | :179-206 | `aria-expanded`; collapsed by default; rendered below answer |
| AI-VERIFY-05 | table | Detail rows (flex columns, mono): flagged "Stated {text} · Page data {value} or Page data not found · {via/label/unlabelled}"; arithmetic "Stated {n} or Stated not read · Recomputed {n} or Recomputed not available · stated derivation"; transcription "Written {…} · Calculator {n} or Calculator not available · {label/expression/calculated figure}" | :210-245 | |
| AI-VERIFY-06 | tooltip | "Each figure above is quoted exactly as the answer wrote it, so your browser's find will locate it in the text." | :247-250 | |

## Global AI · Markdown renderer (components/Markdown.tsx + lib/markdown.ts)

Wrapper `<div class="economic-doc max-w-[72ch]">` (:363). Parser `parseMarkdown` and `parseInline` in lib/markdown.ts; tests lib/markdown.test.ts, components/Markdown.test.ts, lib/sourceLinks.test.ts.

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| AI-MD-01 | section | Heading level 1 renders `<h3>` display, level 2 `<h4>` gold with leading rule span, level 3+ `<h5>` | Markdown.tsx:271-292 | |
| AI-MD-02 | section | Paragraph `<p>` | :293-301 | A paragraph that is a single `code` span containing "=" or "√" becomes a block equation (AI-MD-08) |
| AI-MD-03 | section | Lists: `ul` (disc, gold markers), `ol` (keeps real start number via `start`) | :302-321 | |
| AI-MD-04 | table | GFM pipe table: thead + tbody, header cells gold, zebra rows, `overflow-x-auto` wrapper, `whitespace-pre-wrap` cells; inline markup inside cells | :322-354 | |
| AI-MD-05 | section | Horizontal rule `<hr>` (`---`, `***`, `___`) | :355-356 | |
| AI-MD-06 | section | Display LaTeX (`$$ .. $$` or `\[ .. \]`, up to 200 lines) via KaTeX, `<div data-equation>` | :46-53, :269-270 | `trust:false`, maxSize 20, maxExpand 1000; source over 5000 chars shows as `<code>`; imports `katex/dist/katex.min.css` |
| AI-MD-07 | section | Inline LaTeX `\( .. \)` via KaTeX in `<span>` | :55-60 | |
| AI-MD-08 | section | Plain-text block equation (single code span with = or √): `<div data-equation>`; "÷" becomes stacked fraction `<span data-eq-frac>`, "√(...)" becomes radical `<span data-eq-radical>`, "×" operator glyph, spaced + − ± split, "=" gold separators | :96-257 | Splits on "−" (U+2212), load-bearing |
| AI-MD-09 | section | Inline: `**bold**` `<strong>`, `*italic*` `<em>`, `` `code` `` `<code>` gold on tint; nested content re-parsed (math and source tags work inside emphasis) | :63-94 | |
| AI-MD-10 | link | Inline source tag `[S:abc]` (1 to 7 lowercase letters) renders `<SourceLink>` chip | :70; lib/markdown.ts parseInline regex | `SOURCE_TAG_RE` lib/sourceLinks.ts:10 |
| AI-MD-11 | tooltip | NOT supported (must keep behaving as today): links, images, blockquotes, fenced code, nested lists | AiVerification.tsx:18-20 comment | |

## Global AI · Notebook (components/notebook/*)

Mounted AppShell.tsx:231 always (inert when closed). Convex `api.notes.*` (listNotes, createNote, getNote, updateNote, renameNote, deleteNote, generateUploadUrl, registerImage, getImageBase64).

| ID | Type | Visible label | Source | Notes |
|---|---|---|---|---|
| NOTE-PANEL-01 | button | Mobile scrim | notebook/NotebookPanel.tsx:30-36 | `aria-label="Close notebook"`, `lg:hidden` |
| NOTE-PANEL-02 | section | `<aside aria-label="Notebook" inert class="notebook-panel ...">`; mobile fixed 420 px slide-in, lg+ sticky 400 px column animating width | :37-51 | className `notebook-panel` is a CSS hook (index.css:252-261). z-50 mobile, lg:z-auto |
| NOTE-PANEL-03 | section | Header "Notebook" + NotebookPen icon | :53-57 | |
| NOTE-PANEL-04 | button | Close X | :58-65 | `aria-label="Close notebook"` |
| NOTE-PANEL-05 | toggle | View switch: list vs editor by activeNoteId; localStorage `ifed.notebook.activeNoteId` (notebookStorage.ts:5) | :19-26, 68-72 | NoteEditor keyed by id |
| NOTE-STORE-01 | toggle | localStorage `ifed.notebook.open` ("1"/"0") | notebookStorage.ts:4, AppShell.tsx:60,73 | |
| NOTE-LIST-01 | section | Label "Notes" (`.label`) | notebook/NoteList.tsx:35 | |
| NOTE-LIST-02 | button | "New note" (Plus) | :36-44 | Disabled while creating; toast "Could not create note" on failure |
| NOTE-LIST-03 | section | Loading skeleton: 3 pulsing `h-12 panel-soft` blocks (`aria-hidden`) | :47-53 | |
| NOTE-LIST-04 | section | Empty: icon, "No notes yet", button "Create your first note" | :55-69 | |
| NOTE-LIST-05 | button | Note row: title (truncate) + relative time ("just now", "{m}m ago", "{h}h ago", "{d}d ago", else "Mon D, YYYY") | :159-170, relativeTime :201 | |
| NOTE-LIST-06 | button | Rename pencil | :172-183 | `title`/`aria-label` "Rename note"; visible on hover/focus-within |
| NOTE-LIST-07 | button | Delete trash, 2-step | :184-195 | `title` "Delete note" then "Click again to delete"; `aria-label` "Delete note" then "Confirm delete"; armed shows "Sure?" for 3000 ms; toasts "Note deleted" / "Could not delete note" |
| NOTE-LIST-08 | input | Inline rename input, placeholder "Note title" | :134-153 | `aria-label="Rename note"`; Enter commits, Escape cancels, blur commits; blank becomes "Untitled"; toast "Could not rename note" |
| NOTE-ED-01 | button | Back chevron | notebook/NoteEditor.tsx:137-145 | `aria-label`/`title` "Back to notes" |
| NOTE-ED-02 | input | Title input, placeholder "Untitled" | :146-152 | `aria-label="Note title"`; autosave rename after 800 ms; flush on unmount |
| NOTE-ED-03 | metric | Save badge: "Saving" (spinner) / "Saved" (check) / "Save failed"; hidden when idle | :153, SaveBadge :184-203 | Saved badge clears after 1500 ms (useDebouncedSave.ts:11) |
| NOTE-ED-04 | button | Export (FileDown) | :154-166 | `aria-label`/`title` "Export as PDF"; toasts "Generating PDF…", "PDF downloaded", error message or "PDF export failed" |
| NOTE-ED-05 | section | Editor surface `<EditorContent>` with class `tiptap-editor notebook-editor min-h-[280px]`; placeholder "Write a note, paste images right in…" | :39-49, :171-173; extensions.ts:31 | CSS hooks index.css:178-261 incl. `ul[data-type="taskList"]`, `.is-editor-empty`, `ProseMirror-selectednode` |
| NOTE-ED-06 | metric | Footer "Last saved {locale datetime}" | :175-179 | |
| NOTE-ED-07 | section | Loading spinner (CircleDashed) while note undefined/null | :126-132 | null calls onBack() |
| NOTE-ED-08 | toggle | Autosave: 800 ms debounce, 1.5 s "saved" badge, content over 900,000 chars refuses with toast "Note too large to save, remove some content" | useDebouncedSave.ts:10-13,35-39 | Flushes on unmount |
| NOTE-IMG-01 | input | Paste/drop images: PNG, JPEG, GIF, WebP, max 5 MB. Toasts "Only PNG, JPEG, GIF, or WebP images can be added", "Image is larger than 5MB, resize it and try again", "Uploading image…", "Image added", "Upload failed ({status})", "Editor closed", "Image upload failed" | useImageUpload.ts:9-66 | Image node carries `data-storage-id` (extensions.ts:11-23) |
| NOTE-TB-01 | section | Toolbar container `.panel-soft` flex wrap | notebook/NoteToolbar.tsx:48 | |
| NOTE-TB-02 | tab | Dropdown "Block type" (trigger shows "Text" or "H1/H2/H3"): options "Paragraph", "Heading 1", "Heading 2", "Heading 3" | :49-72 | See NOTE-DD |
| NOTE-TB-03 | button | "Bold" | :74-79 | each ToolbarButton has `title` and `aria-label` = label; active state gold |
| NOTE-TB-04 | button | "Italic" | :80-85 | |
| NOTE-TB-05 | button | "Bullet list" | :89-94 | |
| NOTE-TB-06 | button | "Ordered list" | :95-100 | |
| NOTE-TB-07 | button | "Task list" | :101-106 | |
| NOTE-TB-08 | button | "Quote" | :107-112 | |
| NOTE-TB-09 | tab | Dropdown "Font family" (trigger text = active label or "Font"): options Default, DM Sans, Playfair Display, JetBrains Mono, Georgia, System (each shown in its own face) | :116-139; extensions.ts:49-56 | |
| NOTE-TB-10 | tab | Dropdown "Font size" (trigger = px number or "Aa"): options Default, 12, 14, 16, 18, 20, 24 | :141-157; extensions.ts:58-66 | |
| NOTE-TB-11 | button | "Undo" / "Redo" | :161-172 | disabled (opacity-30, pointer-events none) when unavailable |
| NOTE-TB-12 | section | Three vertical Dividers between groups | :87,114,159,204-206 | |
| NOTE-DD-01 | tab | ToolbarDropdown trigger: `title` and `aria-label` = dropdown title, `aria-expanded`, chevron | notebook/ToolbarDropdown.tsx:26-36 | |
| NOTE-DD-02 | button | Click-catcher `aria-label="Close"` (fixed inset-0 z-20) and option menu (`.panel`, z-30, max-h-64, widths w-36/w-48/w-28) with Check icon on active option | :38-64 | |
| NOTE-PDF-01 | section | PDF export (exportNotePdf.ts): offscreen `div.pdf-export-root` (794 px, white, A4 portrait, 36 pt margins, JPEG 0.92) with `h1.pdf-export-title`; file name `{sanitized title or "note"}.pdf` | exportNotePdf.ts:17-82 | Lazy imports jspdf + html2canvas. Hooks index.css:340-433. Images inlined via `data-storage-id` |
| NOTE-EXT-01 | definition-set | Tiptap extensions: StarterKit (headings 1-3, link openOnClick false), Placeholder, TaskList, TaskItem (nested), TextStyle, FontFamily, FontSize, NotebookImage (non-inline, no base64) | extensions.ts:25-41 | Editor content stored as JSON in Convex `notes.content` |



## Selectors that must survive

### Industry and Comparative

data-tour attributes (tour code: `lib/tours/pageTours.ts`; resolved by `components/tour/TourOverlay.tsx:57` and `components/tour/useTargetRect.ts:22` via `document.querySelector`):

| Selector | Defined | Referenced |
|---|---|---|
| `[data-tour="picker-list"]` | pages/IndustryPicker.tsx:119 | pageTours.ts:406 (PICKER_TOUR step "list", onMissing center) |
| `[data-tour="picker-scorecard"]` | pages/IndustryPicker.tsx:103 (sector picker only) | pageTours.ts:388,396 (onMissing skip, so the industry pickers skip these steps by design) |
| `[data-tour="industry-scorecard"]` | pages/IndustryDetail.tsx:373 | pageTours.ts:217,225 (INDUSTRY_TOUR; step "define" opens def 306 into the DefinitionPanel) |
| `[data-tour="comparative-scorecard"]` | pages/IndustryDetail.tsx:431 | pageTours.ts:248,256 (COMPARATIVE_TOUR; step "define" opens def 205) |
| `[data-tour="ai-explain"]` | components/QualitativeBlock.tsx:130 (every deck on these pages) | pageTours.ts:96 (economic), :337 (report) |
| `[data-tour="group-score"]` | components/GroupScorePanel.tsx:53 | no tour step today; keep |
| `[data-tour="industry-lifecycle"]` | components/industry/LifecyclePanel.tsx:58 | no tour step today; keep |
| `[data-tour="strategic-group-map"]` | components/industry/StrategicGroupMap.tsx:144 | no tour step today; keep |
| `[data-tour="share-return-curve"]` | components/industry/ShareReturnCurve.tsx:134 | no tour step today; keep |
| `[data-tour="value-system"]` | components/industry/ValueSystemSection.tsx:233 | no tour step today; keep |
| `[data-tour="industry-evolution"]` | components/industry/EvolutionDashboard.tsx:79 | no tour step today; keep |
| `[data-tour="industry-environment"]` | components/industry/EnvironmentDecks.tsx:93 | no tour step today; keep |

Tour registry: `lib/tours/index.ts:21-26` (`PageTourId` includes "picker", "industry", "comparative"), `:58-74` `pathToTourId` maps `/app/industry`, `/app/comparative` and their detail routes. `PageTourButton` renders nothing for an unregistered id.

DOM ids (label `htmlFor`, `aria-controls`, `aria-labelledby`, SVG references):

| id | Defined | Referenced |
|---|---|---|
| `industry-search` | IndustryPicker.tsx:126 (`${kind}-search`) | label :120 |
| `sector-{slug}` | IndustryPicker.tsx:201,230 | `aria-controls` :207 |
| `groupmap-axis-x`, `groupmap-axis-y` | groupmap/AxisSelector.tsx:34,52 | labels :30,:48 |
| `groupmap-five-year-arrowhead` | groupmap/FiveYearArrows.tsx:9,54 | `markerEnd` :31 |
| `miniChartFill` | evolution/MiniChart.tsx:99 | `fill="url(#miniChartFill)"` :109 (six charts share one id; works today, keep it unique per page or unchanged) |
| `env-deck-{slug}` | EnvironmentDecks.tsx:34,58 | `aria-controls` :40 |
| `qual-{section}-{slug}` | QualitativeBlock.tsx:171,200 | `aria-controls` :177 |
| `{questionId}` on each textarea | QuestionField.tsx:136 | label `htmlFor` :94 |
| `peer-ranking-{slug}` | PeerRankingTable.tsx:183,305 | `aria-controls` :282 |
| `{useId}-developed` | PeerRankingTable.tsx:187,225 | `aria-labelledby` :232 |
| `relmap-{ticker}` | RelationshipMapPanel.tsx:131 | `aria-labelledby` :130 |
| `ask-map-{ticker}` | RelationshipMapPanel.tsx:358 | label :354 |
| `toc-heading-N` (auto) | PageTOC.tsx:61-63 stamps it on every visible h1/h2 in `<main>` | PageTOC.tsx:107,144,154 |

URL state that must keep working: `?force=` (FiveForcesSection.tsx:113-130), `?gx=`/`?gy=` (StrategicGroupMap.tsx:55-68), `?ticker=` highlight (IndustryDetail.tsx:165).

localStorage keys:

| Key | Defined | Used |
|---|---|---|
| `ifed.principles.open.{industry\|comparative}` | PrinciplesBlock.tsx:29 | :30-44 |
| `ifed.qual.open.{section}[.{suffix}]` | QualitativeBlock.tsx:68 | :74-119. Suffixes in this scope: `industry.connect`, `industry.define`, `industry.integrity`, `industry.forces-{id}`, `industry.forces-synthesis`, `industry.groupmap`, `industry.sharereturn`, `industry.valuesystem`, `industry.evolution`, `industry.env-{slug}`, `industry` (bottom bank), `comparative.connect`, `comparative.h2h-before`, `comparative.h2h-after`, `comparative` (bottom bank), and the DefinitionPanel question decks |
| `ifed.toc.open` | PageTOC.tsx:12 | :16-30 |
| `ifed.tour.{tourId}.done` | lib/tourStorage.ts:9 | :14-35 (page-picker v2, page-industry v1, page-comparative v1) |

Convex answer ids written by controls (not DOM, but a restyle must not drop the control that writes them): `ind.forces.{entry\|rivalry\|substitutes\|buyers\|suppliers}.rating`, `ind.forces.{...}.future_rating`, `ind.forces.barrier.entry`, `ind.forces.barrier.exit`, `ind.forces.substitutes.pick`, `ind.chain.supplier`, `ind.chain.buyer` (also read by the company page's connect deck).

Classes used as hooks: `.shimmer` (Skeletons, keyframes in `src/index.css`), `.animate-fade-up`; the design classes `.panel`, `.panel-soft`, `.eyebrow`, `.label`, `.field`, `.textarea`, `.btn-ghost`, `.btn-outline` are styling only (no JS or test reads them). No vitest test renders any component in this scope: the related tests are lib-only (`industryDecksB*.test.ts`, `industryForcesCopy.conformance.test.ts`, `industryStructure.test.ts`, `peerRanking.test.ts`, `relationshipMap.test.ts`, `valueChain.test.ts`, `sectorMetrics.test.ts`, `connectQuestions*.test.ts`, `copyHygiene.test.ts`) and pin the copy modules, not the DOM. `frontend/scripts` and `../scripts` reference nothing in this scope.

### Learn

localStorage keys (no sessionStorage, no cookies in scope):

| Key | Defined | Referenced |
|---|---|---|
| `ifed.learn.tab` | pages/LearnPage.tsx:69 | LearnPage.tsx:73,85 |
| `ifed.learn.chat` | pages/LearnPage.tsx:14 | LearnPage.tsx:18,94,96 (shared meaning with sidebar chat key in AiPanel.tsx:67, different key, other agent) |
| `ifed.learn.studyDeck` | components/learn/StudyDeckChoice.ts:7 | StudyDeckChoice.ts:11,12,20; callers DecksTab.tsx:39, StudyTab.tsx:61,123 |

ARIA and role hooks (also the only automation-style hooks; there are no `id=` or `data-*` attributes in scope; `data-tour` has zero hits in Learn files):
- `role=tablist aria-label="Learn sections"`, `role=tab` + `aria-selected`, `role=tabpanel` (LearnPage.tsx:117-135)
- `aria-label`: "Your decks" (DecksTab.tsx:130), "Rename deck", "Delete deck", "Tap again to delete the deck and its cards", "Edit card", "Delete card", "Tap again to delete", "Import cards", "Close import", "Number of cards" (StudyTab.tsx:179), `Delete {title}` (TestsTab.tsx:65), `Question {n} choices`, `Your answer to question {n}`, `Grade your answer to question {n}`, "Correct answer", "Your choice", "Test source" (TestBuilder.tsx:166), `Remove card {i}`, "Book for the AI to read", "Search chats", "Saved chats", `Rename {title}`, "Chat title", "Save title", "Cancel"
- `aria-expanded` on "Make a deck with AI" button (DecksTab.tsx:114); `aria-checked` radios (TestBuilder, TestRunner); `aria-current="page"` (ChatList.tsx:113); `aria-live="polite"` progress counters (AiDeckGenerator.tsx:201, TestBuilder.tsx:279)
- `title=` tooltips: "Delete" (TestsTab.tsx:66), "Remove this card" (AiDeckGenerator.tsx:241), chat title (ChatList.tsx:114)
- `<input name="study-count">` radios (StudyTab.tsx:154,166); `<datalist id={useId()}>` (BookPicker.tsx:72)
- Keyboard handlers: StudyTab.tsx:287-301 (Space/Enter reveal, 1 to 4 rate; skipped when focus is in input, textarea or contenteditable); DecksTab rename (Enter/Escape); ChatList rename (Enter/Escape)

CSS class hooks used here (defined in `src/index.css` / Tailwind config; a restyle that renames them must update all of Learn): `panel`, `panel-soft`, `btn-gold`, `btn-outline`, `btn-ghost`, `field`, `textarea`, `label`, `eyebrow`, `shimmer`, `divider-gold`, `font-display`, theme colors `gold`, `gain`, `loss`, `ink-800`. Shared with AiPanel/AiChat via `ChatList`, `BookPicker`.

Tests / scripts / tour referencing Learn:
- Vitest files touching Learn are lib-only and do not render components: `src/lib/learnApi.test.ts`, `learnApi.parallel.test.ts`, `learnImport.test.ts`, `learnSchedule.test.ts` (also `localAi.test.ts`). None reference DOM selectors, class names, or localStorage keys.
- No tests under any `__tests__` for `components/learn` or `LearnPage`.
- Tours: `components/onboarding/*` and `lib/tours/pageTours.ts` have no Learn step (grep of "learn" only finds unrelated copy at pageTours.ts:129,305-306 and HelpBadge.tsx:154 "Learn more").
- Scripts: `frontend/scripts` (genMetricSectorMap) and `../scripts` (rotation_backtest) do not reference Learn.
- External callers of in-scope components: `AiPanel.tsx:35,484` renders `ChatList`; `AiChat.tsx:25,171,630` uses `BookPicker`, `useLocalShelf`, `bookLabel`. Nav entry `AppShell.tsx:46` `{ to: "/app/learn", label: "Learn" }`.

### Simulator and Global AI

#### Classes used as hooks
| Hook | Defined (where applied) | Referenced |
|---|---|---|
| `.notebook-panel` | components/notebook/NotebookPanel.tsx:41 | index.css:252-261 (`.notebook-panel .tiptap-editor h1/h2/h3/p`) |
| `.tiptap-editor`, `.notebook-editor` | components/notebook/NoteEditor.tsx:44 (editorProps.attributes.class) | index.css:178-261 (headings, p, lists, blockquote, code, strong, em, a, focus, `.is-editor-empty:first-child::before`, `ul[data-type="taskList"]` + li + checkbox, `img`, `img.ProseMirror-selectednode`) |
| `.pdf-export-root`, `.pdf-export-title` | components/notebook/exportNotePdf.ts:30,32 | index.css:340-433 (h1-h3, p, ul/ol, li, blockquote, code, strong, a, img, taskList) |
| `.economic-doc` | components/Markdown.tsx:363 | grep finds no CSS rule or other reference in src; possibly dead, verify before touching |
| `.panel`, `.panel-soft`, `.btn-gold`, `.btn-outline`, `.btn-ghost`, `.field`, `.eyebrow`, `.label` | used across all files above | index.css component layer (shared app-wide) |
| `.animate-fade-up` | TradeTicket.tsx:197 | tailwind/index.css keyframes |

#### data-* attributes
| Attribute | Defined | Referenced |
|---|---|---|
| `data-ai-panel` | components/AiPanel.tsx:393 | components/SelectionExplainButton.tsx:21 (closest exclusion) |
| `data-notebook` | NOT set on any element in scope | SelectionExplainButton.tsx:21 exclusion selector (notebook text is excluded in practice because the editor is contenteditable and the panel sits outside `<main>`) |
| `data-tour="sim-trade"` | PortfolioDashboard.tsx:173 | lib/tours/pageTours.ts:360 `target: '[data-tour="sim-trade"]'` (step "trade", waitTimeout 6000, onMissing center) |
| `data-tour="sim-trade-ticket"` | TradeTicket.tsx:201 | no tour step targets it today |
| `data-tour="sim-lessons"` | LessonsReader.tsx:43 | no tour step targets it today |
| `data-tour="notebook-toggle"` | AppShell.tsx:207 | lib/tours/welcomeTour.ts:35 (step "notebook") |
| `data-tour="ai-explain"` | components/QualitativeBlock.tsx:130 (outside scope) | lib/tours/pageTours.ts:96, :337 |
| `data-equation`, `data-eq-frac`, `data-eq-radical` | components/Markdown.tsx:49,242,164,174 | none found in tests or CSS |
| `data-storage-id` (on `<img>`) | components/notebook/extensions.ts:17-19 | exportNotePdf.ts:93 |
| `data-type="taskList"` | produced by @tiptap/extension-task-list | index.css:231-243, 420-433 |

#### Roles, aria-labels, titles that scripts or tests could key on
- `role="tablist"` / `role="tab"` + `aria-selected` (SimulatorPage.tsx:57,63-64).
- `role="dialog" aria-modal aria-label="Trade ticket"` (TradeTicket.tsx:198-200); two `aria-label="Close"` buttons (:195,:208).
- `role="log" aria-live="polite"` (AiChat.tsx:524); `role="group" aria-label="Chat mode"` and `"AI model"` (AiChat.tsx:99,123; AiPanel.tsx:422); `role="listbox" aria-label="Books"` (AiChat.tsx:640); `aria-label="Your question"`, `"Send"` with `title="Send (Enter)"` (:676,682-683).
- `aria-label="AI assistant"` (AiPanel.tsx:394), `"Close AI panel"` (:384), `"Close"` (:477), `"Open the chat"`, `"Previous chats"/"Back to the chat"`, `"Expand panel"/"Collapse panel"`.
- `aria-label="Notebook"`, `"Close notebook"` (NotebookPanel.tsx:39,32,62); `"Toggle notebook"` and `"Toggle AI chat"` (AppShell.tsx:205,193).
- `aria-label="Source in the book"`, `"Close the source"` (SourcePanel.tsx:66,83).
- Notebook: "Back to notes", "Note title", "Export as PDF", "Rename note", "Delete note"/"Confirm delete", toolbar labels Bold, Italic, Bullet list, Ordered list, Task list, Quote, Undo, Redo, Block type, Font family, Font size.
- ChatList: "Search chats", "Saved chats", "Chat title", "Save title", "Cancel", `aria-current="page"`.
- BookPicker: `aria-label="Book for the AI to read"`.

#### localStorage / sessionStorage keys (all try/catch guarded; page must render without them)
| Key | Defined | Used |
|---|---|---|
| `ifed.sim.tab` | pages/SimulatorPage.tsx:12 | same file :22,:41 |
| `ifed.notebook.open` | components/notebook/notebookStorage.ts:4 | AppShell.tsx:60,73 via loadNotebookOpen/saveNotebookOpen |
| `ifed.notebook.activeNoteId` | notebookStorage.ts:5 | NotebookPanel.tsx:20,25 |
| `ifed.panel.chat` | components/AiPanel.tsx:68 | AiPanel.tsx:72,94-95 |
| `ifed.ai.model` | lib/aiModelStore.ts:8 | AiPanel, AiChat via get/setAiModel; test lib/aiModelStore.test.ts |
| `ifed.tour.*` | lib/tours (outside this scope) | completion of "page-simulator" and welcome tour |

sessionStorage: none in scope.

#### Tour code touching this scope
- `lib/tours/pageTours.ts:346-380` SIMULATOR_TOUR, steps: intro (centered, text says "100,000 pretend dollars"), trade (`[data-tour="sim-trade"]`), lessons (centered, names the "Lessons tab" and "Investor's Questions tab"). Tab labels and the "Trade" button must stay discoverable.
- `lib/tours/index.ts:27,38,63` maps pathname `/app/simulator*` to tour "simulator".
- `lib/tours/welcomeTour.ts:~28-40` says "highlight the text and choose Explain using AI" and targets `[data-tour="notebook-toggle"]`.
- `components/onboarding/*` has no other simulator or AI-panel selectors (only PageTourButton, GuideContent and HelpBadge use Markdown).

#### Tests touching this scope (vitest, `src/**/*.test.ts*`)
- `lib/markdown.test.ts`, `components/Markdown.test.ts` (parser/renderer logic; no DOM selectors found by grep), `lib/sourceLinks.test.ts` (parseInline source tags), `lib/useDebouncedSave.test.ts`, `lib/aiModelStore.test.ts`, `lib/aiApi.test.ts`, `lib/askBudget.test.ts`, `lib/chatContext.test.ts`, `lib/chatHistory.test.ts`, `lib/localBooks.test.ts`, `lib/localAi.test.ts`, `lib/sellMotive.test.ts` (imports lib/simulator).
- `lib/copyHygiene.test.ts` plus conformance tests: sweep copy strings for em dashes; new UI copy must contain none (CLAUDE.md: no U+2014 in src; U+2212 minus is load-bearing).
- No component test mounts SimulatorPage, TradeTicket, AiPanel, AiChat, or the notebook.

#### Scripts
- `frontend/scripts/genMetricSectorMap.mjs` + `.gen.test.ts` and `../scripts/rotation_backtest`: no reference to any selector, class, or storage key in this scope. `frontend/receipts`, `review-receipts`, `dump.txt`, `tmp` not inspected.

## Unresolved

- `.economic-doc` has no CSS rule or reference besides Markdown.tsx:363.
- `data-notebook` is referenced (SelectionExplainButton) but never set.
- Lesson markdown bodies (`content/simulator/*.md`) not inventoried element by element; they render through Markdown.tsx, so AI-MD-01..10 cover what they can use.
- lib/simulator.ts formatters (formatUsd, formatSignedUsd, formatSignedPct, formatShares, formatLocalPrice, gainLossClass) define number display; restyle must not alter them.
- Shared `.panel` / `.btn-*` / `.field` classes belong to the global inventory.
- Industry decks whose size depends on live data: the integrity deck (`buildIntegrityDeck`, one question per fired check) and the strategic group map deck (absent when the map has no groups). Counts above are for a normal payload.
- `QualitativeBlock`, `QuestionField`, `DefinitionPanel`, `MetricTerm`, `PrinciplesBlock` and `PanelLoadError` are shared app-wide; they are listed here as rendered on these routes and will also appear in the other inventories. Deduplicate on merge, do not drop.
- The industry page was not run in a browser for this pass (read-only, no build); conditions come from the code.
