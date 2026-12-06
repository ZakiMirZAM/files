import { useCallback, useEffect, useRef, useState } from "react";
import { useLocation } from "react-router-dom";
import { List, X } from "lucide-react";
import { cn } from "../lib/cn";

interface TocEntry {
  id: string;
  text: string;
  level: number;
}

const TOC_OPEN_KEY = "ifed.toc.open";
const MIN_HEADINGS = 2;
const SCAN_DEBOUNCE_MS = 300;

function loadOpen(): boolean {
  try {
    return localStorage.getItem(TOC_OPEN_KEY) !== "0";
  } catch {
    return true;
  }
}

function saveOpen(v: boolean) {
  try {
    localStorage.setItem(TOC_OPEN_KEY, v ? "1" : "0");
  } catch {
    // private mode
  }
}

export function PageTOC() {
  const location = useLocation();
  const [entries, setEntries] = useState<TocEntry[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [open, setOpen] = useState(loadOpen);
  const observerRef = useRef<IntersectionObserver | null>(null);
  const scanTimerRef = useRef<number>(0);

  const toggle = useCallback(() => {
    setOpen((prev) => {
      const next = !prev;
      saveOpen(next);
      return next;
    });
  }, []);

  const scanHeadings = useCallback(() => {
    const main = document.querySelector("main");
    if (!main) return;

    const headings = main.querySelectorAll<HTMLHeadingElement>("h1, h2");
    const result: TocEntry[] = [];
    let autoIdx = 0;

    headings.forEach((el) => {
      const text = el.textContent?.trim();
      if (!text || text.length < 2) return;
      if (el.closest("[hidden]") || el.offsetParent === null) return;

      if (!el.id) {
        el.id = `toc-heading-${autoIdx++}`;
      }
      result.push({
        id: el.id,
        text,
        level: el.tagName === "H1" ? 1 : 2,
      });
    });

    setEntries(result);
  }, []);

  const debouncedScan = useCallback(() => {
    window.clearTimeout(scanTimerRef.current);
    scanTimerRef.current = window.setTimeout(scanHeadings, SCAN_DEBOUNCE_MS);
  }, [scanHeadings]);

  // Reset + re-scan on route change
  useEffect(() => {
    setEntries([]);
    setActiveId(null);
    const timer = window.setTimeout(scanHeadings, 400);
    return () => window.clearTimeout(timer);
  }, [location.pathname, scanHeadings]);

  // Watch for DOM changes (async-loaded sections) with debounce
  useEffect(() => {
    const main = document.querySelector("main");
    if (!main) return;

    const mo = new MutationObserver(debouncedScan);
    mo.observe(main, { childList: true, subtree: true });
    return () => {
      mo.disconnect();
      window.clearTimeout(scanTimerRef.current);
    };
  }, [location.pathname, debouncedScan]);

  // Scroll-based active heading tracking (works reliably for long pages)
  useEffect(() => {
    if (entries.length < MIN_HEADINGS) return;

    const onScroll = () => {
      let last: string | null = null;
      for (const entry of entries) {
        const el = document.getElementById(entry.id);
        if (!el) continue;
        if (el.getBoundingClientRect().top <= 100) {
          last = entry.id;
        }
      }
      if (last) setActiveId(last);
    };

    // Run once immediately to set initial active
    onScroll();

    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, [entries]);

  // IntersectionObserver as secondary signal for headings entering viewport
  useEffect(() => {
    if (entries.length < MIN_HEADINGS) return;

    observerRef.current?.disconnect();

    const observer = new IntersectionObserver(
      (ioEntries) => {
        for (const e of ioEntries) {
          if (e.isIntersecting) {
            setActiveId(e.target.id);
            break;
          }
        }
      },
      { rootMargin: "-80px 0px -70% 0px", threshold: 0 },
    );

    observerRef.current = observer;

    for (const entry of entries) {
      const el = document.getElementById(entry.id);
      if (el) observer.observe(el);
    }

    return () => observer.disconnect();
  }, [entries]);

  // Desktop only: an in-flow sticky column beside the page (like the notebook and
  // AI panels), so the open outline pushes content instead of covering it. Closed,
  // it shrinks to a rail that holds only the toggle. Below xl there is no room for
  // a full column, so the rail stays narrow and the open outline floats from it.
  const column = cn(
    "hidden lg:flex flex-col shrink-0 sticky top-0 h-screen self-start xl:overflow-clip",
    "border-l border-gold/10 bg-ink-800 transition-[width] duration-200",
    open ? "w-10 xl:w-56" : "w-10",
  );

  // The column keeps its place while a page loads or has too few headings, so the
  // page beside it does not change width on every navigation.
  if (entries.length < MIN_HEADINGS) return <div className={column} aria-hidden="true" />;

  const scrollTo = (id: string) => {
    const el = document.getElementById(id);
    if (!el) return;
    const top = el.getBoundingClientRect().top + window.scrollY - 80;
    window.scrollTo({ top, behavior: "smooth" });
    setActiveId(id);
  };

  return (
    <div className={column}>
      <div className="h-16 shrink-0 flex items-center justify-end px-1.5 border-b border-gold/10">
        <button
          onClick={toggle}
          aria-label={open ? "Close page outline" : "Open page outline"}
          aria-expanded={open}
          className={cn(
            "flex items-center justify-center p-1.5 rounded-sm transition-colors",
            "text-white/55 hover:text-gold focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-gold/60",
            open && "text-gold",
          )}
        >
          {open ? <X className="w-4 h-4" /> : <List className="w-4 h-4" />}
        </button>
      </div>

      {/* TOC panel */}
      <nav
        aria-label="Page outline"
        className={cn(
          "transition-opacity duration-200 xl:flex-1 xl:min-h-0",
          "max-xl:absolute max-xl:right-0 max-xl:top-16 max-xl:z-30 max-xl:border max-xl:border-gold/15 max-xl:bg-ink-800",
          open ? "opacity-100" : "opacity-0 invisible",
        )}
      >
        <div className="w-52 xl:w-56 xl:h-full max-xl:max-h-[calc(100vh-5rem)] overflow-y-auto overscroll-contain py-3 px-1">
          <p className="px-3 pb-2 text-[0.6875rem] font-mono uppercase tracking-widest text-white/55">
            On this page
          </p>
          <ul className="space-y-px">
            {entries.map((entry) => (
              <li key={entry.id}>
                <button
                  onClick={() => scrollTo(entry.id)}
                  className={cn(
                    "w-full text-left px-3 py-1 rounded-sm text-[0.75rem] leading-snug transition-colors truncate focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-inset focus-visible:ring-gold/60",
                    entry.level === 2 && "pl-5",
                    entry.id === activeId
                      ? "text-gold bg-gold/10 font-medium"
                      : "text-white/50 hover:text-white/80 hover:bg-white/[0.03]",
                  )}
                  title={entry.text}
                >
                  {entry.text}
                </button>
              </li>
            ))}
          </ul>
        </div>
      </nav>
    </div>
  );
}
