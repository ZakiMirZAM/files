import { useMemo } from "react";
import { useQuery } from "convex/react";
import { api } from "../../../convex/_generated/api";
import type { GenericStrategy, RankedFraction } from "../../lib/stageContext/types";
import { formatMetricValue } from "../../lib/metricFormat";
import { buildPositionDeck, POSITION_METRICS } from "../../lib/positionDeck";
import { FORCE_TITLES } from "../../lib/industryForcesCopy";
import { decodeReasonedRating } from "../ReasonedRating";
import { DefinitionLink, MetricTerm } from "./DefinitionsBlock";
import { QualitativeBlock } from "../QualitativeBlock";

interface PositionSectionProps {
  genericStrategy: GenericStrategy | null | undefined;
  ticker: string;
  companyName: string;
  /** The company's industry string, the same scope key the Industry page saves force ratings under. */
  industry: string;
}

type ForceKey = "entry" | "rivalry" | "substitutes" | "buyers" | "suppliers";
const FORCE_KEYS: ForceKey[] = ["entry", "rivalry", "substitutes", "buyers", "suppliers"];
const FORCE_RATING_ID = (k: ForceKey) => `ind.forces.${k}.rating`;

const GROSS_MARGIN_DEF_NUMBER = 6; // Gross Margin
const pct = (v: number | null | undefined) => formatMetricValue(v, "%");
const rankText = (f: RankedFraction | null | undefined) =>
  f?.rank != null && f?.count != null ? `rank ${f.rank} of ${f.count}` : null;

/**
 * Choose and Defend the Position. The generic-strategy figures the backend
 * already computes, each with the company's rank in its industry, beside the
 * reader's own five force ratings from the Industry page. The page never
 * labels or scores the position: the reader chooses it in the deck below.
 */
