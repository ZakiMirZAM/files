import { useMemo } from "react";
import { rivalsCacheKey } from "../../lib/api";
import { buildRivalMovesDeck } from "../../lib/rivalMovesDeck";
import { formatMetricValue } from "../../lib/metricFormat";
import { API_BASE, SLOW_ROUTE_TIMEOUT_MS, getJson, useResource } from "../../lib/useResource";
import type { PeerGroupRivals } from "../../lib/peerRanking";
import { QualitativeBlock } from "../QualitativeBlock";

interface RivalMovesSectionProps {
  ticker: string;
  companyName: string;
}

/** The rivals route returns more per member than `PeerGroupRival` declares. */
interface GroupMember {
  ticker: string;
  name?: string | null;
  revenueShare?: number | null;
  groupLabel?: string | null;
}

/**
 * Rivals' Next Moves. Lists the company's strategic group (the same request,
 * under the same cache key, as the Peer Ranking table) so the reader can name
 * rivals, then asks Porter's competitor-analysis questions. The list is context
 * only: the app predicts nothing and labels no rival.
 */
export function RivalMovesSection({ ticker, companyName }: RivalMovesSectionProps) {
  const rivals = useResource<PeerGroupRivals>(
    rivalsCacheKey(ticker),
    (signal) =>
      getJson(`${API_BASE}/api/individual/${encodeURIComponent(ticker)}/rivals`, "strategic group", signal),
    { timeoutMs: SLOW_ROUTE_TIMEOUT_MS },
  ).data;

  const members = useMemo(
    () => ((rivals?.groupRivals ?? []) as GroupMember[]).slice(0, 8),
    [rivals],
  );

  const deck = useMemo(
    () =>
      buildRivalMovesDeck({
        company: companyName,
        dataContext: JSON.stringify({
          company: companyName,
          strategicGroupRivals: members.map((m) => ({
            ticker: m.ticker,
            name: m.name ?? null,
            shareOfIndustryRevenue: m.revenueShare ?? null,
          })),
        }),
      }),
    [companyName, members],
  );

  return (
    <section className="animate-fade-up">
      <header className="mb-5">
        <h2 className="font-display text-2xl md:text-3xl font-semibold text-white">Rivals' Next Moves</h2>
        <p className="text-sm text-white/55 mt-2 max-w-prose">
          What {companyName}'s rivals want, what they believe, and what they can do decide their next move. You
          predict that move and choose the response.
        </p>
      </header>

      <div className="panel-soft p-5">
        <p className="eyebrow mb-3">
          Rivals in {companyName}'s strategic group{members[0]?.groupLabel ? ` · ${members[0].groupLabel}` : ""}
        </p>
        {members.length ? (
          <table className="w-full text-sm max-w-xl">
            <thead>
              <tr className="text-[0.65rem] uppercase tracking-wider text-white/55">
                <th scope="col" className="text-left font-normal pb-2">Company</th>
                <th scope="col" className="text-right font-normal pb-2">Share of industry revenue</th>
              </tr>
            </thead>
            <tbody className="font-mono tabular-nums">
              {members.map((m) => (
                <tr key={m.ticker}>
                  <th scope="row" className="text-left font-sans font-normal text-white/80 py-1.5">
                    {m.name ? `${m.name} (${m.ticker})` : m.ticker}
                  </th>
                  <td className="text-right text-white/80 py-1.5">{formatMetricValue(m.revenueShare ?? null, "%")}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p className="text-sm text-white/55">
            No strategic group on file for {companyName}. Name the rivals you know from the Peer Ranking table above.
          </p>
        )}
        <p className="text-[0.72rem] font-mono text-white/55 pt-3">
          Listed companies in the same strategic group, largest revenue first. Rivals from other industries are not
          listed; add them in your answers.
        </p>
      </div>

      <div className="mt-4">
        <QualitativeBlock section="individual" scopeKey={ticker} groups={deck} storageSuffix="rival-moves" defaultOpen hideHeader />
      </div>
    </section>
  );
}
