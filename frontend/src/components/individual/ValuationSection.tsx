import { useMemo, useState } from "react";
import type { IndividualAnalysis, StoryForecast } from "../../lib/types";
import { formatPerShare } from "../../lib/format";
import { cn } from "../../lib/cn";
import { isStoryForecast, postStoryDcf, storyDcfKey } from "../../lib/api";
import { SLOW_ROUTE_TIMEOUT_MS, useResource } from "../../lib/useResource";
import { buildPriceDeck, storyDcfBody } from "../../lib/story";
import { useStoredStory } from "../../lib/storyStore";
import {
  TAB_LABELS,
  availableTabs,
  forecastApplies,
  formatInput,
  initialTab,
  inputRows,
  stripItems,
  stripPrice,
  valuationTabKey,
  type InputColumn,
  type InputRow,
  type StripItem,
  type StripPrice,
  type ValuationTab,
} from "../../lib/valuationStrip";
import { QualitativeBlock } from "../QualitativeBlock";
import { ErrorBoundary } from "../ErrorBoundary";
import { DefinitionLink, MetricTerm } from "./DefinitionsBlock";
import { ForecastSection } from "./ForecastSection";
import { GrowthReconciliationSection } from "./GrowthReconciliationSection";
import { StorySection } from "./StorySection";
import { ReverseDcfSection } from "./ReverseDcfSection";
import { EquityModelsSection } from "./EquityModelsSection";
import { ResidualIncomeSection } from "./ResidualIncomeSection";
import { EVAValuationSection } from "./EVAValuationSection";
import { DcfLabPanel } from "./DcfLabPanel";

interface ValuationSectionProps {
  analysis: IndividualAnalysis;
  /** The ROUTE ticker: the key every saved answer and the stored story live under. */
  ticker: string;
  companyName: string;
  dataContext?: string;
}

/** The inputs table's columns. Slice 3 adds { key: "yours", label: "Your numbers" }. */
const INPUT_COLUMNS: Array<{ key: InputColumn; label: string }> = [
  { key: "model", label: "Model" },
  { key: "story", label: "Story" },
];

function readTab(ticker: string): string | null {
  try {
    return localStorage.getItem(valuationTabKey(ticker));
  } catch {
    return null;
  }
}

/**
 * Every intrinsic valuation method in one section: the value per share of each
 * method beside the price, the main inputs of the model and the story side by
 * side, and one tab for each method. Mount with `key={ticker}`.
 */
export function ValuationSection({ analysis, ticker, companyName, dataContext }: ValuationSectionProps) {
  const forecast = analysis.forecast ?? null;
  const fcff = forecastApplies(forecast);

  // The same story resource StorySection and ForecastSection use: one key, one request.
  const stored = useStoredStory(ticker);
  const hasStory = stored != null && fcff;
  const body = hasStory ? storyDcfBody(stored.conversion.rows) : null;
  const storyRes = useResource(
    body ? storyDcfKey(ticker, body) : null,
    (s) => postStoryDcf(ticker, body!, s),
    { what: "story valuation", timeoutMs: SLOW_ROUTE_TIMEOUT_MS },
  );
  const storyResult = storyRes.state === "ready" ? storyRes.data : null;
  const story: StoryForecast | null = storyResult && isStoryForecast(storyResult) ? storyResult : null;
  const storyNote = !hasStory || story
    ? null
    : storyRes.state === "error"
      ? storyRes.error
      : storyResult && !isStoryForecast(storyResult)
        ? storyResult.reason
        : "Valuing the story";

  const sources = {
    forecast,
    hasStory,
    story,
    dividendDiscount: analysis.dividendDiscount,
    fcfeRegulatory: analysis.fcfeRegulatory,
    residualIncome: analysis.residualIncome,
  };
  const items = stripItems(sources);
  const price = stripPrice(sources);

  const tabs = availableTabs(sources);
  const [picked, setPicked] = useState<string | null>(() => readTab(ticker));
  const tab = initialTab(tabs, picked, fcff);
  const choose = (t: ValuationTab) => {
    setPicked(t);
    try {
      localStorage.setItem(valuationTabKey(ticker), t);
    } catch {
      // storage unavailable: the tab still opens for this visit
    }
  };

  const priceDeck = useMemo(() => buildPriceDeck(companyName), [companyName]);

  return (
    <section className="panel p-6 md:p-8 animate-fade-up">
      <header className="mb-6">
        <h2 className="font-display text-2xl md:text-3xl font-semibold text-white">Valuation</h2>
        <DefinitionLink number={889} prominent className="mt-3">How this works</DefinitionLink>
      </header>

      {(items.length > 0 || price.value != null) && (
        <ValueStrip items={items} price={price} storyNote={storyNote} />
      )}

      {fcff && (
        <InputsCompareTable
          rows={inputRows(forecast, story)}
          hasStory={hasStory}
          onOpenStory={() => choose("story")}
        />
      )}

      {tab && (
        <>
          <div role="tablist" aria-label="Valuation methods" className="mt-8 flex flex-wrap gap-1 border-b border-gold/10">
            {tabs.map((t) => (
              <button
                key={t}
                type="button"
                role="tab"
                aria-selected={tab === t}
                onClick={() => choose(t)}
                className={cn(
                  "px-4 py-2 text-sm -mb-px border-b-2 transition-colors",
                  tab === t ? "border-gold text-gold" : "border-transparent text-white/70 hover:text-white",
                )}
              >
                {TAB_LABELS[t]}
              </button>
            ))}
          </div>

          <div role="tabpanel" aria-label={TAB_LABELS[tab]} className="pt-6">
            <ErrorBoundary compact>
              {tab === "model" && forecast && (
                <div className="space-y-10">
                  <ForecastSection
                    forecast={forecast}
                    ticker={analysis.ticker}
                    scopeKey={ticker}
                    nextTwoYears={analysis.nextTwoYears}
                    companyName={companyName}
                  />
                  {forecast.growthReconciliation && (
                    <GrowthReconciliationSection
                      data={forecast.growthReconciliation}
                      lifecycle={forecast.lifecycle}
                    />
                  )}
                </div>
              )}

              {tab === "story" && (
                <StorySection ticker={ticker} companyName={companyName} dataContext={dataContext} />
              )}

              {/* The reader's own inputs on the model's forecast, priced by the server. */}
              {tab === "lab" && forecast && (
                <DcfLabPanel
                  ticker={ticker}
                  scopeKey={ticker}
                  companyName={companyName}
                  forecast={forecast}
                  storyForecast={story}
                />
              )}

              {tab === "reverse" && (
                <div className="space-y-6">
                  <ReverseDcfSection ticker={ticker} />
                  {/* What today's price implies, beside the numbers that work it out. */}
                  {priceDeck.length > 0 && (
                    <QualitativeBlock
                      section="individual"
                      scopeKey={ticker}
                      groups={priceDeck}
                      storageSuffix="price"
                      hideHeader
                      dataContext={dataContext}
                    />
                  )}
                </div>
              )}

              {tab === "equity" && (
                <div className="space-y-10">
                  {(analysis.dividendDiscount || analysis.fcfeRegulatory) && (
                    <EquityModelsSection
                      dividendDiscount={analysis.dividendDiscount}
                      fcfeRegulatory={analysis.fcfeRegulatory}
                      ticker={analysis.ticker}
                    />
                  )}
                  {analysis.residualIncome && <ResidualIncomeSection residualIncome={analysis.residualIncome} />}
                </div>
              )}

              {tab === "eva" && forecast?.eva && (
                <EVAValuationSection forecast={forecast} metricHistory={analysis.metricHistory} />
              )}
            </ErrorBoundary>
          </div>
        </>
      )}
    </section>
  );
}