export function PositionSection({ genericStrategy: gs, ticker, companyName, industry }: PositionSectionProps) {
  const industryAnswers = useQuery(api.qualitative.getAnswersForScope, { section: "industry", scopeKey: industry });

  const forces = useMemo(() => {
    const byId = new Map((industryAnswers ?? []).map((a) => [a.questionId, a.answer]));
    return FORCE_KEYS.map((k) => {
      const { reason, rating } = decodeReasonedRating(byId.get(FORCE_RATING_ID(k)));
      return { key: k, title: FORCE_TITLES[k], rating, reason: reason.trim() };
    }).filter((f) => f.rating != null || f.reason !== "");
  }, [industryAnswers]);

  const available = gs != null && gs.applicable !== false;
  const financial = !!gs?.isFinancial;
  const naReasons = Object.values(gs?.notApplicable ?? {}).filter((r, i, all) => r && all.indexOf(r) === i);

  const deck = useMemo(
    () =>
      buildPositionDeck({
        company: companyName,
        dataContext: JSON.stringify({
          company: companyName,
          industry,
          genericStrategy: gs ?? null,
          genericStrategyNote: "Rank 1 is the highest value in the industry peer set. Figures are fractions of revenue.",
          readerForceRatings: forces.map((f) => ({ force: f.title, ratingOutOf5: f.rating, reason: f.reason })),
        }),
      }),
    [companyName, industry, gs, forces],
  );

  const gm = gs?.grossMarginGap;

  return (
    <section className="animate-fade-up">
      <header className="mb-5">
        <h2 className="font-display text-2xl md:text-3xl font-semibold text-white">Choose and Defend the Position</h2>
        <p className="text-sm text-white/55 mt-2 max-w-prose">
          Where {companyName} stands among its industry's companies on cost and margin, beside your own five force
          ratings. You choose the position; the page applies no label.
        </p>
        <DefinitionLink number={GROSS_MARGIN_DEF_NUMBER} prominent className="mt-3">
          How gross margin works
        </DefinitionLink>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card title={`Cost and margin in the industry${gs?.fiscalYear ? ` · FY${gs.fiscalYear}` : ""}`}>
          {!available ? (
            <p className="text-sm text-white/55">
              {gs?.reason ?? `${companyName} is not in its industry's peer set, so no industry ranks are on file.`}
            </p>
          ) : (
            <>
              {financial ? (
                naReasons.map((r) => (
                  <p key={r} className="text-xs text-white/55 leading-relaxed">
                    {r}
                  </p>
                ))
              ) : (
                <>
                  <Figure label="Cost of goods plus SG&A as a share of revenue" f={gs.costOfGoodsPlusSgaToRevenue} />
                  {gm?.companyGrossMargin != null && (
                    <Figure
                      label="Gross margin"
                      metric={POSITION_METRICS.grossMargin}
                      f={{ value: gm.companyGrossMargin, rank: gm.rank, count: gm.count }}
                    />
                  )}
                  {gm?.industryMedianGrossMargin != null && (
                    <Figure label="Industry median gross margin" metric={POSITION_METRICS.grossMargin} f={{ value: gm.industryMedianGrossMargin }} />
                  )}
                  {gm?.value != null && (
                    <Figure label="Gross margin less the industry median" metric={POSITION_METRICS.grossMargin} f={{ value: gm.value }} signed />
                  )}
                </>
              )}
              {/* Optional lines: a company that files no R&D or SG&A line gets
                  no value and no rank, and says so instead of disappearing. */}
              <Figure label="R&D as a share of revenue" metric={POSITION_METRICS.rdToRevenue} f={gs.rdToRevenue} missingText="Not reported" />
              <Figure label="SG&A as a share of revenue" metric={POSITION_METRICS.sgaToRevenue} f={gs.sgaToRevenue} missingText="Not reported" />
              <Figure label="Share of industry revenue" f={gs.revenueShare} />
              <Source>
                {`Rank 1 is the highest value among the ${gs.peerCount ?? "industry's"} companies in the industry peer set that report revenue, whichever way the figure runs. Each rank counts only the companies that report that figure; a company with no R&D or SG&A line is left out of that rank. The gross margin rank is the rank of gross margin itself.`}
              </Source>
            </>
          )}
        </Card>

        <Card title="Your five force ratings">
          {forces.length ? (
            <ul className="space-y-3">
              {forces.map((f) => (
                <li key={f.key}>
                  <div className="flex items-baseline justify-between gap-4">
                    <span className="text-white/75 text-xs leading-snug">{f.title}</span>
                    <span className="font-mono tabular-nums text-white/85 whitespace-nowrap">
                      {f.rating != null ? `${f.rating} of 5` : "not rated"}
                    </span>
                  </div>
                  {f.reason && <p className="text-xs text-white/50 leading-relaxed mt-1 line-clamp-3">{f.reason}</p>}
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-white/55">
              No force ratings saved yet. They come from the Five Forces cards on the Industry page for {industry}.
            </p>
          )}
        </Card>
      </div>

      <div className="mt-4">
        <QualitativeBlock section="individual" scopeKey={ticker} groups={deck} storageSuffix="position" defaultOpen hideHeader />
      </div>
    </section>
  );
}

// ── Pieces ────────────────────────────────────────────────────────────────

function Card({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="panel-soft p-5 space-y-2">
      <p className="eyebrow mb-1">{title}</p>
      {children}
    </div>
  );
}

/** One figure: value plus its industry rank. Hidden when the value is null,
 *  unless `missingText` is given, which is shown in its place with no rank. */
function Figure({
  label,
  f,
  metric,
  signed,
  missingText,
}: {
  label: string;
  f: RankedFraction | null | undefined;
  metric?: string;
  signed?: boolean;
  missingText?: string;
}) {
  if (f?.value == null && !missingText) return null;
  const v = f?.value ?? null;
  const text =
    v == null ? missingText : signed ? `${v > 0 ? "+" : v < 0 ? "−" : ""}${pct(Math.abs(v))}` : pct(v);
  const rank = v == null ? null : rankText(f);
  return (
    <dl className="flex items-baseline justify-between gap-4">
      <dt className="text-white/55 text-xs leading-snug">
        {metric ? (
          <MetricTerm metric={metric} asSpan>
            {label}
          </MetricTerm>
        ) : (
          label
        )}
      </dt>
      <dd className="font-mono tabular-nums text-right whitespace-nowrap text-white/85">
        {text}
        {rank && <span className="text-white/55 text-xs ml-2">{rank}</span>}
      </dd>
    </dl>
  );
}

function Source({ children }: { children: React.ReactNode }) {
  return <p className="text-[0.72rem] font-mono text-white/55 pt-2">{children}</p>;
}
