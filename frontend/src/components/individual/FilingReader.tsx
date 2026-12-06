import { useEffect, useState } from "react";
import { useConvexAuth, useMutation, useQuery } from "convex/react";
import { Download, ExternalLink, Loader2, NotebookPen, X } from "lucide-react";
import { api } from "../../../convex/_generated/api";
import type { Id } from "../../../convex/_generated/dataModel";
import { cn } from "../../lib/cn";
import { API_BASE } from "../../lib/useResource";
import { NoteEditor } from "../notebook/NoteEditor";

/** Paper tones. Reports are bright white; a sepia filter on the frame tints
 *  every inline white cell too, which rewriting the report's colors cannot. */
const PAPERS = {
  white: { label: "White", filter: "none" },
  sepia: { label: "Sepia", filter: "sepia(0.45) brightness(0.96)" },
  deep: { label: "Deep sepia", filter: "sepia(0.8) brightness(0.88) contrast(0.95)" },
} as const;
type Paper = keyof typeof PAPERS;

const PAPER_KEY = "ifed.reader.paper";

function loadPaper(): Paper {
  try {
    const v = localStorage.getItem(PAPER_KEY);
    if (v && v in PAPERS) return v as Paper;
  } catch {
    /* storage blocked: default paper */
  }
  return "white";
}

interface FilingReaderProps {
  url: string;
  ticker: string;
  form: string;
  filingDate: string;
  title: string;
  onClose: () => void;
}

/**
 * Full-screen reader for one SEC filing (10-Q, 10-K): the report on the left,
 * the reader's notes on the right. Notes are ordinary Notebook notes, one per
 * filing, found by title.
 */
export function FilingReader({ url, ticker, form, filingDate, title, onClose }: FilingReaderProps) {
  const [paper, setPaper] = useState<Paper>(loadPaper);
  const [showNotes, setShowNotes] = useState(true);

  useEffect(() => {
    try {
      localStorage.setItem(PAPER_KEY, paper);
    } catch {
      /* storage blocked: choice lasts this session only */
    }
  }, [paper]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const src = `${API_BASE}/api/filing-document?url=${encodeURIComponent(url)}`;

  // LOCAL ONLY (the backend route answers only the local launcher's backend).
  const [pdfState, setPdfState] = useState<"idle" | "working" | "failed">("idle");
  const downloadPdf = async () => {
    setPdfState("working");
    try {
      const res = await fetch(`${API_BASE}/api/filing-pdf?url=${encodeURIComponent(url)}`);
      if (!res.ok) throw new Error(String(res.status));
      const href = URL.createObjectURL(await res.blob());
      const a = document.createElement("a");
      a.href = href;
      a.download = `${ticker} ${form} ${filingDate}.pdf`.replace(/[\\/:*?"<>|]/g, "-");
      a.click();
      URL.revokeObjectURL(href);
      setPdfState("idle");
    } catch {
      setPdfState("failed");
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex flex-col bg-[#0b0d10]" role="dialog" aria-label={title}>
      <header className="flex items-center justify-between gap-3 flex-wrap px-4 py-2.5 border-b border-gold/15">
        <h2 className="text-sm font-semibold text-white truncate min-w-0">{title}</h2>
        <div className="flex items-center gap-2 flex-wrap">
          <div className="flex rounded-sm border border-gold/25 overflow-hidden" role="group" aria-label="Page color">
            {(Object.keys(PAPERS) as Paper[]).map((p) => (
              <button
                key={p}
                onClick={() => setPaper(p)}
                aria-pressed={paper === p}
                className={cn(
                  "text-[0.72rem] px-2.5 py-1 transition-colors",
                  paper === p ? "bg-gold/20 text-gold" : "text-white/60 hover:text-gold",
                )}
              >
                {PAPERS[p].label}
              </button>
            ))}
          </div>
          <button
            onClick={() => setShowNotes((s) => !s)}
            aria-pressed={showNotes}
            className="inline-flex items-center gap-1 text-[0.72rem] px-2.5 py-1 rounded-sm border border-gold/25 text-white/70 hover:text-gold"
          >
            <NotebookPen className="w-3 h-3" /> Notes
          </button>
          {import.meta.env.DEV && (
            <button
              onClick={downloadPdf}
              disabled={pdfState === "working"}
              className="inline-flex items-center gap-1 text-[0.72rem] px-2.5 py-1 rounded-sm border border-gold/25 text-white/70 hover:text-gold disabled:opacity-60"
            >
              {pdfState === "working" ? <Loader2 className="w-3 h-3 animate-spin" /> : <Download className="w-3 h-3" />}
              {pdfState === "working" ? "Making PDF" : pdfState === "failed" ? "PDF failed, retry" : "PDF"}
            </button>
          )}
          <a
            href={url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 text-[0.72rem] text-white/50 hover:text-gold px-1"
          >
            <ExternalLink className="w-3 h-3" /> SEC
          </a>
          <button onClick={onClose} aria-label="Close reader" className="p-1 text-white/60 hover:text-white">
            <X className="w-4 h-4" />
          </button>
        </div>
      </header>

      <div className="flex-1 min-h-0 flex flex-col lg:flex-row">
        <iframe
          title={title}
          src={src}
          sandbox=""
          className="flex-1 min-h-[50vh] w-full bg-white"
          style={{ filter: PAPERS[paper].filter }}
        />
        {showNotes && (
          <aside className="lg:w-[420px] min-h-0 flex flex-col border-t lg:border-t-0 lg:border-l border-gold/15 p-3 overflow-y-auto">
            <FilingNotes noteTitle={`${ticker} ${form} ${filingDate}`} onHide={() => setShowNotes(false)} />
          </aside>
        )}
      </div>
    </div>
  );
}

/** The Notebook note titled for this filing; created on the first click. */
function FilingNotes({ noteTitle, onHide }: { noteTitle: string; onHide: () => void }) {
  const { isAuthenticated, isLoading } = useConvexAuth();
  const notes = useQuery(api.notes.listNotes, isAuthenticated ? {} : "skip");
  const createNote = useMutation(api.notes.createNote);
  const [createdId, setCreatedId] = useState<Id<"notes"> | null>(null);
  const [creating, setCreating] = useState(false);

  if (isLoading) return null;
  if (!isAuthenticated) {
    return <p className="text-sm text-white/55">Sign in to take notes on this report.</p>;
  }
  if (notes === undefined) return null;

  const noteId = createdId ?? notes.find((n) => n.title === noteTitle)?._id ?? null;
  if (noteId) return <NoteEditor key={noteId} noteId={noteId} onBack={onHide} />;

  const start = async () => {
    setCreating(true);
    try {
      setCreatedId(await createNote({ title: noteTitle }));
    } finally {
      setCreating(false);
    }
  };

  return (
    <div className="text-sm text-white/65 space-y-3">
      <p>Your notes on this report save to the Notebook as "{noteTitle}".</p>
      <button
        onClick={start}
        disabled={creating}
        className="text-[0.75rem] font-medium px-3 py-1.5 rounded-sm border border-gold/30 text-gold/90 hover:bg-gold/10"
      >
        Start notes
      </button>
    </div>
  );
}
