// Learn page Ask AI: saved chats. A chat is a title plus its messages; each
// message is one question and its answer. Every read and write is checked
// against the signed-in owner, and a chat or message of another user reads as
// missing.

import { internalMutation, mutation, query, type MutationCtx, type QueryCtx } from "./_generated/server";
import { v } from "convex/values";
import { getAuthUserId } from "@convex-dev/auth/server";
import { internal } from "./_generated/api";
import type { Doc, Id } from "./_generated/dataModel";

// Every text cap is in UTF-8 bytes, the unit Convex measures (1 MiB per document).
const MAX_TITLE_CHARS = 120;
const MAX_TITLE_BYTES = 480;
const MAX_QUESTION_BYTES = 100_000;
const MAX_LABEL_BYTES = 4_000;
const MAX_BOOK_NAME_BYTES = 1_200;
const MAX_ERROR_BYTES = 8_000;
// One message document (question + answer + the rest) stays under this.
const MAX_MESSAGE_BYTES = 900_000;
// Room for ids, status and field names.
const MESSAGE_OVERHEAD_BYTES = 1_000;
const ANSWER_TRIMMED_NOTE = "\n\n(The answer was too long to save in full.)";
const LIST_LIMIT = 200;
const MAX_MESSAGES_PER_CHAT = 200;
const MAX_CHATS_PER_USER = 1_000;
const DELETE_BATCH = 200;

const encoder = new TextEncoder();

function byteLength(s: string): number {
  return encoder.encode(s).length;
}

function codePointBytes(cp: number): number {
  return cp < 0x80 ? 1 : cp < 0x800 ? 2 : cp < 0x10000 ? 3 : 4;
}

/** First `maxBytes` UTF-8 bytes of `s`, never splitting a code point. */
function truncateBytes(s: string, maxBytes: number): string {
  if (maxBytes <= 0) return "";
  if (s.length <= maxBytes / 3) return s; // every UTF-16 unit is at most 3 bytes
  let bytes = 0;
  let end = 0;
  for (const ch of s) {
    const b = codePointBytes(ch.codePointAt(0)!);
    if (bytes + b > maxBytes) return s.slice(0, end);
    bytes += b;
    end += ch.length;
  }
  return s;
}

/** First `maxChars` code points of `s`, never splitting a surrogate pair. */
function truncateChars(s: string, maxChars: number): string {
  if (s.length <= maxChars) return s;
  return Array.from(s).slice(0, maxChars).join("");
}

async function requireUser(ctx: QueryCtx | MutationCtx): Promise<Id<"users">> {
  const userId = await getAuthUserId(ctx);
  if (!userId) throw new Error("Not authenticated");
  return userId;
}

async function requireChat(ctx: QueryCtx | MutationCtx, chatId: Id<"learnChats">, userId: Id<"users">): Promise<Doc<"learnChats">> {
  const chat = await ctx.db.get(chatId);
  if (!chat || chat.userId !== userId) throw new Error("Chat not found");
  return chat;
}

async function requireMessage(
  ctx: MutationCtx,
  messageId: Id<"learnChatMessages">,
  userId: Id<"users">,
): Promise<Doc<"learnChatMessages">> {
  const m = await ctx.db.get(messageId);
  if (!m || m.userId !== userId) throw new Error("Message not found");
  return m;
}

function cleanTitle(title: string): string {
  const t = truncateBytes(truncateChars(title.replace(/\s+/g, " ").trim(), MAX_TITLE_CHARS), MAX_TITLE_BYTES);
  return t || "New chat";
}

/** The caller's chats, newest first. With `search`, the chats whose title matches. */
export const listChats = query({
  args: { search: v.optional(v.string()) },
  handler: async (ctx, args) => {
    const userId = await getAuthUserId(ctx);
    if (!userId) return [];
    const term = truncateChars((args.search ?? "").trim(), 200);
    const chats = term
      ? await ctx.db
          .query("learnChats")
          .withSearchIndex("search_title", (q) => q.search("title", term).eq("userId", userId))
          .take(LIST_LIMIT)
      : await ctx.db
          .query("learnChats")
          .withIndex("by_user_updated", (q) => q.eq("userId", userId))
          .order("desc")
          .take(LIST_LIMIT);
    return chats.map((c) => ({ _id: c._id, title: c.title, mode: c.mode, updatedAt: c.updatedAt }));
  },
});

/** One chat and its messages, oldest first. Null (not throw) for a stale or foreign id. */
export const getChat = query({
  args: { chatId: v.id("learnChats") },
  handler: async (ctx, args) => {
    const userId = await getAuthUserId(ctx);
    if (!userId) return null;
    const chat = await ctx.db.get(args.chatId);
    if (!chat || chat.userId !== userId) return null;
    const messages = await ctx.db
      .query("learnChatMessages")
      .withIndex("by_chat", (q) => q.eq("chatId", args.chatId))
      .take(MAX_MESSAGES_PER_CHAT);
    return {
      _id: chat._id,
      title: chat.title,
      mode: chat.mode,
      messages: messages.map((m) => ({
        _id: m._id,
        question: m.question,
        label: m.label,
        bookName: m.bookName,
        status: m.status,
        answer: m.answer,
        error: m.error,
      })),
    };
  },
});

