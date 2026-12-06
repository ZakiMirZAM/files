// The source sidebar, LOCAL site only: the book passage behind a source link in
// an AI answer. It shows the book, the chapter and the exact PDF page, then the
// chapter text with the passage highlighted and scrolled into view. Opens on the
// left so the answer on the right stays visible. Mounted once in AppShell.

import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { BookOpen, RefreshCw, X } from "lucide-react";
import {
  closeSource,
  fetchSourceDetail,
  getOpenSource,
  subscribeSource,
  type SourceDetail,
} from "../lib/sourceLinks";

function pageLine(d: SourceDetail): string {
  const range =
    d.pageStart && d.pageEnd && d.pageEnd !== d.pageStart
      ? `chapter pages ${d.pageStart} to ${d.pageEnd}`
      : d.pageStart
        ? `chapter page ${d.pageStart}`
        : "";
  if (d.page) return range ? `Page ${d.page} (${range})` : `Page ${d.page}`;
  return range ? range.charAt(0).toUpperCase() + range.slice(1) : "";
}

export function SourcePanel() {
  const tag = useSyncExternalStore(subscribeSource, getOpenSource);
  const [detail, setDetail] = useState<SourceDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const markRef = useRef<HTMLElement | null>(null);

  useEffect(() => {
    if (!tag) return;
    const ctl = new AbortController();
    setDetail(null);
    setError(null);
    fetchSourceDetail(tag, ctl.signal)
      .then(setDetail)
      .catch((e: unknown) => {
        if (!ctl.signal.aborted) setError(e instanceof Error ? e.message : "Source lookup failed.");
      });
    return () => ctl.abort();
  }, [tag]);

  // Show the passage: scroll it to the top third of the sidebar.
  useEffect(() => {
    if (detail) markRef.current?.scrollIntoView({ block: "center" });
  }, [detail]);

  useEffect(() => {
    if (!tag) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") closeSource();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [tag]);

  if (!tag) return null;

  const located = detail && detail.text && detail.start >= 0 && detail.end > detail.start;

  return (
    <aside
      aria-label="Source in the book"
      className="fixed inset-y-0 left-0 z-[60] flex w-full flex-col border-r border-gold/20 bg-ink-900/95 shadow-2xl backdrop-blur-md sm:w-[34rem]"
    >
      <header className="flex shrink-0 items-start gap-3 border-b border-gold/15 px-4 py-3">
        <BookOpen className="mt-0.5 h-4 w-4 shrink-0 text-gold" aria-hidden="true" />
        <div className="min-w-0 flex-1">
          <p className="eyebrow">Source</p>
          {detail ? (
            <>
              <h3 className="font-display text-base font-semibold leading-snug text-white">{detail.book}</h3>
              <p className="mt-0.5 text-xs text-white/60">{detail.chapter}</p>
              {pageLine(detail) && <p className="mt-0.5 font-mono text-xs text-gold/80">{pageLine(detail)}</p>}
            </>
          ) : (
            <h3 className="font-display text-base text-white/60">Opening the book…</h3>
          )}
        </div>
        <button type="button" onClick={closeSource} aria-label="Close the source" className="btn-ghost shrink-0 p-1.5">
          <X className="h-4 w-4" />
        </button>
      </header>

      <div className="flex-1 overflow-y-auto px-4 py-4">
        {error ? (
          <p className="text-sm leading-relaxed text-loss">{error}</p>
        ) : !detail ? (
          <div className="flex items-center gap-2.5 py-6 font-mono text-sm text-white/55">
            <RefreshCw className="h-3.5 w-3.5 animate-spin" /> Finding the page…
          </div>
        ) : (
          <div className="whitespace-pre-wrap break-words text-sm leading-relaxed text-white/70">
            {located ? (
              <>
                {detail.text.slice(0, detail.start)}
                <mark
                  ref={markRef}
                  className="rounded-sm bg-gold/20 px-0.5 text-white outline outline-1 outline-gold/40"
                >
                  {detail.text.slice(detail.start, detail.end)}
                </mark>
                {detail.text.slice(detail.end)}
              </>
            ) : (
              <mark ref={markRef} className="rounded-sm bg-gold/20 px-0.5 text-white">
                {detail.passage}
              </mark>
            )}
          </div>
        )}
      </div>
    </aside>
  );
}
