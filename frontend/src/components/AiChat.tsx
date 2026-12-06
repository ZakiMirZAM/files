// The chat body of the AI sidebar (chat mode). The reader types any question
// about the app or the page in view; each one goes through the same /ask route
// and the same per-minute budget as every "Explain using AI" button. Mounted
// for the life of the panel and only hidden in the other modes, so the
// conversation survives closing the panel or opening an explain answer.
// On the Learn page and in the sidebar chat (`persist`), every question and answer is also saved to the
// account (convex/learnChats.ts), so a reload or a tab switch keeps the chat.
import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { useMutation, useQuery } from "convex/react";
import { Check, Copy, Pencil, Plus, RefreshCw, RotateCcw, Send, Trash2 } from "lucide-react";
import { api } from "../../convex/_generated/api";
import type { Id } from "../../convex/_generated/dataModel";
import { chatTitle, INTERRUPTED, restoreMessages } from "../lib/chatHistory";
import { Markdown } from "./Markdown";
import { askQuestion } from "../lib/aiApi";
import { stripSourceTags } from "../lib/sourceLinks";
import { getPageAiContext } from "../lib/aiContextStore";
import { budgetWaitMessage, secondsUntilAllowed, subscribeAskBudget } from "../lib/askBudget";
import { chatDataContext, pageNameFromTitle, type ChatTurn } from "../lib/chatContext";
import { cn } from "../lib/cn";
import { getAiModel, setAiModel, subscribeAiModel, type AiModelChoice } from "../lib/aiModelStore";
import { getOpenAi, subscribeAi } from "../lib/aiPanelStore";
import { askLocal, type BookSource } from "../lib/localAi";
import { matchBooks, mentionAt, type LocalBook } from "../lib/localBooks";
import { BookPicker, bookLabel, useLocalShelf } from "./learn/BookPicker";

/**
 * The text inserted for an @-mention: a readable title. Download-site prefixes
 * (dokumen.pub_, OceanofPDF, pdfcoffee.com_) go, dashes and underscores become
 * spaces, and the title is cut at a word near 50 characters.
 */
export function mentionLabel(b: { name: string }): string {
  let t = bookLabel(b.name)
    .replace(/^(_?oceanofpdf[._]?com_?|dokumen\.pub_|pdfcoffee\.com_|\d{6,}[-_ ])/i, "")
    .split(/ -- /)[0]
    .replace(/[_-]+/g, " ")
    .replace(/\s+/g, " ")
    .trim();
  if (t.length > 50) t = t.slice(0, 50).replace(/\s+\S*$/, "");
  return t || bookLabel(b.name).slice(0, 50);
}

interface ChatMessage {
  id: number;
  question: string;
  /** Shown in place of a long question (the test results sent to the tutor). */
  label?: string;
  /** Set when the question went to the local book AI. */
  bookName?: string;
  status: "loading" | "done" | "error";
  answer?: string;
  error?: string;
  /** The saved copy of this message (Learn page saved chats). */
  dbId?: Id<"learnChatMessages">;
}

type ChatId = Id<"learnChats">;
type MessageId = Id<"learnChatMessages">;

/**
 * Saved message ids whose answers this page is still waiting for. Module level,
 * so a tab switch (which unmounts the chat) does not mark them interrupted; a
 * reload empties it, and then a "loading" message really was cut off.
 */
const waiting = new Set<string>();

/** Learn page Ask AI and the sidebar chat: the chat shown is a saved chat (null: a new chat, saved on its first question). */
export interface ChatPersistence {
  chatId: ChatId | null;
  onChatCreated: (chatId: ChatId) => void;
  onNewChat: () => void;
  /** Changes each time the chat list's "New chat" is clicked (the chat id may already be null). */
  newChatSignal?: number;
}

interface AiChatProps {
  /** True while the panel is in chat mode. */
  active: boolean;
  /**
   * The Learn page's Ask AI tab (study companion). On the local site every
   * question goes to the book AI, which reads the Books folder, the vault and
   * the web; the Opus/Haiku switch sits above the box. Ignores the sidebar's
   * open requests.
   */
  companion?: boolean;
  /**
   * Learn page Tests tab only: a finished test's results, sent once to the
   * Socratic tutor when the local AI is available. The chat then stays in
   * tutor mode, without the Ask/Tutor switch.
   */
  tutorSeed?: { key: string; label: string; question: string; book?: BookSource | null };
  /** Learn page Ask AI tab and the sidebar chat: save the chat to the account. */
  persist?: ChatPersistence;
}

