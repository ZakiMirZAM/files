import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "convex/react";
import { api } from "../../convex/_generated/api";
import { SectionHeader } from "../components/SectionHeader";
import { PrinciplesBlock } from "../components/PrinciplesBlock";
import {
  ArrowUpRight,
  BarChart3,
  BookOpen,
  Building2,
  Check,
  CircleDashed,
  Compass,
  Globe2,
  Layers,
  LineChart,
  Notebook,
  RefreshCw,
  TrendingUp,
  X,
} from "lucide-react";
import { getDailyUpdateState, triggerDailyUpdate, type DailyUpdateState } from "../lib/api";
import { getQuoteOfTheDay } from "../lib/quotes";
import { HelpBadge } from "../components/onboarding/HelpBadge";
import { PolicyCard } from "../components/PolicyCard";
import { startWelcomeTour } from "../lib/tours";
import { toast } from "sonner";

const BANNER_KEY = "ifed.onboarding.dashboardBanner.dismissed";

const SECTIONS = [
  {
    to: "/app/economic",
    icon: Globe2,
    eyebrow: "Stage 01",
    title: "Economic Analysis",
  },
  {
    to: "/app/sector",
    icon: Building2,
    eyebrow: "Stage 02",
    title: "Sector Analysis",
  },
  {
    to: "/app/industry",
    icon: Layers,
    eyebrow: "Stage 03",
    title: "Industry Analysis",
  },
  {
    to: "/app/comparative",
    icon: BarChart3,
    eyebrow: "Stage 04",
    title: "Comparative Stock Analysis",
  },
  {
    to: "/app/individual",
    icon: LineChart,
    eyebrow: "Stage 05",
    title: "Individual Stock Analysis",
  },
];

export function DashboardPage() {
  const user = useQuery(api.auth.loggedInUser);

  return (
    <div>
      <SectionHeader
        eyebrow="Workspace"
        title={user?.email ? "Welcome back." : "Welcome."}
        subtitle="Five stages of analysis, all wired into financials.db and FRED. Everything you write is saved to your account."
        actions={
          <div className="flex items-center gap-3">
            {/* Admin-only data ingestion, dev builds only. On the public site
                the backend admin routes are token-gated (403), so this is hidden
                rather than shown as a button that always errors. */}
            {import.meta.env.DEV && (
              <div className="flex items-center gap-1">
                <DailyUpdateButton />
                <HelpBadge topic="refreshData" />
              </div>
            )}
          </div>
        }
      />

      <GettingStarted />

      <QuoteOfTheDay />

      <PolicyCard />

      <div className="mb-6">
        <PrinciplesBlock topic="workspace" />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3" data-tour="dash-stages">
        {SECTIONS.map((section) => (
          <Link
            key={section.to}
            to={section.to}
            className="group panel p-4 transition-colors hover:border-gold/40 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-gold/60"
          >
            <div className="flex items-start justify-between mb-3">
              <div className="w-8 h-8 rounded-sm bg-gold/10 flex items-center justify-center text-gold group-hover:bg-gold group-hover:text-ink-800 transition-colors">
                <section.icon className="w-4 h-4" strokeWidth={1.75} />
              </div>
              <ArrowUpRight className="w-4 h-4 text-white/55 group-hover:text-gold transition-colors" />
            </div>
            <p className="eyebrow mb-1">{section.eyebrow}</p>
            <h2 className="text-base font-semibold text-white group-hover:text-gold transition-colors">
              {section.title}
            </h2>
          </Link>
        ))}
      </div>
    </div>
  );
}

