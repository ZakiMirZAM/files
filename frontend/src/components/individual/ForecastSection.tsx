import { useMemo, useState, type ReactNode } from "react";
import type {
  ForecastRow,
  GrowthReconciliation,
  IndividualForecast,
  LocationRates,
  NextTwoYearsBlock,
  StoryChecks,
  ValuationSelection,
  WaccBuild,
} from "../../lib/types";
import { formatCurrency, formatNumber, formatPerShare } from "../../lib/format";
import { cn } from "../../lib/cn";
import { Scale, AlertTriangle } from "lucide-react";
import { DefinitionLink, MetricTerm } from "./DefinitionsBlock";
import type { DefinitionCalculation } from "../../lib/definitionPanelStore";
import type { FormulaNode } from "../../lib/formulaTree";
import {
  dcfCostOfDebtTree,
  dcfCostOfEquityTree,
  dcfRoicTree,
  dcfWaccTree,
} from "../../lib/dcfFormulas";
import { StageToggle, useActiveVariant } from "./StageToggle";
import { NextTwoYearsSection } from "./NextTwoYearsSection";
import { QualitativeBlock } from "../QualitativeBlock";
import {
  answerScope,
  buildProjectionsOpening,
  PROJECTIONS_COPY,
  PROJECTIONS_OPENING_ID,
  projectionsVisible,
} from "../../lib/projectionsDeck";
import { useSavedAnswer } from "../../lib/useSavedAnswer";
import { isStoryForecast, postStoryDcf, storyDcfKey } from "../../lib/api";
import { SLOW_ROUTE_TIMEOUT_MS, useResource } from "../../lib/useResource";
import { stageShapeLabel, storyDcfBody } from "../../lib/story";
import { setStoryMode, useStoredStory, useStoryMode, type StoryMode } from "../../lib/storyStore";
import {
  marginOfSafetyFor,
  resolveStableGrowth,
  useStableGrowthChoice,
  type StableGrowthBasis,
} from "../../lib/stableGrowthChoice";

interface ForecastSectionProps {
  forecast: IndividualForecast;
  ticker?: string;
  /** The ROUTE ticker: the key the reader's story and projections answers are stored under. Falls back to `ticker`. */
  scopeKey?: string;
  nextTwoYears?: NextTwoYearsBlock | null;
  companyName?: string;
}

/** What the view needs beyond the forecast itself. */
type ViewExtras = Pick<ForecastSectionProps, "scopeKey" | "nextTwoYears" | "companyName">;

/** Stable empty rows, so a structure with no projection years does not re-memo every render. */
const NO_ROWS: ForecastRow[] = [];

const MODES: Array<{ mode: StoryMode; label: string }> = [
  { mode: "model", label: "Model's numbers" },
  { mode: "story", label: "My story's numbers" },
];

const money = (v: number | null | undefined): string => (v == null ? "n/a" : formatCurrency(v));

/** A tile's formula tree, in the shape the definition sidebar draws (slice A3). */
function treeCalc(heading: string, tree: FormulaNode): DefinitionCalculation {
  return {
    heading: `How the ${heading} is calculated`,
    rows: [],
    result: { label: tree.name, value: tree.display },
    tree,
  };
}
const perShare = (v: number | null | undefined): string => formatPerShare(v);
const rate = (v: number | null | undefined, digits = 3): string => (v == null ? "n/a" : `${(v * 100).toFixed(digits)}%`);

/** Heat tint for a sensitivity cell relative to today's price (or intrinsic). */
function tint(value: number | null, ref: number | null): string | undefined {
  if (value == null || ref == null || ref <= 0) return undefined;
  const r = value / ref - 1;
  const mag = Math.min(Math.abs(r), 0.5) / 0.5;
  const a = (0.08 + mag * 0.34).toFixed(2);
  return r >= 0 ? `rgba(127,184,124,${a})` : `rgba(200,118,114,${a})`;
}

const STATEMENT_ROWS: Array<{ label: string; get: (r: IndividualForecast["rows"][number]) => string }> = [
  { label: "Revenue", get: (r) => formatCurrency(r.revenue) },
  { label: "Operating margin", get: (r) => `${(r.operatingMargin * 100).toFixed(3)}%` },
  { label: "EBIT", get: (r) => formatCurrency(r.ebit) },
  { label: "EBIT × (1 − tax)", get: (r) => formatCurrency(r.ebitAfterTax) },
  { label: "− Reinvestment", get: (r) => formatCurrency(r.reinvestment) },
  { label: "= FCFF", get: (r) => formatCurrency(r.fcff) },
  { label: "PV of FCFF", get: (r) => formatCurrency(r.pvFcff) },
];