export const createChat = mutation({
  args: { title: v.string(), tutor: v.optional(v.boolean()) },
  handler: async (ctx, args) => {
    const userId = await requireUser(ctx);
    const existing = await ctx.db
      .query("learnChats")
      .withIndex("by_user_updated", (q) => q.eq("userId", userId))
      .take(MAX_CHATS_PER_USER + 1);
    if (existing.length >= MAX_CHATS_PER_USER) {
      throw new Error("You have reached 1,000 saved chats. Delete some to start a new one.");
    }
    const now = Date.now();
    return ctx.db.insert("learnChats", {
      userId,
      title: cleanTitle(args.title),
      ...(args.tutor ? { mode: "tutor" as const } : {}),
      createdAt: now,
      updatedAt: now,
    });
  },
});

export const renameChat = mutation({
  args: { chatId: v.id("learnChats"), title: v.string() },
  handler: async (ctx, args) => {
    const userId = await requireUser(ctx);
    await requireChat(ctx, args.chatId, userId);
    await ctx.db.patch(args.chatId, { title: cleanTitle(args.title) });
  },
});

/** Turn the Socratic tutor on or off for a chat. */
export const setChatMode = mutation({
  args: { chatId: v.id("learnChats"), tutor: v.boolean() },
  handler: async (ctx, args) => {
    const userId = await requireUser(ctx);
    await requireChat(ctx, args.chatId, userId);
    await ctx.db.patch(args.chatId, { mode: args.tutor ? ("tutor" as const) : undefined });
  },
});

/** Delete up to DELETE_BATCH messages of a chat; schedule another batch if more remain. */
async function deleteMessagesBatch(ctx: MutationCtx, chatId: Id<"learnChats">): Promise<void> {
  const batch = await ctx.db
    .query("learnChatMessages")
    .withIndex("by_chat", (q) => q.eq("chatId", chatId))
    .take(DELETE_BATCH + 1);
  for (const m of batch.slice(0, DELETE_BATCH)) await ctx.db.delete(m._id);
  if (batch.length > DELETE_BATCH) {
    await ctx.scheduler.runAfter(0, internal.learnChats.deleteChatBatch, { chatId });
  }
}

/** The chat row goes first (hidden from listChats at once); its messages go in batches. */
export const deleteChat = mutation({
  args: { chatId: v.id("learnChats") },
  handler: async (ctx, args) => {
    const userId = await requireUser(ctx);
    await requireChat(ctx, args.chatId, userId);
    await ctx.db.delete(args.chatId);
    await deleteMessagesBatch(ctx, args.chatId);
  },
});

/** Deletes the remaining messages of a chat whose row is already gone. */
export const deleteChatBatch = internalMutation({
  args: { chatId: v.id("learnChats") },
  handler: async (ctx, args) => {
    await deleteMessagesBatch(ctx, args.chatId);
  },
});

/** Save a question as it is sent ("loading" until finishMessage). */
export const addMessage = mutation({
  args: {
    chatId: v.id("learnChats"),
    question: v.string(),
    label: v.optional(v.string()),
    bookName: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    const userId = await requireUser(ctx);
    await requireChat(ctx, args.chatId, userId);
    if (byteLength(args.question) > MAX_QUESTION_BYTES) throw new Error("This question is too long to save.");
    const count = (
      await ctx.db
        .query("learnChatMessages")
        .withIndex("by_chat", (q) => q.eq("chatId", args.chatId))
        .take(MAX_MESSAGES_PER_CHAT + 1)
    ).length;
    if (count >= MAX_MESSAGES_PER_CHAT) throw new Error("This chat is full. Start a new chat.");
    const id = await ctx.db.insert("learnChatMessages", {
      userId,
      chatId: args.chatId,
      question: args.question,
      ...(args.label ? { label: truncateBytes(args.label, MAX_LABEL_BYTES) } : {}),
      ...(args.bookName ? { bookName: truncateBytes(args.bookName, MAX_BOOK_NAME_BYTES) } : {}),
      status: "loading",
    });
    await ctx.db.patch(args.chatId, { updatedAt: Date.now() });
    return id;
  },
});

/** The answer, trimmed so the whole message document stays under MAX_MESSAGE_BYTES. */
function fitAnswer(m: Doc<"learnChatMessages">, answer: string): string {
  const used =
    byteLength(m.question) + byteLength(m.label ?? "") + byteLength(m.bookName ?? "") + MESSAGE_OVERHEAD_BYTES;
  const budget = MAX_MESSAGE_BYTES - used;
  if (byteLength(answer) <= budget) return answer;
  return truncateBytes(answer, budget - byteLength(ANSWER_TRIMMED_NOTE)) + ANSWER_TRIMMED_NOTE;
}

/** Store the answer (or the error) for a question saved by addMessage. */
export const finishMessage = mutation({
  args: {
    messageId: v.id("learnChatMessages"),
    answer: v.optional(v.string()),
    error: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    const userId = await requireUser(ctx);
    const m = await requireMessage(ctx, args.messageId, userId);
    if (args.answer !== undefined) {
      await ctx.db.patch(m._id, { status: "done", answer: fitAnswer(m, args.answer), error: undefined });
    } else {
      await ctx.db.patch(m._id, { status: "error", error: truncateBytes(args.error ?? "Request failed", MAX_ERROR_BYTES) });
    }
    // The chat may have been deleted while the answer was streaming.
    if (await ctx.db.get(m.chatId)) await ctx.db.patch(m.chatId, { updatedAt: Date.now() });
  },
});

/** Remove one message (Retry, Edit and resend, Send again). */
export const deleteMessage = mutation({
  args: { messageId: v.id("learnChatMessages") },
  handler: async (ctx, args) => {
    const userId = await requireUser(ctx);
    const m = await requireMessage(ctx, args.messageId, userId);
    await ctx.db.delete(m._id);
  },
});
