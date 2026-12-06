import { useState } from "react";
import type { CompanyEvent } from "../../lib/types";
import { cn } from "../../lib/cn";
import { askQuestion } from "../../lib/aiApi";
import { Markdown } from "../Markdown";
import { Sparkles, Loader2, ExternalLink, BookOpen, ChevronDown } from "lucide-react";
import { DefinitionLink } from "./DefinitionsBlock";
import { FilingReader } from "./FilingReader";
import { API_BASE } from "../../lib/useResource";

type ReportFilter = "quarterly" | "annual" | "all";
const REPORT_FILTERS: { key: ReportFilter; label: string }[] = [
  { key: "quarterly", label: "Quarterly" },
  { key: "annual", label: "Annual" },
  { key: "all", label: "All" },
];

/**
 * Past reports: every 10-Q and 10-K the company filed on EDGAR, newest first,
 * loaded only when the reader opens the list.
 */
function PastReports({ ticker, onRead }: { ticker: string; onRead: (ev: CompanyEvent) => void }) {
  const [open, setOpen] = useState(false);
  const [reports, setReports] = useState<CompanyEvent[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<ReportFilter>("quarterly");

  const toggle = async () => {
    setOpen((o) => !o);
    if (reports || loading) return;
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/api/filing-history/${encodeURIComponent(ticker)}`);
      if (!res.ok) throw new Error(`Past reports failed (${res.status}).`);
      setReports((await res.json()) as CompanyEvent[]);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Past reports failed.");
    } finally {
      setLoading(false);
    }
  };

  const shown = (reports ?? []).filter((r) =>
    filter === "all" ? true : filter === "quarterly" ? r.form.startsWith("10-Q") : !r.form.startsWith("10-Q"),
  );

  return (
    <div className="mt-4 pt-4 border-t border-gold/10">
      <button
        onClick={toggle}
        aria-expanded={open}
        className="inline-flex items-center gap-1 text-[0.8rem] font-medium text-gold/90 hover:text-gold"
      >
        <ChevronDown className={cn("w-3.5 h-3.5 transition-transform", open && "rotate-180")} />
        Past reports
      </button>
      {open && (
        <div className="mt-3">
          {loading && <Loader2 className="w-4 h-4 animate-spin text-white/55" />}
          {error && <p className="text-sm text-loss-strong">{error}</p>}
          {reports && reports.length === 0 && (
            <p className="text-sm text-white/55">No past reports on SEC EDGAR for this company.</p>
          )}
          {reports && reports.length > 0 && (
            <>
              <div className="flex rounded-sm border border-gold/25 overflow-hidden w-fit mb-2.5" role="group" aria-label="Report type">
                {REPORT_FILTERS.map((f) => (
                  <button
                    key={f.key}
                    onClick={() => setFilter(f.key)}
                    aria-pressed={filter === f.key}
                    className={cn(
                      "text-[0.72rem] px-2.5 py-1 transition-colors",
                      filter === f.key ? "bg-gold/20 text-gold" : "text-white/60 hover:text-gold",
                    )}
                  >
                    {f.label}
                  </button>
                ))}
              </div>
              {shown.length === 0 ? (
                <p className="text-sm text-white/55">No reports of this type.</p>
              ) : (
                <ul className="max-h-96 overflow-y-auto space-y-1.5 pr-1">
                  {shown.map((r) => (
                    <li
                      key={r.accession}
                      className="flex items-center justify-between gap-3 rounded-sm border border-gold/10 bg-white/[0.015] px-3 py-1.5"
                    >
                      <div className="flex items-center gap-2.5 flex-wrap min-w-0">
                        <span className="font-mono text-[0.68rem] font-semibold px-2 py-0.5 rounded-sm border border-gold/30 text-gold whitespace-nowrap">
                          {r.form}
                        </span>
                        {r.reportDate && (
                          <span className="text-[0.78rem] text-white/75 whitespace-nowrap">Period ended {r.reportDate}</span>
                        )}
                        <span className="font-mono text-[0.72rem] text-white/55 whitespace-nowrap">filed {r.filingDate}</span>
                      </div>
                      <button
                        onClick={() => onRead(r)}
                        className="text-[0.72rem] font-medium px-2 py-1 rounded-sm border border-gold/30 text-gold/90 hover:bg-gold/10 inline-flex items-center gap-1 shrink-0"
                      >
                        <BookOpen className="w-3 h-3" /> Read
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </>
          )}
        </div>
      )}
    </div>
  );
}

interface EventsSectionProps {
  events?: CompanyEvent[] | null;
  ticker: string;
  companyName?: string | null;
}

const FORM_LABELS: Record<string, string> = {
  "10-K": "Annual report (10-K)",
  "10-K/A": "Annual report, amended (10-K/A)",
  "10-Q": "Quarterly report (10-Q)",
  "10-Q/A": "Quarterly report, amended (10-Q/A)",
  "20-F": "Annual report, foreign filer (20-F)",
  "20-F/A": "Annual report, foreign filer (20-F/A)",
  "40-F": "Annual report, foreign filer (40-F)",
  "40-F/A": "Annual report, foreign filer (40-F/A)",
};
const formLabel = (form: string): string => FORM_LABELS[form] ?? form;

/**
 * Latest Filings: the most recent annual report (10-K) and quarterly report
 * (10-Q), the primary documents an investor reads to analyze a company. Each row
 * links to the filing on SEC EDGAR; the "Explain" button answers one question,
 * a short summary of that specific filing on request. "Read" opens the filing
 * in the in-app reader with notes beside it.
 */
export function EventsSection({ events, ticker, companyName }: EventsSectionProps) {
  const [summaries, setSummaries] = useState<Record<string, string>>({});
  const [loadingKey, setLoadingKey] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [reading, setReading] = useState<CompanyEvent | null>(null);

  if (!events || events.length === 0) return null;

  const summarize = async (ev: CompanyEvent) => {
    setLoadingKey(ev.accession);
    setError(null);
    try {
      const dataContext = JSON.stringify({
        ticker,
        company: companyName ?? ticker,
        form: ev.form,
        filingDate: ev.filingDate,
        filingUrl: ev.url,
      });
      const res = await askQuestion({
        section: "individual",
        question:
          `Summarize the key takeaways from ${companyName ?? ticker}'s ${formLabel(ev.form)} filed ${ev.filingDate}. ` +
          `${ev.url ? `Read it at ${ev.url}. ` : ""}` +
          `In a short paragraph, cover the headline results, the biggest change from the prior period, and any ` +
          `risk or disclosure a long-term owner should notice. Point the reader to the parts of the report worth ` +
          `reading in full.`,
        dataContext,
      });
      setSummaries((s) => ({ ...s, [ev.accession]: res.text }));
    } catch (e) {
      setError(e instanceof Error ? e.message : "AI filing summary failed.");
    } finally {
      setLoadingKey(null);
    }
  };

  return (
    <section className="animate-fade-up">
      <header className="mb-5">
        <h2 className="font-display text-2xl md:text-3xl font-semibold text-white">Latest Filings</h2>
        <DefinitionLink number={596} prominent className="mt-3">What a 10-K and 10-Q are</DefinitionLink>
      </header>

      <div className="panel-soft p-5">
        {error && <p className="text-sm text-loss-strong mb-3">{error}</p>}
        <ul className="space-y-2.5">
          {events.map((ev) => (
            <li key={ev.accession} className="rounded-sm border border-gold/10 bg-white/[0.015] px-3 py-2.5">
              <div className="flex items-center justify-between gap-3 flex-wrap">
                <div className="flex items-center gap-2.5 flex-wrap min-w-0">
                  <span className="font-mono text-[0.68rem] font-semibold px-2 py-0.5 rounded-sm border border-gold/30 text-gold whitespace-nowrap">
                    {ev.form}
                  </span>
                  <span className="font-mono text-[0.75rem] text-white/55 whitespace-nowrap">{ev.filingDate}</span>
                  <span className="text-[0.8rem] text-white/75 truncate">{formLabel(ev.form)}</span>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  {ev.url && (
                    <button
                      onClick={() => setReading(ev)}
                      className="text-[0.72rem] font-medium px-2 py-1 rounded-sm border border-gold/30 text-gold/90 hover:bg-gold/10 inline-flex items-center gap-1"
                    >
                      <BookOpen className="w-3 h-3" /> Read
                    </button>
                  )}
                  {ev.url && (
                    <a
                      href={ev.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1 text-[0.72rem] text-white/50 hover:text-gold"
                    >
                      <ExternalLink className="w-3 h-3" /> filing
                    </a>
                  )}
                  <button
                    onClick={() => summarize(ev)}
                    disabled={loadingKey !== null}
                    className={cn(
                      "text-[0.72rem] font-medium px-2 py-1 rounded-sm border transition-colors inline-flex items-center gap-1",
                      loadingKey === ev.accession
                        ? "border-white/10 text-white/55"
                        : "border-gold/30 text-gold/90 hover:bg-gold/10",
                    )}
                  >
                    {loadingKey === ev.accession ? (
                      <Loader2 className="w-3 h-3 animate-spin" />
                    ) : (
                      <Sparkles className="w-3 h-3" />
                    )}
                    {summaries[ev.accession] ? "Redo" : "Explain"}
                  </button>
                </div>
              </div>
              {summaries[ev.accession] && (
                <div className="text-[0.85rem] text-white/75 leading-relaxed mt-2.5 pt-2.5">
                  <Markdown content={summaries[ev.accession]} />
                </div>
              )}
            </li>
          ))}
        </ul>
        <PastReports ticker={ticker} onRead={setReading} />
      </div>
      {reading?.url && (
        <FilingReader
          url={reading.url}
          ticker={ticker}
          form={reading.form}
          filingDate={reading.filingDate}
          title={`${companyName ?? ticker} · ${formLabel(reading.form)} · filed ${reading.filingDate}`}
          onClose={() => setReading(null)}
        />
      )}
    </section>
  );
}
