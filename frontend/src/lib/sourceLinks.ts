// Source links in AI answers, LOCAL site only (rag/sources.py).
// The AI writes a tag such as [S:bcd] after a point it took from a vault book.
// Markdown shows the tag as a link to the book and its pages; a click opens the
// source sidebar (SourcePanel), which shows the passage inside its chapter and
// the exact PDF page. The live site has no /local routes, so every label fetch
// fails there and the tags render as nothing.

const AI_BASE = (import.meta.env.VITE_AI_BASE as string | undefined) ?? "http://localhost:3001";

export const SOURCE_TAG_RE = /\[S:([a-z]{1,7})\]/g;

export interface SourceLabel {
  tag: string;
  book: string;
  chapter: string;
  pages: string;
}

export interface SourceDetail {
  tag: string;
  book: string;
  chapter: string;
  pageStart: number | null;
  pageEnd: number | null;
  /** The PDF page that holds the passage, when the book's PDF is on this computer. */
  page: number | null;
  passage: string;
  /** The chapter note; empty when the passage could not be found in it. */
  text: string;
  start: number;
  end: number;
}

/** Answer text with the source tags removed, for copying. */
export function stripSourceTags(text: string): string {
  return text.replace(/ ?\[S:[a-z]{1,7}\]/g, "");
}

// --- labels, fetched in one batch per render pass --------------------------
const labels = new Map<string, SourceLabel | null>();
const waiting = new Map<string, ((l: SourceLabel | null) => void)[]>();
let queued: string[] = [];
let timer: ReturnType<typeof setTimeout> | null = null;

async function flush(): Promise<void> {
  const tags = queued.splice(0, queued.length);
  if (timer) clearTimeout(timer);
  timer = null;
  if (tags.length === 0) return;
  let found: SourceLabel[] = [];
  // Only an answer from the server is cached; a failed request (server
  // restarting, timeout) lets the next render try again.
  let answered = false;
  try {
    const res = await fetch(`${AI_BASE}/local/sources?tags=${tags.join(",")}`, { signal: AbortSignal.timeout(10_000) });
    if (res.ok) {
      const data = (await res.json()) as { sources?: unknown };
      found = Array.isArray(data.sources) ? (data.sources as SourceLabel[]) : [];
      answered = true;
    }
  } catch {
    // live site or server down: the tags show as nothing
  }
  for (const tag of tags) {
    const label = found.find((f) => f && f.tag === tag) ?? null;
    if (answered) labels.set(tag, label);
    for (const done of waiting.get(tag) ?? []) done(label);
    waiting.delete(tag);
  }
}

/** The book label of a tag (null: unknown or not on the local site). */
export function sourceLabel(tag: string): Promise<SourceLabel | null> {
  if (labels.has(tag)) return Promise.resolve(labels.get(tag) ?? null);
  return new Promise((resolve) => {
    const list = waiting.get(tag);
    if (list) {
      list.push(resolve);
      return;
    }
    waiting.set(tag, [resolve]);
    queued.push(tag);
    // 50 tags per request, the server's own cap.
    if (queued.length >= 50) void flush();
    else if (!timer) timer = setTimeout(() => void flush(), 40);
  });
}

/** A label already fetched, for the first render. */
export function cachedSourceLabel(tag: string): SourceLabel | null | undefined {
  return labels.get(tag);
}

export async function fetchSourceDetail(tag: string, signal?: AbortSignal): Promise<SourceDetail> {
  const res = await fetch(`${AI_BASE}/local/source/${encodeURIComponent(tag)}`, { signal });
  if (!res.ok) throw new Error(res.status === 404 ? "This source is not in the library." : `Source lookup failed (${res.status}).`);
  return (await res.json()) as SourceDetail;
}

// --- the open source sidebar -----------------------------------------------
let openTag: string | null = null;
const listeners = new Set<() => void>();

export function openSource(tag: string): void {
  openTag = tag;
  for (const l of listeners) l();
}

export function closeSource(): void {
  openTag = null;
  for (const l of listeners) l();
}

export function getOpenSource(): string | null {
  return openTag;
}

export function subscribeSource(listener: () => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

/** Short page text for a link: "p. 70-97" or "p. 21". */
export function pagesText(pages: string): string {
  return pages ? `p. ${pages}` : "";
}
