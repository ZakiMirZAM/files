import { useMemo } from "react";
import { rivalsCacheKey } from "../../lib/api";
import { buildRivalMovesDeck } from "../../lib/rivalMovesDeck";
import { formatMetricValue } from "../../lib/metricFormat";
import { API_BASE, SLOW_ROUTE_TIMEOUT_MS, getJson, useResource } from "../../lib/useResource";
import type { PeerGroupRivals } from "../../lib/peerRanking";
import { PeerRankingTable } from "../PeerRankingTable";
import { QualitativeBlock } from "../QualitativeBlock";

interface RivalMovesSectionProps {
  ticker: string;
  companyName: string;
  /** The company's industry: the ranking the rival metrics are read from. */
  industry?: string | null;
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
export function RivalMovesSection({ ticker, companyName, industry }: RivalMovesSectionProps) {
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
    <section>
      <header className="mb-3">
        <h2 className="section-h">Rivals' Next Moves</h2>
        <p className="text-sm text-white/55 mt-2 max-w-prose">
          What {companyName}'s rivals want, what they believe, and what they can do decide their next move. You
          predict that move and choose the response.
        </p>
      </header>

      <div className="panel-soft p-4">
        <p className="eyebrow mb-3">
          Rivals in {companyName}'s strategic group{members[0]?.groupLabel ? ` · ${members[0].groupLabel}` : ""}
        </p>
        {members.length ? (
          <div className="tbl-wrap max-w-xl">
          <table className="tbl">
            <thead>
              <tr>
                <th scope="col">Company</th>
                <th scope="col" className="num">Share of industry revenue</th>
              </tr>
            </thead>
            <tbody>
              {members.map((m) => (
                <tr key={m.ticker}>
                  <th scope="row" className="normal-case tracking-normal font-normal text-[0.8125rem] text-white/80 border-b-white/[0.06]">
                    {m.name ? `${m.name} (${m.ticker})` : m.ticker}
                  </th>
                  <td className="num text-white/80">{formatMetricValue(m.revenueShare ?? null, "%")}</td>
                </tr>
              ))}
            </tbody>
          </table>
          </div>
        ) : (
          <p className="text-sm text-white/55">
            No strategic group on file for {companyName}. Name the rivals you know from the Peer Ranking table above.
          </p>
        )}
        <p className="text-[0.72rem] font-mono text-white/55 pt-3">
          Listed companies in the same strategic group, largest revenue first. Rivals from other industries are not
          listed; add them in your answers.
        </p>
        {/* Every metric of the Comparative ranking matrix, for the whole group. The
            same table and cache key as the Peer ranking block, opened on the
            strategic group. Closed until the reader asks: the ranking is large. */}
        {industry && members.length > 0 && (
          <div className="mt-4 pt-4 border-t border-white/[0.06]">
            <PeerRankingTable
              industry={industry}
              heading="Ranking metrics for this strategic group"
              highlightTicker={rivals?.ticker ?? ticker}
              collapsible
              startWithGroupOnly
            />
          </div>
        )}
      </div>

      <div className="mt-4">
        <QualitativeBlock section="individual" scopeKey={ticker} groups={deck} storageSuffix="rival-moves" defaultOpen hideHeader />
      </div>
    </section>
  );
}