/** Learn page Ask AI tab, local site only: a normal answer or the Socratic tutor. */
function ModeSwitch({ tutor, onChange, disabled }: { tutor: boolean; onChange: (t: boolean) => void; disabled: boolean }) {
  return (
    <div className="inline-flex rounded-sm border border-gold/20 text-xs overflow-hidden" role="group" aria-label="Chat mode">
      {[false, true].map((t) => (
        <button
          key={String(t)}
          type="button"
          onClick={() => onChange(t)}
          disabled={disabled}
          aria-pressed={tutor === t}
          title={t ? "Tutor: teaches you by asking questions, one at a time, and tracks your level" : "Ask: answers your question directly"}
          className={cn(
            "px-2.5 py-1 transition-colors disabled:opacity-50",
            tutor === t ? "bg-gold/15 text-gold" : "text-white/50 hover:text-white",
          )}
        >
          {t ? "Tutor" : "Ask"}
        </button>
      ))}
    </div>
  );
}

function ModelSwitch() {
  const model = useSyncExternalStore(subscribeAiModel, getAiModel);
  return (
    <div className="inline-flex rounded-sm border border-gold/20 text-xs overflow-hidden" role="group" aria-label="AI model">
      {(["opus", "haiku"] as AiModelChoice[]).map((m) => (
        <button
          key={m}
          type="button"
          onClick={() => setAiModel(m)}
          aria-pressed={model === m}
          title={m === "opus" ? "Opus 5.5: deeper answers" : "Haiku 5.5: faster answers, for a quick conversation"}
          className={cn("px-2.5 py-1 transition-colors", model === m ? "bg-gold/15 text-gold" : "text-white/50 hover:text-white")}
        >
          {m === "opus" ? "Opus 5.5" : "Haiku 5.5"}
        </button>
      ))}
    </div>
  );
}

