// The Learn section (slices A4-A6): flashcard decks, the study schedule, tests,
// and the Ask AI study companion (the chat in companion mode).

import { Component, useState, type ReactNode } from "react";
import { cn } from "../lib/cn";
import { DecksTab } from "../components/learn/DecksTab";
import { StudyTab } from "../components/learn/StudyTab";
import { TestsTab } from "../components/learn/TestsTab";
import { ChatList } from "../components/learn/ChatList";
import { AiChat } from "../components/AiChat";
import type { Id } from "../../convex/_generated/dataModel";

/** The open saved chat, kept so a reload reopens it. */
const CHAT_KEY = "ifed.learn.chat";

function loadChat(): Id<"learnChats"> | null {
  try {
    const id = localStorage.getItem(CHAT_KEY);
    // Only something shaped like a Convex id; anything else starts a new chat.
    return id && /^[a-z0-9]{20,40}$/.test(id) ? (id as Id<"learnChats">) : null;
  } catch {
    return null;
  }
}

/**
 * Keeps one bad saved chat from taking down the Learn page: the Ask AI pane
 * shows a short message and a way back to a new chat.
 */
class ChatBoundary extends Component<{ children: ReactNode; onReset: () => void }, { failed: boolean }> {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  componentDidCatch(error: unknown) {
    console.error("[LearnPage] Ask AI crashed:", error);
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <div className="panel p-4 space-y-3">
        <p className="text-sm text-white/70">This chat could not be shown.</p>
        <button
          type="button"
          onClick={() => {
            this.props.onReset();
            this.setState({ failed: false });
          }}
          className="btn-ghost text-sm px-3 py-1.5"
        >
          Start a new chat
        </button>
      </div>
    );
  }
}

const TABS = [
  { key: "decks", label: "Decks" },
  { key: "study", label: "Study" },
  { key: "tests", label: "Tests" },
  { key: "ask", label: "Ask AI" },
] as const;

type TabKey = (typeof TABS)[number]["key"];
const TAB_KEY = "ifed.learn.tab";

function loadTab(): TabKey {
  try {
    const t = localStorage.getItem(TAB_KEY);
    return TABS.some((x) => x.key === t) ? (t as TabKey) : "decks";
  } catch {
    return "decks";
  }
}

export function LearnPage() {
  const [tab, setTab] = useState<TabKey>(loadTab);
  const choose = (t: TabKey) => {
    setTab(t);
    try {
      localStorage.setItem(TAB_KEY, t);
    } catch {
      // storage unavailable: the tab still switches for this visit
    }
  };
  const [chatId, setChatId] = useState<Id<"learnChats"> | null>(loadChat);
  const openChat = (id: Id<"learnChats"> | null) => {
    setChatId(id);
    try {
      if (id) localStorage.setItem(CHAT_KEY, id);
      else localStorage.removeItem(CHAT_KEY);
    } catch {
      // storage unavailable: the chat still opens for this visit
    }
  };
  // Bumped by the chat list's "New chat", which may be clicked while a new chat is already shown.
  const [newChatSignal, setNewChatSignal] = useState(0);
  const startNewChat = () => {
    openChat(null);
    setNewChatSignal((n) => n + 1);
  };

  return (
    <div className="space-y-4">
      <header className="border-b border-gold/15 pb-3">
        <p className="eyebrow mb-1">Learn</p>
        <h1 className="font-display text-2xl font-semibold text-white tracking-tight leading-tight">Learn</h1>
        <p className="text-sm text-white/55 mt-1.5">
          Study with flashcards and tests, and ask the AI about what you are learning.
        </p>
      </header>

      <div role="tablist" aria-label="Learn sections" className="flex flex-wrap gap-1 border-b border-gold/10">
        {TABS.map((t) => (
          <button
            key={t.key}
            type="button"
            role="tab"
            aria-selected={tab === t.key}
            onClick={() => choose(t.key)}
            className={cn(
              "px-3 py-2 text-[0.8125rem] font-medium -mb-px border-b-2 transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-gold/60",
              tab === t.key ? "border-gold text-gold" : "border-transparent text-white/55 hover:text-white",
            )}
          >
            {t.label}
          </button>
        ))}
      </div>

      <div role="tabpanel">
        {tab === "decks" && <DecksTab onStudy={() => choose("study")} />}
        {tab === "study" && <StudyTab />}
        {tab === "tests" && <TestsTab />}
        {tab === "ask" && (
          <ChatBoundary onReset={() => openChat(null)}>
            <div className="panel flex h-[calc(100vh-16rem)] min-h-[28rem] flex-col md:flex-row">
              <div className="max-h-48 shrink-0 border-b border-gold/15 md:max-h-none md:w-64 md:border-b-0 md:border-r">
                <ChatList selected={chatId} onSelect={openChat} onNew={startNewChat} />
              </div>
              <div className="flex min-h-0 min-w-0 flex-1 flex-col">
                <AiChat
                  active
                  companion
                  persist={{ chatId, onChatCreated: openChat, onNewChat: () => openChat(null), newChatSignal }}
                />
              </div>
            </div>
          </ChatBoundary>
        )}
      </div>
    </div>
  );
}