/**
 * FCFF Firm Valuation, on the model's numbers by default. Once the reader has
 * turned their story into numbers, a switch reprices it on the story instead,
 * and the page shows one value per share at a time.
 */
export function ForecastSection({ forecast, ticker = "", scopeKey, nextTwoYears, companyName }: ForecastSectionProps) {
  const key = scopeKey ?? ticker;
  const extras: ViewExtras = { scopeKey, nextTwoYears, companyName };
  const stored = useStoredStory(key);
  const mode = useStoryMode(key);
  // A story reprices only a forecast the model could run, the same condition
  // the page uses to show the story deck.
  const hasStory = stored != null && forecast.applicable !== false;
  const body = hasStory && mode === "story" ? storyDcfBody(stored.conversion.rows) : null;
  // The same key StorySection uses, so one request serves both.
  const story = useResource(
    body ? storyDcfKey(key, body) : null,
    (s) => postStoryDcf(key, body!, s),
    { what: "story valuation", timeoutMs: SLOW_ROUTE_TIMEOUT_MS },
  );
  const switcher = hasStory ? <NumbersSwitch storyKey={key} mode={mode} /> : null;

  if (!body) return <ForecastView forecast={forecast} ticker={ticker} switcher={switcher} {...extras} />;
  const result = story.state === "ready" ? story.data : null;
  if (result && isStoryForecast(result)) {
    return <ForecastView forecast={result} ticker={ticker} switcher={switcher} storyChecks={result.storyChecks} {...extras} />;
  }
  // Never the model's value under the story label: until the story's own
  // value is back, the section says why it is not showing one.
  return (
    <ForecastFrame switcher={switcher}>
      <div className="panel-soft p-5">
        <p className="text-[0.95rem] leading-7 text-white/70">
          {result
            ? result.reason
            : story.state === "error"
              ? story.error
              : "Running the valuation on your story's numbers."}
        </p>
        {story.state === "error" && (
          <button type="button" className="btn-outline mt-3" onClick={story.retry}>Try again</button>
        )}
      </div>
    </ForecastFrame>
  );
}

function NumbersSwitch({ storyKey, mode }: { storyKey: string; mode: StoryMode }) {
  return (
    <div role="group" aria-label="Which numbers the valuation uses" className="mt-4 flex flex-wrap items-center gap-1.5">
      {MODES.map(({ mode: m, label }) => (
        <button
          key={m}
          type="button"
          aria-pressed={mode === m}
          onClick={() => setStoryMode(storyKey, m)}
          className={cn(
            "px-2.5 py-1 rounded-sm border text-[0.7rem] font-mono transition-colors",
            mode === m
              ? "border-gold/60 bg-gold/15 text-gold"
              : "border-white/15 text-white/60 hover:border-gold/40 hover:text-gold/80",
          )}
        >
          {label}
        </button>
      ))}
    </div>
  );
}

function ForecastFrame({ switcher, children }: { switcher?: ReactNode; children: ReactNode }) {
  return (
    <div>
      <header className="mb-5">
        <h3 className="font-display text-xl md:text-2xl font-semibold text-white">FCFF Firm Valuation</h3>
        {switcher}
      </header>
      {children}
    </div>
  );
}