export function AiChat({ active, companion = false, tutorSeed, persist }: AiChatProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  // Saved chats (Learn page and sidebar chat; every hook runs, the query skips without `persist`).
  const stored = useQuery(api.learnChats.getChat, persist?.chatId ? { chatId: persist.chatId } : "skip");
  const createChat = useMutation(api.learnChats.createChat);
  const addMessage = useMutation(api.learnChats.addMessage);
  const finishMessage = useMutation(api.learnChats.finishMessage);
  const deleteMessage = useMutation(api.learnChats.deleteMessage);
  const setChatMode = useMutation(api.learnChats.setChatMode);
  /** Local message id -> its saved id (a promise: the save may still be on its way). */
  const dbIds = useRef(new Map<number, Promise<MessageId | null>>());
  /** The saved chat whose messages are in `messages` (null: a new chat). */
  const loadedFor = useRef<string | null>(null);
  /** A new chat still being created (its first question is on its way). */
  const pendingCreate = useRef<Promise<ChatId> | null>(null);
  /** Saved messages the reader removed (the delete may still be on its way). */
  const removed = useRef(new Set<string>());
  /** The latest `persist`, for promises that settle after a re-render. */
  const persistRef = useRef(persist);
  useEffect(() => {
    persistRef.current = persist;
  });
  const newSignal = useRef(persist?.newChatSignal);
  const [copied, setCopied] = useState<number | null>(null);
  const [draft, setDraft] = useState("");
  const nextId = useRef(0);
  const endRef = useRef<HTMLDivElement>(null);
  const logRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const seconds = useSyncExternalStore(subscribeAskBudget, () => secondsUntilAllowed());
  // Local site only: a book from the Books folder for the AI to read.
  const shelf = useLocalShelf();
  const [book, setBook] = useState<BookSource | null>(tutorSeed?.book ?? null);
  // Socratic tutor: only the Learn page (companion) on the local site.
  const [tutorPicked, setTutorPicked] = useState(false);
  const tutor = companion && shelf !== null && (tutorPicked || tutorSeed !== undefined);
  const seededKey = useRef<string | null>(null);
  const req = useSyncExternalStore(subscribeAi, getOpenAi);
  // @-mentions: books referenced in the text, and the list shown while typing one.
  const [mentioned, setMentioned] = useState<{ label: string; book: BookSource }[]>([]);
  const [mention, setMention] = useState<{ start: number; query: string } | null>(null);
  const [pick, setPick] = useState(0);
  const suggestions = shelf && mention ? matchBooks(shelf, mention.query) : [];

  // Opened from a test review: take its book and text.
  useEffect(() => {
    if (companion || req?.mode !== "chat") return;
    if (req.book) setBook(req.book);
    if (req.draft) setDraft(req.draft);
  }, [req?.id]); // eslint-disable-line react-hooks/exhaustive-deps

  // Saved chats: show the chosen chat once its messages arrive. A chat this page
  // just created is already on screen (loadedFor is set first), so it is not reloaded.
  useEffect(() => {
    if (!persist) return;
    const id = persist.chatId;
    if (id === loadedFor.current) return;
    // Another chat was opened: a new chat still being created stays saved but is not opened.
    pendingCreate.current = null;
    if (id === null) {
      loadedFor.current = null;
      setMessages([]);
      setMentioned([]);
      return;
    }
    if (stored === undefined) return;
    loadedFor.current = id;
    if (stored === null) {
      // Deleted, or not this user's chat: start a new one.
      loadedFor.current = null;
      setMessages([]);
      persist.onNewChat();
      return;
    }
    const map = new Map<number, Promise<MessageId | null>>();
    setMessages(
      restoreMessages(stored.messages, waiting).map((m) => {
        nextId.current += 1;
        const dbId = m.dbId as MessageId;
        map.set(nextId.current, Promise.resolve(dbId));
        return { id: nextId.current, question: m.question, label: m.label, bookName: m.bookName, status: m.status, answer: m.answer, error: m.error, dbId };
      }),
    );
    dbIds.current = map;
    setMentioned([]);
    setTutorPicked(stored.mode === "tutor");
  }, [persist?.chatId, stored]); // eslint-disable-line react-hooks/exhaustive-deps

  // The chat list's "New chat" while a new chat is already shown: start over.
  useEffect(() => {
    if (!persist || persist.newChatSignal === newSignal.current) return;
    newSignal.current = persist.newChatSignal;
    pendingCreate.current = null;
    loadedFor.current = null;
    setMessages([]);
    setMentioned([]);
  }, [persist?.newChatSignal]); // eslint-disable-line react-hooks/exhaustive-deps

  // A message still waiting when the chat was reopened (or shown as interrupted
  // because its answer had not been saved yet) gets its answer from the saved
  // copy once that arrives (the request that wrote it belongs to an earlier
  // mount). Saved messages not on screen (written by an earlier mount) are added.
  useEffect(() => {
    if (!persist || !stored || loadedFor.current !== stored._id || persist.chatId !== stored._id) return;
    setMessages((prev) => {
      const next = prev.map((m) => {
        const open = m.status === "loading" || (m.status === "error" && m.error === INTERRUPTED);
        if (!open || !m.dbId) return m;
        const s = stored.messages.find((x) => x._id === m.dbId);
        if (!s || s.status === "loading") return m;
        return s.status === "done"
          ? { ...m, status: "done" as const, answer: s.answer ?? "", error: undefined }
          : { ...m, status: "error" as const, error: s.error ?? "Request failed" };
      });
      // A question still being saved has no saved id yet: adding now would show it twice.
      if (prev.some((m) => m.status === "loading" && !m.dbId)) return next;
      const onScreen = new Set(prev.map((m) => m.dbId).filter(Boolean));
      const extra = stored.messages.filter((x) => !onScreen.has(x._id as MessageId) && !removed.current.has(x._id));
      if (extra.length === 0) return next;
      return [
        ...next,
        ...restoreMessages(extra, waiting).map((m) => {
          nextId.current += 1;
          return { id: nextId.current, question: m.question, label: m.label, bookName: m.bookName, status: m.status, answer: m.answer, error: m.error, dbId: m.dbId as MessageId };
        }),
      ];
    });
  }, [stored]); // eslint-disable-line react-hooks/exhaustive-deps

  /** Remove a message from the screen and from the saved chat. */
  const removeMessage = (m: ChatMessage) => {
    const saved = dbIds.current.get(m.id) ?? (m.dbId ? Promise.resolve(m.dbId) : null);
    dbIds.current.delete(m.id);
    if (m.dbId) removed.current.add(m.dbId);
    void saved
      ?.then((mid) => {
        if (!mid) return;
        removed.current.add(mid);
        return deleteMessage({ messageId: mid });
      })
      .catch(() => {});
    return messages.filter((x) => x.id !== m.id);
  };

  /** Books the question still mentions (an @-mention deleted from the text drops out). */
  const mentionedNow = (text: string) => mentioned.filter((m) => text.includes(`@${m.label}`)).map((m) => m.book);
  // The companion on the local site always uses the book AI (books + vault + web).
  const usesBooks = (companion && shelf !== null) || book !== null || mentionedNow(draft).length > 0;

  // A saved chat was picked and its messages have not arrived yet: nothing can be
  // sent (it would go to the new chat with the old chat's history).
  const switching = !!persist && persist.chatId !== null && persist.chatId !== loadedFor.current;
  const busy = switching || messages.some((m) => m.status === "loading");
  /** The messages on screen; none while another chat is opening, so two chats never mix. */
  const shown = switching ? [] : messages;
  // The local book AI has no shared per-minute budget; /ask keeps its own.
  const canSend = draft.trim().length > 0 && !busy && (usesBooks || seconds === 0);

  const onDraft = (value: string, caret: number) => {
    setDraft(value);
    const m = shelf ? mentionAt(value, caret) : null;
    setMention(m);
    setPick(0);
  };

  const choose = (b: LocalBook) => {
    if (!mention) return;
    const label = mentionLabel(b);
    const caret = inputRef.current?.selectionStart ?? draft.length;
    const next = `${draft.slice(0, mention.start)}@${label} ${draft.slice(caret)}`;
    setDraft(next);
    setMentioned((prev) => [...prev.filter((x) => x.book.id !== b.id), { label, book: { id: b.id, name: b.name } }]);
    setMention(null);
    requestAnimationFrame(() => {
      const pos = mention.start + label.length + 2;
      inputRef.current?.focus();
      inputRef.current?.setSelectionRange(pos, pos);
    });
  };

  // The test debrief sits inline on a long page: move only the chat box, never the window.
  const inline = tutorSeed !== undefined;

  useEffect(() => {
    if (active) inputRef.current?.focus({ preventScroll: inline });
  }, [active]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!active) return;
    if (inline) {
      const log = logRef.current;
      if (log) log.scrollTop = log.scrollHeight;
    } else {
      endRef.current?.scrollIntoView({ block: "end" });
    }
  }, [messages, active]); // eslint-disable-line react-hooks/exhaustive-deps

  const send = () => submit(draft.trim());

  /** `base`: the messages the question follows (Retry and Send again pass the list without the old copy). */
  const submit = (question: string, label?: string, base: ChatMessage[] = messages) => {
    if (!question || busy || (!usesBooks && seconds > 0)) return;
    const refs = mentionedNow(question);
    const history: ChatTurn[] = base
      .filter((m) => m.status === "done" && m.answer)
      .map((m) => ({ question: m.question, answer: m.answer! }));
    nextId.current += 1;
    const id = nextId.current;
    const names = [...(book ? [bookLabel(book.name)] : []), ...refs.map((b) => bookLabel(b.name))];
    const bookName = names.length > 1 ? `${names.length} books` : names[0] ?? (companion && shelf ? "your books, the library and the web" : undefined);
    setMessages([...base, { id, question, label, status: "loading", bookName }]);
    setDraft("");
    setMention(null);

    // Saved chats: save the question now (a new chat is created on its first
    // question), then the answer or the error when it arrives.
    let saved: Promise<MessageId | null> = Promise.resolve(null);
    if (persist) {
      const known = persist.chatId ?? (loadedFor.current as ChatId | null);
      let chat: Promise<ChatId>;
      if (known) chat = Promise.resolve(known);
      else if (pendingCreate.current) chat = pendingCreate.current; // a fast resend joins the chat being created
      else {
        const created = createChat({ title: chatTitle(label ?? question), tutor });
        pendingCreate.current = created;
        chat = created;
        created.then(
          (cid) => {
            // Open it only if the reader is still on this new chat; otherwise it stays saved, unopened.
            if (pendingCreate.current !== created) return;
            pendingCreate.current = null;
            const p = persistRef.current;
            if (!p || p.chatId !== null) return;
            loadedFor.current = cid;
            p.onChatCreated(cid);
          },
          () => {
            if (pendingCreate.current === created) pendingCreate.current = null;
          },
        );
      }
      saved = chat
        .then((cid) => addMessage({ chatId: cid, question, label, bookName }))
        .then((mid) => {
          waiting.add(mid);
          setMessages((prev) => prev.map((m) => (m.id === id ? { ...m, dbId: mid } : m)));
          return mid;
        })
        .catch(() => null); // signed out or offline: the chat still works, unsaved
      dbIds.current.set(id, saved);
    }

    const apply = (patch: Partial<ChatMessage>, record: { answer?: string; error?: string }) => {
      setMessages((prev) => prev.map((m) => (m.id === id ? { ...m, ...patch } : m)));
      void saved
        .then((mid) => {
          if (!mid) return;
          // The chat may have been reopened while this answer was on its way: update that copy too.
          setMessages((prev) => prev.map((m) => (m.dbId === mid && m.id !== id ? { ...m, ...patch } : m)));
          // Still "waiting" until the answer is saved, so a reopen meanwhile does not call it interrupted.
          return finishMessage({ messageId: mid, ...record }).finally(() => waiting.delete(mid));
        })
        .catch(() => {});
    };

    const settle = (p: Promise<string>) =>
      p.then(
        (answer) => apply({ status: "done", answer }, { answer }),
        (err: unknown) => {
          const error = err instanceof Error ? err.message : "Request failed";
          apply({ status: "error", error }, { error });
        },
      );

    if (book || refs.length > 0 || (companion && shelf)) {
      settle(askLocal({ question, book, books: refs, history, model: getAiModel(), ...(tutor ? { mode: "tutor" as const } : {}) }));
      return;
    }

    const pageCtx = getPageAiContext();
    settle(
      askQuestion({
        question,
        context: pageCtx.subjectKey ?? pageCtx.subject,
        section: pageCtx.section,
        // The Dashboard's tab title carries no section name, so fall back to the
        // route; the chat block (JSON) then always travels with the question.
        dataContext: chatDataContext(
          pageCtx,
          pageNameFromTitle(document.title) ?? window.location.pathname,
          history,
        ),
        model: getAiModel(),
      }).then((r) => r.text),
    );
  };

  // A finished test's results go to the tutor once, as soon as the local AI answers /local/status.
  useEffect(() => {
    if (!tutorSeed || !tutor || seededKey.current === tutorSeed.key) return;
    seededKey.current = tutorSeed.key;
    submit(tutorSeed.question, tutorSeed.label);
  }, [tutorSeed?.key, tutor]); // eslint-disable-line react-hooks/exhaustive-deps

  /** Put a failed question back in the box and drop it from the list. */
  const resend = (m: ChatMessage) => {
    const rest = removeMessage(m);
    // The test results (a labelled message) go again as they were; they are not for editing.
    if (m.label) {
      submit(m.question, m.label, rest);
      return;
    }
    setMessages(rest);
    setDraft(m.question);
    inputRef.current?.focus();
  };

  /** Ask the last question again for a new answer. */
  const retry = (m: ChatMessage) => {
    if (busy) return;
    submit(m.question, m.label, removeMessage(m));
  };

  /** Put the last question back in the box to change it; its answer goes. */
  const edit = (m: ChatMessage) => {
    if (busy) return;
    setMessages(removeMessage(m));
    setDraft(m.question);
    requestAnimationFrame(() => inputRef.current?.focus());
  };

  const copy = (m: ChatMessage) => {
    if (!m.answer) return;
    void navigator.clipboard?.writeText(stripSourceTags(m.answer)).then(() => {
      setCopied(m.id);
      setTimeout(() => setCopied((c) => (c === m.id ? null : c)), 1500);
    });
  };

  const newChat = () => {
    setMessages([]);
    setMentioned([]);
    if (persist) {
      setDraft("");
      loadedFor.current = null;
      pendingCreate.current = null;
      persist.onNewChat();
    }
  };

  /** Ask or Tutor: an open saved chat keeps the mode it was last used in. */
  const changeMode = (t: boolean) => {
    setTutorPicked(t);
    if (persist?.chatId) void setChatMode({ chatId: persist.chatId, tutor: t }).catch(() => {});
  };

  const onKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    // While the @-mention list is open, arrows move, Enter or Tab picks, Escape closes.
    if (suggestions.length > 0) {
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        setPick((i) => (i + (e.key === "ArrowDown" ? 1 : suggestions.length - 1)) % suggestions.length);
        return;
      }
      if ((e.key === "Enter" || e.key === "Tab") && !e.nativeEvent.isComposing) {
        e.preventDefault();
        choose(suggestions[Math.min(pick, suggestions.length - 1)]);
        return;
      }
      if (e.key === "Escape") {
        e.preventDefault();
        setMention(null);
        return;
      }
    }
    // isComposing: Enter that confirms an input-method candidate must not send.
    if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault();
      send();
    }
  };

  return (
    <div className={cn("flex-1 min-h-0 flex flex-col", !active && "hidden")}>
      <div ref={logRef} role="log" aria-live="polite" className="flex-1 overflow-y-auto px-4 py-4 space-y-6">
        {switching && (
          <div className="flex items-center gap-2.5 text-sm text-white/55 font-mono">
            <RefreshCw className="w-3.5 h-3.5 animate-spin" />
            Opening the chat…
          </div>
        )}

        {!switching && messages.length === 0 && (
          <p className="text-sm text-white/55 leading-relaxed">
            {tutor
              ? "Tutor mode. Name a topic (for example \"tutor me on WACC\"). The tutor first asks a few questions, one at a time, to find your level, then teaches by questions and tracks each subskill from 0 to 5. Type \"show progress\" at any time, or \"just tell me\" for a direct answer."
              : companion
              ? shelf
                ? "Your study companion. Ask about anything you are learning. The AI looks in your books, the library and the web, and checks its arithmetic. Type @ to point it at a specific book. Switch to Haiku for a quick conversation."
                : "Your study companion. Ask about anything you are learning; the AI uses the library and the web. Switch to Haiku for a quick conversation."
              : book
              ? `Ask anything about ${bookLabel(book.name)}. The AI reads the book on this computer before it answers.`
              : shelf
                ? "Ask anything about the app or the page you are on. Type @ to bring in a book from your Books folder; the AI then reads it before it answers."
                : "Ask anything about the app or the page you are on. The answer uses the figures on this page and your last three questions."}
          </p>
        )}

        {shown.map((m, i) => (
          <div key={m.id} className="space-y-3">
            <p className="ml-auto max-w-[85%] w-fit rounded-sm bg-gold/10 border border-gold/20 px-3 py-2 text-sm text-white whitespace-pre-wrap">
              {m.label ?? m.question}
            </p>

            {m.status === "loading" && (
              <div className="flex items-center gap-2.5 text-sm text-white/55 font-mono">
                <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                {m.bookName ? `Reading ${m.bookName}…` : "Researching the vault and web…"}
              </div>
            )}

            {m.status === "error" && (
              <div className="space-y-2">
                <p className="text-sm text-loss leading-relaxed">{m.error}</p>
                <button
                  type="button"
                  onClick={() => resend(m)}
                  className="btn-ghost inline-flex items-center gap-1.5 text-xs px-2.5 py-1.5"
                >
                  <RefreshCw className="w-3.5 h-3.5" /> {m.label ? "Send again" : "Edit and resend"}
                </button>
              </div>
            )}

            {m.status === "done" && m.answer && (
              <>
                <Markdown content={m.answer} />
                {persist && (
                <div className="flex flex-wrap items-center gap-3 text-[0.7rem] text-white/55">
                  <button type="button" onClick={() => copy(m)} className="inline-flex items-center gap-1 hover:text-white/75" title="Copy the answer">
                    {copied === m.id ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
                    {copied === m.id ? "Copied" : "Copy"}
                  </button>
                  {i === shown.length - 1 && (
                    <>
                      <button
                        type="button"
                        onClick={() => retry(m)}
                        disabled={busy}
                        className="inline-flex items-center gap-1 hover:text-white/75 disabled:opacity-40"
                        title="Ask the same question again for a new answer"
                      >
                        <RotateCcw className="w-3 h-3" /> Retry
                      </button>
                      {!m.label && (
                        <button
                          type="button"
                          onClick={() => edit(m)}
                          disabled={busy}
                          className="inline-flex items-center gap-1 hover:text-white/75 disabled:opacity-40"
                          title="Change the question and send it again"
                        >
                          <Pencil className="w-3 h-3" /> Edit question
                        </button>
                      )}
                    </>
                  )}
                </div>
                )}
              </>
            )}
          </div>
        ))}
        <div ref={endRef} />
      </div>

      <form
        className="shrink-0 border-t border-gold/15 px-4 py-3 space-y-2"
        onSubmit={(e) => {
          e.preventDefault();
          send();
        }}
      >
        {companion && (
          <div className="flex flex-wrap items-center gap-2">
            <ModelSwitch />
            {shelf && !tutorSeed && <ModeSwitch tutor={tutor} onChange={changeMode} disabled={busy} />}
          </div>
        )}
        {shelf && (
          <BookPicker
            books={shelf}
            value={book}
            compact
            disabled={busy}
            onChange={setBook}
          />
        )}
        {!usesBooks && seconds > 0 && <p className="text-[0.7rem] text-white/55">{budgetWaitMessage(seconds)}</p>}
        {suggestions.length > 0 && (
          <ul role="listbox" aria-label="Books" className="max-h-56 overflow-y-auto rounded-sm border border-gold/20 bg-ink-800">
            {suggestions.map((b, i) => (
              <li key={b.id} role="option" aria-selected={i === pick}>
                <button
                  type="button"
                  // mousedown keeps the textarea's caret, so the mention lands where it was typed
                  onMouseDown={(e) => {
                    e.preventDefault();
                    choose(b);
                  }}
                  className={cn(
                    "block w-full truncate px-3 py-2 text-left text-sm",
                    i === pick ? "bg-gold/10 text-gold" : "text-white/75 hover:bg-white/5",
                  )}
                  title={b.name}
                >
                  {bookLabel(b.name)}
                </button>
              </li>
            ))}
          </ul>
        )}
        <div className="flex items-end gap-2">
          <textarea
            ref={inputRef}
            value={draft}
            onChange={(e) => onDraft(e.target.value, e.target.selectionStart ?? e.target.value.length)}
            onKeyDown={onKeyDown}
            rows={2}
            placeholder={
              tutor
                ? "Your answer, or a topic to learn (type @ to reference a book)"
                : shelf
                  ? "Ask a question (type @ to reference a book)"
                  : "Ask a question"
            }
            aria-label="Your question"
            className="flex-1 resize-none rounded-sm bg-ink-800 border border-gold/15 px-3 py-2 text-sm text-white placeholder:text-white/30 focus:outline-none focus:border-gold/40 focus:ring-1 focus:ring-gold/60"
          />
          <button
            type="submit"
            disabled={!canSend}
            aria-label="Send"
            title="Send (Enter)"
            className="btn-ghost p-2 shrink-0 disabled:opacity-40 disabled:cursor-not-allowed"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>
        {shown.length > 0 && (
          <div className="flex flex-wrap items-center gap-4">
            {/* Tutor mode: the tutor holds the answer back until the reader asks for it. */}
            {tutor && (
              <button
                type="button"
                onClick={() => submit("Show me the answer to this question.")}
                disabled={busy}
                className="text-[0.7rem] text-gold/80 hover:text-gold underline underline-offset-2 decoration-gold/40 disabled:opacity-40"
              >
                Show the answer
              </button>
            )}
            <button
              type="button"
              onClick={newChat}
              disabled={busy}
              className="inline-flex items-center gap-1.5 text-[0.7rem] text-white/55 hover:text-white/70 disabled:opacity-40"
            >
              {persist ? <Plus className="w-3 h-3" /> : <Trash2 className="w-3 h-3" />} New chat
            </button>
          </div>
        )}
      </form>
    </div>
  );
}