/** The value per share of each method that applies, side by side, and the price. */
function ValueStrip({ items, price, storyNote }: { items: StripItem[]; price: StripPrice; storyNote: string | null }) {
  return (
    <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-7 gap-2">
      {items.map((it) => (
        <div key={it.method} className="panel-soft px-3 py-3">
          <p className="text-sm text-white">
            <MetricTerm metric={it.label} resolve={() => it.def} asSpan />
          </p>
          {it.value != null ? (
            <p className="font-display text-xl font-semibold text-gold mt-1">{formatPerShare(it.value)}</p>
          ) : (
            <p className="text-sm text-white/70 mt-1">{(it.method === "story" && storyNote) || "n/a"}</p>
          )}
        </div>
      ))}
      <div className="panel-soft px-3 py-3 border border-gold/30">
        <p className="text-sm text-white">
          <MetricTerm metric="Current price" asSpan />
        </p>
        {price.refusal ? (
          <p className="text-sm text-white/70 mt-1">{price.refusal}</p>
        ) : (
          <p className="font-display text-xl font-semibold text-white mt-1">{formatPerShare(price.value)}</p>
        )}
      </div>
    </div>
  );
}

/** Each main input as the model and the story used it. */
function InputsCompareTable({
  rows,
  hasStory,
  onOpenStory,
}: {
  rows: InputRow[];
  hasStory: boolean;
  onOpenStory: () => void;
}) {
  return (
    <div className="mt-6 panel-soft p-5">
      <div className="overflow-x-auto">
        <table className="border-collapse text-sm w-full" style={{ minWidth: 420 }}>
          <thead>
            <tr>
              <th scope="col" className="text-left px-3 py-2 border-b border-gold/15 font-medium text-white">Input</th>
              {INPUT_COLUMNS.map((c) => (
                <th key={c.key} scope="col" className="text-right px-3 py-2 border-b border-gold/15 font-medium text-white">
                  {c.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.key}>
                <th scope="row" className="text-left px-3 py-1.5 border-b border-white/[0.06] font-normal text-white">
                  <MetricTerm metric={r.label} resolve={() => r.def} asSpan />
                </th>
                {INPUT_COLUMNS.map((c) => (
                  <td key={c.key} className="px-3 py-1.5 text-right border-b border-white/[0.05] font-mono tabular-nums text-[0.8rem] text-white/85">
                    {formatInput(r.unit, r.values[c.key])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!hasStory && (
        <p className="mt-3 text-sm text-white/70">
          The Story column fills once you turn your story into numbers.{" "}
          <button type="button" onClick={onOpenStory} className="text-gold hover:underline">
            Open the Story tab
          </button>
        </p>
      )}
    </div>
  );
}
