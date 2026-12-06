// Learn page Ask AI: the list of saved chats beside the chat (convex/learnChats.ts).
// New chat, search by title, newest first in date groups, rename and delete.

import { useEffect, useState } from "react";
import { useConvexAuth, useMutation, useQuery } from "convex/react";
import { Check, MessageSquare, Pencil, Plus, Search, Trash2, X } from "lucide-react";
import { api } from "../../../convex/_generated/api";
import type { Id } from "../../../convex/_generated/dataModel";
import { groupChats } from "../../lib/chatHistory";
import { cn } from "../../lib/cn";

type ChatId = Id<"learnChats">;

interface ChatListProps {
  selected: ChatId | null;
  onSelect: (chatId: ChatId) => void;
  onNew: () => void;
}

export function ChatList({ selected, onSelect, onNew }: ChatListProps) {
  const { isAuthenticated } = useConvexAuth();
  const [search, setSearch] = useState("");
  const [term, setTerm] = useState("");
  useEffect(() => {
    const t = setTimeout(() => setTerm(search.trim()), 250);
    return () => clearTimeout(t);
  }, [search]);
  const chats = useQuery(api.learnChats.listChats, isAuthenticated ? { search: term || undefined } : "skip");
  const renameChat = useMutation(api.learnChats.renameChat);
  const deleteChat = useMutation(api.learnChats.deleteChat);
  const [renaming, setRenaming] = useState<{ id: ChatId; title: string } | null>(null);
  const [confirmDelete, setConfirmDelete] = useState<ChatId | null>(null);

  const saveRename = () => {
    if (!renaming) return;
    const title = renaming.title.trim();
    setRenaming(null);
    if (title) void renameChat({ chatId: renaming.id, title }).catch(() => {});
  };

  const remove = (id: ChatId) => {
    setConfirmDelete(null);
    if (id === selected) onNew();
    void deleteChat({ chatId: id }).catch(() => {});
  };

  return (
    <div className="flex h-full min-h-0 flex-col">
      <div className="shrink-0 space-y-2 border-b border-gold/15 p-3">
        <button type="button" onClick={onNew} className="btn-ghost w-full justify-center gap-1.5 text-sm py-1.5">
          <Plus className="w-4 h-4" /> New chat
        </button>
        <label className="flex items-center gap-2 rounded-sm border border-gold/15 bg-ink-800 px-2 py-1.5 focus-within:border-gold/60 focus-within:ring-1 focus-within:ring-gold/60">
          <Search className="w-3.5 h-3.5 text-white/55 shrink-0" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search chats"
            aria-label="Search chats"
            className="w-full bg-transparent text-xs text-white placeholder:text-white/30 focus:outline-none"
          />
        </label>
      </div>

      <nav aria-label="Saved chats" className="flex-1 min-h-0 overflow-y-auto p-2">
        {!isAuthenticated ? (
          <p className="px-2 py-3 text-xs text-white/55 leading-relaxed">Sign in to save your chats.</p>
        ) : chats === undefined ? (
          <p className="px-2 py-3 text-xs text-white/55">Loading chats</p>
        ) : chats.length === 0 ? (
          <p className="px-2 py-3 text-xs text-white/55 leading-relaxed">
            {term ? "No chat title matches." : "Your chats appear here after the first question."}
          </p>
        ) : (
          groupChats(chats).map((g) => (
            <div key={g.label} className="mb-3">
              <p className="px-2 pb-1 text-[0.6875rem] uppercase tracking-wider text-white/55">{g.label}</p>
              <ul className="space-y-0.5">
                {g.chats.map((c) => (
                  <li key={c._id} className="group relative">
                    {renaming?.id === c._id ? (
                      <div className="flex items-center gap-1 px-1">
                        <input
                          autoFocus
                          value={renaming.title}
                          onChange={(e) => setRenaming({ id: c._id, title: e.target.value })}
                          onKeyDown={(e) => {
                            if (e.key === "Enter") saveRename();
                            if (e.key === "Escape") setRenaming(null);
                          }}
                          aria-label="Chat title"
                          className="w-full rounded-sm border border-gold/30 bg-ink-800 px-2 py-1 text-xs text-white focus:outline-none focus:border-gold/60 focus:ring-1 focus:ring-gold/60"
                        />
                        <button type="button" onClick={saveRename} aria-label="Save title" className="p-1 text-gold/80 hover:text-gold">
                          <Check className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    ) : confirmDelete === c._id ? (
                      <div className="flex items-center gap-2 rounded-sm bg-loss/10 px-2 py-1.5 text-xs">
                        <span className="flex-1 text-white/75">Delete this chat?</span>
                        <button type="button" onClick={() => remove(c._id)} className="text-loss-strong hover:underline">
                          Delete
                        </button>
                        <button type="button" onClick={() => setConfirmDelete(null)} aria-label="Cancel" className="text-white/50 hover:text-white">
                          <X className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    ) : (
                      <>
                        <button
                          type="button"
                          onClick={() => onSelect(c._id)}
                          aria-current={c._id === selected ? "page" : undefined}
                          title={c.title}
                          className={cn(
                            "flex w-full items-center gap-2 rounded-sm px-2 py-1.5 pr-14 text-left text-xs transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-gold/60",
                            c._id === selected ? "bg-gold/15 text-gold" : "text-white/70 hover:bg-white/5 hover:text-white",
                          )}
                        >
                          <MessageSquare className="w-3.5 h-3.5 shrink-0 opacity-60" />
                          <span className="truncate">{c.title}</span>
                        </button>
                        <div className="absolute right-1 top-1/2 hidden -translate-y-1/2 items-center gap-0.5 group-hover:flex group-focus-within:flex">
                          <button
                            type="button"
                            onClick={() => setRenaming({ id: c._id, title: c.title })}
                            aria-label={`Rename ${c.title}`}
                            className="p-1 text-white/55 hover:text-white"
                          >
                            <Pencil className="w-3 h-3" />
                          </button>
                          <button
                            type="button"
                            onClick={() => setConfirmDelete(c._id)}
                            aria-label={`Delete ${c.title}`}
                            className="p-1 text-white/55 hover:text-loss"
                          >
                            <Trash2 className="w-3 h-3" />
                          </button>
                        </div>
                      </>
                    )}
                  </li>
                ))}
              </ul>
            </div>
          ))
        )}
      </nav>
    </div>
  );
}
