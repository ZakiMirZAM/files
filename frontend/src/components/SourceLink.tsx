// A source tag in an AI answer ([S:bcd]) shown as a link to its book and pages.
// A click opens the source sidebar (SourcePanel). Unknown tags, and every tag on
// the live site (no /local routes), render as nothing.

import { useEffect, useState } from "react";
import { BookOpen } from "lucide-react";
import { cachedSourceLabel, openSource, pagesText, sourceLabel, type SourceLabel } from "../lib/sourceLinks";

export function SourceLink({ tag }: { tag: string }) {
  const [label, setLabel] = useState<SourceLabel | null | undefined>(() => cachedSourceLabel(tag));
  useEffect(() => {
    if (label !== undefined) return;
    let live = true;
    void sourceLabel(tag).then((l) => {
      if (live) setLabel(l);
    });
    return () => {
      live = false;
    };
  }, [tag, label]);

  if (!label) return null;
  const pages = pagesText(label.pages);
  return (
    <button
      type="button"
      onClick={() => openSource(tag)}
      title={`${label.book}, ${label.chapter}${pages ? `, ${pages}` : ""}. Open the passage in the book.`}
      className="mx-0.5 inline-flex max-w-[16rem] items-center gap-1 rounded-sm border border-gold/25 bg-gold/[0.06] px-1.5 py-0.5 align-baseline text-[0.7rem] leading-none text-gold/85 transition-colors hover:border-gold/50 hover:bg-gold/15 hover:text-gold"
    >
      <BookOpen className="h-3 w-3 shrink-0" aria-hidden="true" />
      <span className="truncate">{label.book}</span>
      {pages && <span className="shrink-0 text-gold/70">{pages}</span>}
    </button>
  );
}