function ForecastView({
  forecast: f,
  ticker,
  switcher,
  storyChecks,
  scopeKey,
  nextTwoYears,
  companyName,
}: {
  forecast: IndividualForecast;
  ticker: string;
  switcher?: ReactNode;
  storyChecks?: StoryChecks | null;
} & ViewExtras) {
  // A story sets its own stage count: no model structure, no stage lens.
  const sel = storyChecks ? null : f.valuationSelection ?? null;
  const active = useActiveVariant(ticker, sel?.stageVariants, sel?.recommendedStages);
  const company = companyName || ticker;
  const scope = answerScope(scopeKey, ticker);
  // Q1 is answered before any projection is shown, so its context carries no
  // model numbers.
  const opening = useMemo(
    () => buildProjectionsOpening({ company, dataContext: JSON.stringify({ company, ticker }) }),
    [company, ticker],
  );
  const growthSource = useSavedAnswer("individual", scope, PROJECTIONS_OPENING_ID);
  // "Show anyway" holds for the scope it was clicked on and is not persisted.
  const [shownFor, setShownFor] = useState<string | null>(null);
  const showProjections = projectionsVisible(growthSource, shownFor, scope);
  const [sgChoice, setSgChoice] = useStableGrowthChoice(ticker);
  if (f.applicable === false) {
    return (
      <ForecastFrame switcher={switcher}>
        <div className="panel-soft p-5 flex items-start gap-3">
          <AlertTriangle className="w-5 h-5 text-gold/70 shrink-0 mt-0.5" />
          <p className="text-[0.95rem] leading-7 text-white/70">
            {f.notApplicableReason ?? "FCFF/EVA is not applicable for this sector."}
          </p>
        </div>
      </ForecastFrame>
    );
  }
  const a = f.assumptions;
  // The stage toggle is a lens: when the reader picks a non-recommended
  // structure, the projection table and the valuation bridge follow it.
  const isVariantView = active != null
    && active.stageCount !== (sel?.recommendedStages ?? active.stageCount);
  // Safe cast: this section only ever receives variants from the FORECAST's
  // stageVariants, which the backend builds exclusively from the firm-side
  // engine (ForecastRow-shaped rows); dividend-track variants never reach here.
  const viewRows: ForecastRow[] = (isVariantView && active?.rows
    ? (active.rows as ForecastRow[])
    : f.rows);
  const viewYears = viewRows === f.rows
    ? f.years
    : viewRows.map((r) => f.baseYear + r.year);
  const equityAdjust = f.equityValue - f.firmValue;
  const view = isVariantView && active
    ? {
        pvExplicit: active.pvExplicit ?? null,
        pvTerminal: active.pvTerminal ?? null,
        firmValue: (active.pvExplicit ?? 0) + (active.pvTerminal ?? 0),
        equityValue: (active.pvExplicit ?? 0) + (active.pvTerminal ?? 0) + equityAdjust,
        intrinsicPerShare: active.intrinsicPerShare ?? null,
        marginOfSafety: active.marginOfSafety ?? null,
      }
    : {
        pvExplicit: f.pvExplicit,
        pvTerminal: f.pvTerminal,
        firmValue: f.firmValue,
        equityValue: f.equityValue,
        intrinsicPerShare: f.intrinsicPerShare,
        marginOfSafety: f.marginOfSafety,
      };
  const ref = f.currentPrice ?? f.intrinsicPerShare;
  // Why there is no price to compare against, when that is the case: the quote
  // is a depositary receipt's, in a currency the statements are not in, and the
  // number of ordinary shares per receipt is not on file.
  const priceRefusal =
    f.priceComparison?.applicable === false ? f.priceComparison.reason : null;
  // The stable-growth toggle is a lens on the recommended structure: the value
  // per share and margin of safety follow it, the scores do not.
  const sg = resolveStableGrowth(sel?.stableGrowthAlternatives, sgChoice);
  const sgLens = sg?.basis === "rf" && !isVariantView;
  const shownIntrinsic = sgLens ? sg.intrinsicPerShare : view.intrinsicPerShare;
  const mos = priceRefusal
    ? null
    : sgLens ? marginOfSafetyFor(sg.intrinsicPerShare, f.currentPrice) : view.marginOfSafety;
  const mosColor =
    mos == null ? "text-white/50" :
    mos >= 0.25 ? "text-gain-strong" :
    mos >= 0 ? "text-gain" :
    mos >= -0.25 ? "text-gold" :
    "text-loss-strong";
  const hasStageMeta = viewRows.length > 0 && viewRows[0].phase != null;

  // Learn slice A3: the DCF's own ROIC and WACC open their formula trees.
  const roicCalc = a.roicBuild ? treeCalc("ROIC (valuation)", dcfRoicTree(a.roicBuild, money)) : undefined;
  const waccCalc = f.waccBuild ? treeCalc("WACC (valuation)", dcfWaccTree(f.waccBuild, money)) : undefined;
  const assumptions: Array<{ k: string; v: string; calc?: DefinitionCalculation }> = [
    { k: "Horizon", v: `${a.horizonYears} yrs` },
    // revenueGrowthInitial is the growth that drives the forecast; its source
    // and the stable rate it fades to are in the Growth Used panel below.
    { k: "Growth used", v: `${rate(a.revenueGrowthInitial)} → ${rate(sgLens ? sg.stableGrowth : a.revenueGrowthTerminal)}` },
    { k: "Operating margin", v: `${rate(a.operatingMarginCurrent)} → ${rate(a.operatingMarginTarget)}` },
    ...(storyChecks
      ? [
          { k: "Sales to capital", v: a.salesToCapital == null ? "n/a" : `${a.salesToCapital.toFixed(3)}x` },
          { k: "Return on capital after growth ends", v: rate(a.stableRoic) },
        ]
      : []),
    { k: "Tax rate (effective)", v: rate(a.taxRate) },
    { k: "ROIC", v: rate(a.roic), calc: roicCalc },
    { k: "WACC", v: rate(a.wacc), calc: waccCalc },
    { k: "Net debt", v: money(a.netDebt) },
    { k: "Diluted shares", v: a.dilutedShares == null ? "n/a" : formatNumber(a.dilutedShares) },
    { k: "Exit P/FCF", v: a.exitPfcfMultiple == null ? "n/a" : `${a.exitPfcfMultiple.toFixed(3)}x` },
    { k: "Exit EV/EBITDA", v: a.evEbitdaMultiple == null ? "n/a" : `${a.evEbitdaMultiple.toFixed(3)}x` },
  ];

  return (
    <div>
      <header className="mb-6">
        <h3 className="font-display text-xl md:text-2xl font-semibold text-white">FCFF Firm Valuation</h3>
        <DefinitionLink number={71} prominent className="mt-3">How the FCFF model and WACC work</DefinitionLink>
        {switcher}
      </header>

      <div className="mb-6">
        <QualitativeBlock section="individual" scopeKey={scope} groups={opening} storageSuffix="projections-open" defaultOpen hideHeader />
      </div>

      {storyChecks && (
        <div className="panel-soft p-5 mb-6">
          <h4 className="font-display text-lg font-semibold text-white mb-2">Model Structure</h4>
          <p className="text-sm text-white/75">
            <MetricTerm metric="Number of stages" resolve={() => 883} asSpan />
            {`: ${stageShapeLabel(storyChecks.stages.used)}`}
          </p>
        </div>
      )}

      {/* Model structure: selection rationale + the stage toggle + warnings */}
      {sel && (
        <div className="panel-soft p-5 mb-6">
          <h4 className="font-display text-lg font-semibold text-white mb-3">Model Structure</h4>
          <StageToggle
            ticker={ticker}
            variants={sel.stageVariants}
            recommended={sel.recommendedStages}
          />
          {sel.rationale.length > 0 && (
            <ul className="mt-3 space-y-1.5">
              {sel.rationale.map((s) => (
                <li key={s} className="text-sm text-white/65 leading-snug">{s}</li>
              ))}
            </ul>
          )}
          {(sel.diagnostics?.length ?? 0) > 0 && (
            <div className="mt-3 space-y-1.5">
              {sel.diagnostics?.map((d) => (
                <p key={`${d.id}-${d.detail}`} className="text-xs text-gold/80 leading-snug flex gap-2">
                  <AlertTriangle className="w-3.5 h-3.5 shrink-0 mt-0.5" />
                  <span>{d.detail}</span>
                </p>
              ))}
            </div>
          )}
          <DefinitionLink number={870} className="mt-3">
            How the engine chooses a model
          </DefinitionLink>
        </div>
      )}

      {/* Assumptions */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2 mb-4">
        {assumptions.map(({ k, v, calc }) => (
          <div key={k} className="panel-soft px-3 py-2.5">
            <p className="text-sm text-white leading-snug"><MetricTerm metric={k} asSpan calculation={calc} /></p>
            <p className="font-mono text-[0.8rem] text-white/85 mt-0.5">{v}</p>
          </div>
        ))}
      </div>

      {f.growthReconciliation && (
        <GrowthUsedPanel
          gr={f.growthReconciliation}
          sel={sel}
          choice={sg?.basis ?? "min"}
          onChoice={setSgChoice}
          lensApplies={!isVariantView}
        />
      )}

      {sel?.stableReturnPolicy && <StableReturnPanel sel={sel} />}

      {f.waccBuild && <WaccBuildPanel build={f.waccBuild} location={f.locationRates ?? null} />}

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Valuation bridge */}
        <div className="lg:col-span-2 panel-soft p-5">
          <h4 className="font-display text-lg font-semibold text-white mb-4">Valuation Bridge</h4>
          <dl className="space-y-2 text-sm">
            <BridgeRow label="PV of explicit FCFF" value={money(view.pvExplicit)} />
            <BridgeRow label="+ PV of terminal value" value={money(view.pvTerminal)} />
            <BridgeRow label="= Enterprise value" value={money(view.firmValue)} strong />
            <BridgeRow label="+ Cash & investments" value={money(f.cash)} />
            <BridgeRow label="− Gross debt" value={money(f.grossDebt)} />
            <BridgeRow label="− Minority interest" value={money(f.minorityInterest)} />
            <BridgeRow label="= Equity value" value={money(view.equityValue)} strong />
            {storyChecks && storyChecks.failureProbability > 0 && (
              <BridgeRow label="Chance the story ends" value={rate(storyChecks.failureProbability)} />
            )}
            <div className="pt-1 mt-2">
              <div className="flex items-baseline justify-between">
                <span className="text-white/55 text-xs"><MetricTerm metric="Intrinsic / share" asSpan /></span>
                <span className="font-display text-2xl font-semibold text-gold">{perShare(shownIntrinsic)}</span>
              </div>
            </div>
            <BridgeRow
              label="Current price"
              value={priceRefusal ? "not applicable" : perShare(f.currentPrice)}
            />
            <div className="flex items-baseline justify-between">
              <span className="text-white/55 text-xs"><MetricTerm metric="Margin of safety" asSpan /></span>
              <span className={cn("font-mono text-base", mosColor)}>
                {mos == null
                  ? (priceRefusal ? "not applicable" : "n/a")
                  : `${mos >= 0 ? "+" : ""}${(mos * 100).toFixed(3)}%`}
              </span>
            </div>
            {priceRefusal && (
              <p className="text-xs text-white/55 leading-snug pt-1">{priceRefusal}</p>
            )}
            {sgLens && (
              <p className="text-xs text-white/55 leading-snug pt-1">
                The value per share is at the risk-free stable growth; the lines
                above it stay at the default stable growth.
              </p>
            )}
            {/* A story has one value per share, so no cross-check values. */}
            {!storyChecks && (
              <div className="pt-1 mt-3 space-y-2">
                <BridgeRow label="EV/EBITDA exit cross-check / share" value={perShare(f.evEbitdaCrossCheckPerShare)} />
                <BridgeRow label="P/FCF exit cross-check / share" value={perShare(f.exitCrossCheckPerShare)} />
                <BridgeRow label="β = 1 intrinsic / share" value={perShare(f.betaOneIntrinsicPerShare)} />
                {f.evEbitdaImpliedGrowth != null && (
                  <BridgeRow label="EV/EBITDA implied growth" value={rate(f.evEbitdaImpliedGrowth)} />
                )}
              </div>
            )}
          </dl>
        </div>

        {/* Projected statements */}
        <div className="lg:col-span-3 panel-soft p-5">
          <h4 className="font-display text-lg font-semibold text-white mb-4">Projected Statements</h4>
          {!showProjections ? (
            <div className="space-y-3">
              <p className="text-sm text-white/65 leading-relaxed">{PROJECTIONS_COPY.gate}</p>
              <button
                type="button"
                onClick={() => setShownFor(scope)}
                className="text-xs px-3 py-1.5 rounded-md border border-gold/30 text-gold/90 hover:bg-gold/10 transition-colors"
              >
                {PROJECTIONS_COPY.showAnyway}
              </button>
            </div>
          ) : viewRows.length === 0 ? (
            <p className="text-sm text-white/55 leading-relaxed">
              A single-stage model has no explicit projection years: the company
              is treated as already stable, so the whole value is the perpetuity.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="border-collapse text-sm w-full" style={{ minWidth: 520 }}>
                <thead>
                  <tr>
                    <th scope="col" className="sticky left-0 z-10 bg-ink-800 text-left px-3 py-2 border-b border-r border-gold/15 min-w-[150px]">
                      <span className="text-sm font-medium text-white">Line</span>
                    </th>
                    {viewYears.map((y) => (
                      <th key={y} scope="col" className="px-2.5 py-2 border-b border-gold/10 text-right min-w-[72px]">
                        <span className="text-[0.76rem] font-mono text-white">{y}</span>
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {hasStageMeta && (
                    <tr>
                      <th scope="row" className="sticky left-0 z-10 bg-ink-800 text-left px-3 py-1.5 border-b border-r border-white/[0.06] font-normal">
                        <span className="text-[0.8rem] text-white/75"><MetricTerm metric="Stage" asSpan /></span>
                      </th>
                      {viewRows.map((r, i) => (
                        <td key={i} className="px-2.5 py-1.5 text-right border-b border-white/[0.05] font-mono text-[0.7rem] text-white/55">
                          {r.phase === "high" ? "high" : "transition"}
                        </td>
                      ))}
                    </tr>
                  )}
                  {STATEMENT_ROWS.map((sr) => (
                    <tr key={sr.label}>
                      <th scope="row" className="sticky left-0 z-10 bg-ink-800 text-left px-3 py-1.5 border-b border-r border-white/[0.06] font-normal">
                        <span className="text-[0.8rem] text-white/75"><MetricTerm metric={sr.label} asSpan /></span>
                      </th>
                      {viewRows.map((r, i) => (
                        <td key={i} className="px-2.5 py-1.5 text-right border-b border-white/[0.05] tabular-nums font-mono text-[0.76rem] text-white/80">
                          {sr.get(r)}
                        </td>
                      ))}
                    </tr>
                  ))}
                  {hasStageMeta && viewRows[0].wacc != null && (
                    <tr>
                      <th scope="row" className="sticky left-0 z-10 bg-ink-800 text-left px-3 py-1.5 border-b border-r border-white/[0.06] font-normal">
                        <span className="text-[0.8rem] text-white/75"><MetricTerm metric="Cost of capital" asSpan /></span>
                      </th>
                      {viewRows.map((r, i) => (
                        <td key={i} className="px-2.5 py-1.5 text-right border-b border-white/[0.05] tabular-nums font-mono text-[0.76rem] text-white/70">
                          {r.wacc != null ? `${(r.wacc * 100).toFixed(2)}%` : "n/a"}
                        </td>
                      ))}
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* The next two years compare against the model's forecast, so a story view leaves them out. */}
      {showProjections && !storyChecks && nextTwoYears?.applicable && (
        <NextTwoYearsSection
          key={scope}
          data={nextTwoYears}
          scopeKey={scope}
          company={company}
          forecast={f}
          // Only a non-recommended structure overrides the block's model columns.
          variantRows={isVariantView ? ((active?.rows ?? NO_ROWS) as ForecastRow[]) : null}
        />
      )}

      {/* Sensitivity */}
      <div className="mt-6">
        <h4 className="font-display text-lg font-semibold text-white mb-3">Sensitivity · intrinsic value / share</h4>
        <div className="overflow-x-auto">
          <table className="border-collapse text-sm" style={{ minWidth: 480 }}>
            <thead>
              <tr>
                <th className="px-3 py-2 text-left border-b border-r border-gold/15">
                  <span className="text-sm font-medium text-white">WACC ＼ Growth</span>
                </th>
                {f.sensitivity.growthAxis.map((g, gi) => (
                  <th key={gi} className={cn("px-3 py-2 text-right border-b border-gold/10 min-w-[78px]", gi === 2 && "bg-gold/5")}>
                    <span className="text-[0.76rem] font-mono text-white">{(g * 100).toFixed(3)}%</span>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {f.sensitivity.matrix.map((row, wi) => (
                <tr key={wi}>
                  <th scope="row" className={cn("px-3 py-2 text-left border-b border-r border-gold/10", wi === 2 && "bg-gold/5")}>
                    <span className="text-[0.76rem] font-mono text-white">{(f.sensitivity.waccAxis[wi] * 100).toFixed(3)}%</span>
                  </th>
                  {row.map((cell, gi) => (
                    <td
                      key={gi}
                      className={cn(
                        "px-3 py-2 text-right border-b border-white/[0.05] tabular-nums font-mono text-[0.76rem]",
                        cell == null ? "text-white/20" : "text-white/85",
                        wi === 2 && gi === 2 && "ring-1 ring-inset ring-gold/50",
                      )}
                      style={{ backgroundColor: tint(cell, ref) }}
                    >
                      {cell == null ? "n/a" : `$${cell.toFixed(3)}`}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

const STABLE_RETURN_SOURCE: Record<string, string> = {
  costOfCapital: "Set at the cost of capital: new investment in the stable phase earns no excess return.",
  ownBelowCostOfCapital: "The company's own return is kept, because it is below the cost of capital.",
  costOfCapitalPlusShare: "The cost of capital plus the share of the company's excess return that is kept.",
  cappedExcess: "The cost of capital plus the share kept, held at the cap of 3 points above the cost of capital.",
  raisedToFundStableGrowth: "Raised so stable growth needs less than 90% of earnings reinvested.",
};

const capitalize = (t: string) => (t ? t.charAt(0).toUpperCase() + t.slice(1) : t);

function Tile({ k, v, hi }: { k: string; v: string; hi?: boolean }) {
  return (
    <div
      className={cn(
        "rounded-sm px-2.5 py-2 border border-gold/10 bg-white/[0.015]",
        hi && "border-gold/40 bg-gold/[0.06]",
      )}
    >
      <p className="text-sm text-white leading-snug"><MetricTerm metric={k} asSpan /></p>
      <p className="font-mono text-[0.78rem] text-white/85 mt-0.5">{v}</p>
    </div>
  );
}

const SG_OPTIONS: { key: StableGrowthBasis; label: string }[] = [
  { key: "min", label: "lower of risk-free rate and long-run economy growth" },
  { key: "rf", label: "risk-free rate" },
];

function GrowthUsedPanel({
  gr,
  sel,
  choice,
  onChoice,
  lensApplies,
}: {
  gr: GrowthReconciliation;
  sel: ValuationSelection | null;
  choice: StableGrowthBasis;
  onChoice: (c: StableGrowthBasis) => void;
  lensApplies: boolean;
}) {
  const sgBlock = gr.stableGrowth;
  const alts = sel?.stableGrowthAlternatives;
  const shownStable = choice === "rf" && alts?.rf
    ? alts.rf.stableGrowth
    : (sgBlock?.value ?? alts?.min?.stableGrowth ?? null);
  const tiles: { k: string; v: string; hi?: boolean }[] = [
    { k: "Growth used", v: rate(gr.growthUsed), hi: true },
  ];
  if (gr.organicTrend != null) tiles.push({ k: "Organic revenue trend", v: rate(gr.organicTrend) });
  if (gr.baseRate != null) tiles.push({ k: "Base rate", v: rate(gr.baseRate) });
  if (shownStable != null) tiles.push({ k: "Stable growth", v: rate(shownStable) });
  if (sgBlock?.riskFreeRate != null) tiles.push({ k: "Risk-free rate", v: rate(sgBlock.riskFreeRate) });
  if (sgBlock?.longRunNominalGrowth != null) {
    tiles.push({ k: "Long-run nominal growth", v: rate(sgBlock.longRunNominalGrowth) });
  }
  return (
    <div className="panel-soft p-4 mb-6 space-y-3">
      <h4 className="font-display text-lg font-semibold text-white">Growth Used</h4>
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2">
        {tiles.map((t) => <Tile key={t.k} {...t} />)}
      </div>
      {gr.methodUsed && (
        <p className="text-sm text-white/65 leading-snug">{capitalize(gr.methodUsed)}.</p>
      )}
      {gr.organicTrend != null && gr.baseRate != null && (
        <p className="text-xs text-white/50 leading-snug">
          The company's organic revenue trend is {rate(gr.organicTrend)} a year; the
          projection pulls it toward a {rate(gr.baseRate)} base rate, because few
          companies keep growing faster than that for long.
        </p>
      )}
      {sgBlock?.source && (
        <p className="text-xs text-white/50 leading-snug">Stable growth is set by {sgBlock.source}.</p>
      )}
      {alts?.rf && (
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-[0.7rem] text-white/50"><MetricTerm metric="Stable growth" asSpan />:</span>
          {SG_OPTIONS.map((o) => (
            <button
              key={o.key}
              type="button"
              aria-pressed={choice === o.key}
              onClick={() => onChoice(o.key)}
              className={cn(
                "px-2.5 py-1 rounded-sm border text-[0.7rem] font-mono transition-colors",
                choice === o.key
                  ? "border-gold/60 bg-gold/15 text-gold"
                  : "border-white/15 text-white/60 hover:border-gold/40 hover:text-gold/80",
              )}
            >
              {o.label}
            </button>
          ))}
        </div>
      )}
      {alts?.rf && choice === "rf" && !lensApplies && (
        <p className="text-xs text-white/55 leading-snug">
          This choice changes the value on the recommended structure only.
        </p>
      )}
      {gr.marginTargetSource && (
        <p className="text-xs text-white/50 leading-snug">
          <MetricTerm metric="Operating margin target" asSpan />: {gr.marginTargetSource}.
        </p>
      )}
      <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs">
        <DefinitionLink number={821}>How stable growth is set</DefinitionLink>
        <DefinitionLink number={823}>How the margin target is set</DefinitionLink>
      </div>
    </div>
  );
}

function StableReturnPanel({ sel }: { sel: ValuationSelection }) {
  const p = sel.stableReturnPolicy;
  if (!p) return null;
  const tiles: { k: string; v: string; hi?: boolean }[] = [
    { k: "Cost of capital (stable phase)", v: rate(p.costOfCapital) },
    { k: "Own normalized return", v: rate(p.ownNormalized) },
    { k: "Share of excess kept", v: `${(p.share * 100).toFixed(0)}%` },
    { k: "Cap (cost of capital + 3 points)", v: p.cap == null ? "none" : rate(p.cap) },
    { k: "Industry aggregate return", v: rate(p.industryAggregate) },
    { k: "Return on new capital", v: rate(sel.roicStable), hi: true },
  ];
  const source = sel.roicStableSource ? STABLE_RETURN_SOURCE[sel.roicStableSource] : undefined;
  return (
    <div className="panel-soft p-4 mb-6 space-y-3">
      <h4 className="font-display text-lg font-semibold text-white">Return on New Capital</h4>
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2">
        {tiles.map((t) => <Tile key={t.k} {...t} />)}
      </div>
      {source && <p className="text-sm text-white/65 leading-snug">{source}</p>}
      {p.shareReason && (
        <p className="text-xs text-white/50 leading-snug">
          Share kept because of the {p.shareReason}. The industry figure is a reference only.
        </p>
      )}
      <DefinitionLink number={822} className="text-xs">How the return on new capital is set</DefinitionLink>
    </div>
  );
}

function WaccBuildPanel({ build: b, location: loc }: { build: WaccBuild; location: LocationRates | null }) {
  const betaLabel = b.betaMethod && b.betaMethod.startsWith("bottom_up")
    ? "Beta (bottom-up)"
    : "Beta (measured)";
  const erpLabel = b.erpMethod === "implied_two_stage"
    ? "Equity risk premium (implied)"
    : b.erpMethod === "fixed_fallback"
      ? "Equity risk premium (anchor)"
      : "Equity risk premium";
  const tiles: { k: string; v: string; hi?: boolean; calc?: DefinitionCalculation }[] = [
    { k: betaLabel, v: b.beta == null ? "n/a" : b.beta.toFixed(3) },
    { k: "Risk-free (10Y)", v: rate(b.riskFreeRate) },
    { k: erpLabel, v: rate(b.equityRiskPremium) },
    ...(loc?.country && loc.countryRiskPremium
      ? [{ k: "Country risk premium", v: rate(loc.countryRiskPremium) }]
      : []),
    { k: "Cost of equity", v: rate(b.costOfEquity), calc: treeCalc("Cost of equity (valuation)", dcfCostOfEquityTree(b)) },
    {
      k: "Cost of debt (pre→after)",
      v: `${rate(b.costOfDebtPretax)} → ${rate(b.costOfDebtAfterTax)}`,
      calc: b.costOfDebtAfterTax == null ? undefined : treeCalc("Cost of debt (valuation)", dcfCostOfDebtTree(b)),
    },
    { k: "Interest coverage", v: b.interestCoverage == null ? "n/a" : `${b.interestCoverage.toFixed(3)}x` },
    { k: "Weights (E / D)", v: `${(b.weightEquity * 100).toFixed(3)}% / ${(b.weightDebt * 100).toFixed(3)}%` },
    { k: "WACC", v: rate(b.wacc), hi: true, calc: treeCalc("WACC (valuation)", dcfWaccTree(b, money)) },
  ];
  return (
    <div className="panel-soft p-4 mb-6">
      <h4 className="font-display text-lg font-semibold text-white mb-3 inline-flex items-center gap-2">
        <Scale className="w-4 h-4" /> Cost of Capital · true WACC
      </h4>
      {loc?.adjusted && (
        <p className="text-xs text-white/55 leading-snug mb-3">
          Rates for {loc.country ?? "this company"} in {loc.currency ?? "its reporting currency"}: the
          risk-free rate is the US Treasury yield scaled by expected inflation
          ({rate(loc.expectedInflation)} against {rate(loc.expectedInflationUS)} in the US), and the
          equity risk premium adds the country risk premium.
        </p>
      )}
      <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-2">
        {tiles.map(({ k, v, hi, calc }) => (
          <div
            key={k}
            className={cn(
              "rounded-sm px-2.5 py-2 border border-gold/10 bg-white/[0.015]",
              hi && "border-gold/40 bg-gold/[0.06]",
            )}
          >
            <p className="text-sm text-white leading-snug"><MetricTerm metric={k} asSpan calculation={calc} /></p>
            <p className="font-mono text-[0.78rem] text-white/85 mt-0.5">{v}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

function BridgeRow({ label, value, strong }: { label: string; value: string; strong?: boolean }) {
  return (
    <div className="flex items-baseline justify-between">
      <span className={cn("text-xs", strong ? "text-white/75" : "text-white/55")}>
        <MetricTerm metric={label} asSpan />
      </span>
      <span className={cn("font-mono", strong ? "text-white font-medium" : "text-white/85")}>{value}</span>
    </div>
  );
}
