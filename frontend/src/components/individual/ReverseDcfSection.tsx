import type { ReactNode } from "react";
import type { BreakevenGrid, ReverseBreakevenApplicable } from "../../lib/types";
import { fetchReverseBreakeven } from "../../lib/api";
import { SLOW_ROUTE_TIMEOUT_MS, useResource } from "../../lib/useResource";
import { formatPerShare } from "../../lib/format";
import { cn } from "../../lib/cn";
import {
  BREAKEVEN_DRIVERS, cellTint, firmFigure, formatDriver, gridNote, plausibilityLines, statusSentence,
} from "../../lib/reverseBreakeven";
import { DefinitionLink, MetricTerm } from "./DefinitionsBlock";
import { ReverseDcfValuation } from "./ReverseDcfValuation";

interface ReverseDcfSectionProps {
  /** The ROUTE ticker; the backend folds aliases onto the primary listing. */
  ticker: string;
}

/**
 * Reverse DCF as a breakeven: for each valuation driver, holding the others at
 * the model's numbers, the value today's price needs; then two grids of value
 * per share over pairs of drivers, and plain checks on whether those numbers
 * are believable.
 */
export function ReverseDcfSection({ ticker }: ReverseDcfSectionProps) {
  const res = useResource(
    `reverse-dcf|${ticker.toUpperCase()}`,
    (s) => fetchReverseBreakeven(ticker, s),
    { what: "reverse DCF figures", timeoutMs: SLOW_ROUTE_TIMEOUT_MS },
  );
  const data = res.state === "ready" ? res.data : null;

  let body: ReactNode;
  if (data?.applicable) body = <BreakevenPanel data={data} />;
  else {
    const text = data
      ? `Not applicable. ${data.reason}`
      : res.state === "error"
        ? res.error
        : "Working out what today's price implies.";
    body = (
      <div className="panel-soft p-4">
        <p className="text-[0.95rem] leading-7 text-white/70">{text}</p>
        {res.state === "error" && (
          <button type="button" className="btn-outline mt-3" onClick={res.retry}>Try again</button>
        )}
      </div>
    );
  }

  return (
    <div>
      <div className="mb-5">
        <DefinitionLink number={193} prominent>How market-implied growth works</DefinitionLink>
      </div>
      {body}
    </div>
  );
}

const TD = "num text-white/85";

function Term({ driver }: { driver: keyof typeof BREAKEVEN_DRIVERS }) {
  const { label, def } = BREAKEVEN_DRIVERS[driver];
  return <MetricTerm metric={label} resolve={() => def} asSpan />;
}

function BreakevenPanel({ data }: { data: ReverseBreakevenApplicable }) {
  return (
    <div className="panel-soft p-4 space-y-6">
      <p className="text-[0.95rem] leading-7 text-white/70">
        Today's price is {formatPerShare(data.priceUsed)} a share
        {data.valueAtModel != null && <>; on the model's numbers the company is worth {formatPerShare(data.valueAtModel)}</>}.
        {" "}Each row changes one number, holds the rest at the model's, and finds the value that makes the two equal. In the grids below, the ringed cell is the model's numbers and green cells are worth at least today's price.
      </p>

      <div>
        <h4 className="text-sm font-semibold text-white mb-3">What the price implies</h4>
        <div className="tbl-wrap">
          <table className="tbl" style={{ minWidth: 720 }}>
            <thead>
              <tr>
                <th scope="col">Driver</th>
                <th scope="col" className="num">Model's number</th>
                <th scope="col" className="num">What today's price needs</th>
                <th scope="col" className="num">Firm history</th>
                <th scope="col" className="num">Peer median</th>
                <th scope="col" className="num">Peer top decile</th>
              </tr>
            </thead>
            <tbody>
              {data.drivers.map((d) => {
                const why = statusSentence(d);
                return (
                  <tr key={d.driver}>
                    <th scope="row" className="normal-case tracking-normal font-normal border-b-white/[0.06] text-[0.8125rem] text-white/85">
                      <Term driver={d.driver} />
                    </th>
                    <td className={TD}>{formatDriver(d.driver, d.model)}</td>
                    <td className={cn(TD, why ? "text-white/70 font-sans whitespace-normal max-w-[280px]" : "text-gold")}>
                      {why ?? formatDriver(d.driver, d.implied)}
                    </td>
                    <td className={TD}>{firmFigure(d)}</td>
                    <td className={TD}>{formatDriver(d.driver, d.peerMedian)}</td>
                    <td className={TD}>{formatDriver(d.driver, d.peerTopDecile)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      <ReverseDcfValuation data={data} />

      <GridTable grid={data.grids.growthMargin} />
      <GridTable grid={data.grids.growthRoic} />

      <ul className="space-y-1.5 text-[0.95rem] leading-7 text-white/70">
        {plausibilityLines(data).map((line) => <li key={line}>{line}</li>)}
      </ul>
    </div>
  );
}

/** A breakeven grid in the sensitivity-grid style, running from the model's numbers
 *  (a corner cell, ringed) past the values the price needs. */
function GridTable({ grid }: { grid: BreakevenGrid }) {
  const { rowModelIndex: mr, colModelIndex: mc } = grid;
  const note = gridNote(grid);
  return (
    <div>
      <h4 className="text-sm font-semibold text-white mb-3">
        Value per share · {BREAKEVEN_DRIVERS[grid.rowDriver].label.toLowerCase()} by {BREAKEVEN_DRIVERS[grid.colDriver].label.toLowerCase()}
      </h4>
      <div className="tbl-wrap">
        <table className="tbl w-auto" style={{ minWidth: 640 }}>
          <thead>
            <tr>
              <th scope="col" className="border-r border-r-gold/15">
                <Term driver={grid.rowDriver} /> ＼ <Term driver={grid.colDriver} />
              </th>
              {grid.colAxis.map((c, ci) => (
                <th key={ci} scope="col" className={cn("num min-w-[78px]", ci === mc && "bg-gold/5")}>
                  {formatDriver(grid.colDriver, c)}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {grid.cells.map((row, ri) => (
              <tr key={ri}>
                <th scope="row" className={cn("normal-case tracking-normal font-normal border-b-white/[0.06] font-mono text-[0.75rem] text-white/70 border-r border-r-gold/10", ri === mr && "bg-gold/5")}>
                  {formatDriver(grid.rowDriver, grid.rowAxis[ri])}
                </th>
                {row.map((cell, ci) => (
                  <td
                    key={ci}
                    className={cn(
                      "num",
                      cell.value == null ? "text-white/20" : "text-white/85",
                      ri === mr && ci === mc && "ring-1 ring-inset ring-gold/50",
                    )}
                    style={{ backgroundColor: cellTint(cell) }}
                  >
                    {formatPerShare(cell.value)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {note && <p className="text-[0.95rem] leading-7 text-white/70 mt-3">{note}.</p>}
    </div>
  );
}
