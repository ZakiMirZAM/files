// Learn page Ask AI: pure helpers for saved chats (convex/learnChats.ts).

/** A chat's first title: the first question, one line, cut at a word near 60 characters. */
export function chatTitle(text: string): string {
  let t = text.replace(/\s+/g, " ").trim();
  if (t.length > 60) t = t.slice(0, 60).replace(/\s+\S*$/, "") + "...";
  return t || "New chat";
}

export interface StoredMessage {
  _id: string;
  question: string;
  label?: string;
  bookName?: string;
  status: "loading" | "done" | "error";
  answer?: string;
  error?: string;
}

export interface RestoredMessage {
  question: string;
  label?: string;
  bookName?: string;
  status: "loading" | "done" | "error";
  answer?: string;
  error?: string;
  dbId: string;
}

export const INTERRUPTED =
  "The page was reloaded or closed before the answer arrived, so the answer was lost. Send the question again.";

/**
 * Stored messages as the chat shows them. A message still "loading" that this
 * page is not waiting for was cut off by a reload, so it shows as interrupted.
 */
export function restoreMessages(stored: StoredMessage[], waitingFor: ReadonlySet<string>): RestoredMessage[] {
  return stored.map((m) => {
    const base = { question: m.question, label: m.label, bookName: m.bookName, dbId: m._id };
    if (m.status === "loading" && !waitingFor.has(m._id)) return { ...base, status: "error", error: INTERRUPTED };
    if (m.status === "done") return { ...base, status: "done", answer: m.answer ?? "" };
    if (m.status === "error") return { ...base, status: "error", error: m.error ?? "Request failed" };
    return { ...base, status: "loading" };
  });
}

export interface ChatGroup<T> {
  label: string;
  chats: T[];
}

/** Chats (newest first) grouped as Today, Yesterday, Previous 7 days, Previous 30 days, Older. */
export function groupChats<T extends { updatedAt: number }>(chats: T[], now: Date = new Date()): ChatGroup<T>[] {
  const day = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
  const DAY = 86_400_000;
  const bands: [string, number][] = [
    ["Today", day],
    ["Yesterday", day - DAY],
    ["Previous 7 days", day - 7 * DAY],
    ["Previous 30 days", day - 30 * DAY],
    ["Older", -Infinity],
  ];
  const groups: ChatGroup<T>[] = bands.map(([label]) => ({ label, chats: [] }));
  for (const c of chats) {
    const i = bands.findIndex(([, from]) => c.updatedAt >= from);
    groups[i].chats.push(c);
  }
  return groups.filter((g) => g.chats.length > 0);
}