function GettingStarted() {
  const [dismissed, setDismissed] = useState<boolean>(() => {
    try {
      return localStorage.getItem(BANNER_KEY) === "1";
    } catch {
      return false;
    }
  });

  if (dismissed) return null;

  const dismiss = () => {
    try {
      localStorage.setItem(BANNER_KEY, "1");
    } catch {
      // storage unavailable; the banner just won't stay dismissed
    }
    setDismissed(true);
  };

  return (
    <div
      className="panel p-4 mb-4 flex flex-wrap items-center justify-between gap-3"
    >
      <div className="flex items-start gap-3">
        <div className="w-8 h-8 rounded-sm bg-gold/10 flex items-center justify-center text-gold shrink-0">
          <Compass className="w-4 h-4" strokeWidth={1.75} aria-hidden="true" />
        </div>
        <div>
          <p className="text-sm font-semibold text-white">
            New here? Start with a quick tour
          </p>
          <p className="text-sm text-white/55 mt-0.5">
            A one-minute walk through the workspace, or read the plain-language guide.
          </p>
        </div>
      </div>
      <div className="flex items-center gap-2.5">
        <button type="button" onClick={() => startWelcomeTour()} className="btn-gold px-3 py-1.5 text-xs">
          <Compass className="w-4 h-4" aria-hidden="true" />
          Take the tour
        </button>
        <Link to="/app/guide" className="btn-outline px-3 py-1.5 text-xs">
          <BookOpen className="w-4 h-4" aria-hidden="true" />
          How it works
        </Link>
        <button
          type="button"
          onClick={dismiss}
          aria-label="Dismiss"
          className="p-1.5 rounded-sm text-white/55 hover:text-white transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-gold/60"
        >
          <X className="w-4 h-4" aria-hidden="true" />
        </button>
      </div>
    </div>
  );
}

function QuoteOfTheDay() {
  const quote = getQuoteOfTheDay();
  return (
    <div className="panel p-4 mb-4">
      <div>
        <p className="eyebrow mb-2 flex items-center gap-2">
          <span className="inline-block w-4 h-px bg-gold/60" />
          Quote of the day
        </p>
        <blockquote className="font-display text-lg text-white/90 leading-snug font-medium max-w-3xl">
          &ldquo;{quote.text}&rdquo;
        </blockquote>
        <p className="mt-2 text-sm text-gold font-medium">
          {quote.author}
          {quote.source && (
            <span className="text-white/55 font-normal italic"> · {quote.source}</span>
          )}
        </p>
      </div>
    </div>
  );
}

function DailyUpdateButton() {
  const [state, setState] = useState<DailyUpdateState | null>(null);
  const [polling, setPolling] = useState(false);

  useEffect(() => {
    let active = true;
    getDailyUpdateState().then((s) => {
      if (active) setState(s);
    });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (!polling) return;
    const id = window.setInterval(async () => {
      const s = await getDailyUpdateState();
      if (s) setState(s);
      if (s && !s.running) {
        setPolling(false);
        if (s.error || (s.result && s.result.exit !== 0)) {
          toast.error("Daily update finished with errors");
        } else if (s.result) {
          toast.success("Financial data refreshed");
        }
      }
    }, 2500);
    return () => window.clearInterval(id);
  }, [polling]);

  const handle = async () => {
    const res = await triggerDailyUpdate();
    if (!res) {
      toast.error("Couldn't reach API, is the FastAPI server running on :8000?");
      return;
    }
    setPolling(true);
    setState((prev) => (prev ? { ...prev, running: true } : prev));
    toast.message("Refreshing financials from yfinance...");
  };

  const running = state?.running || polling;

  return (
    <button
      onClick={handle}
      disabled={running}
      className="btn-outline"
      title="Run data/daily_update.py to pull new fiscal-year data from yfinance"
    >
      {running ? (
        <>
          <CircleDashed className="w-4 h-4 animate-spin" />
          Refreshing
        </>
      ) : state?.result?.exit === 0 ? (
        <>
          <Check className="w-4 h-4 text-gain-strong" />
          Refresh data
        </>
      ) : (
        <>
          <RefreshCw className="w-4 h-4" />
          Refresh data
        </>
      )}
    </button>
  );
}
