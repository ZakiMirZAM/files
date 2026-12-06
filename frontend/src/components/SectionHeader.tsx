import type { ReactNode } from "react";

interface SectionHeaderProps {
  eyebrow: string;
  title: string;
  /** Accepted for compatibility but intentionally not rendered, the flavor-text
   *  subtitles under section titles were removed as redundant. */
  subtitle?: string;
  actions?: ReactNode;
}

export function SectionHeader({ eyebrow, title, actions }: SectionHeaderProps) {
  return (
    <header className="mb-5 flex flex-wrap items-end justify-between gap-4 border-b border-gold/15 pb-3">
      <div className="max-w-3xl">
        <p className="eyebrow mb-1">{eyebrow}</p>
        <h1 className="font-display text-2xl font-semibold text-white tracking-tight leading-tight">
          {title}
        </h1>
      </div>
      {actions && <div className="flex items-center gap-3">{actions}</div>}
    </header>
  );
}
