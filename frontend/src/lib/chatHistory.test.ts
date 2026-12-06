import { describe, expect, it } from "vitest";
import { chatTitle, groupChats, INTERRUPTED, restoreMessages } from "./chatHistory";

describe("chatTitle", () => {
  it("keeps a short question on one line", () => {
    expect(chatTitle("  What is\n WACC?  ")).toBe("What is WACC?");
  });

  it("cuts a long question at a word", () => {
    const t = chatTitle("Explain how the geometric mean differs from the arithmetic mean for volatile funds");
    expect(t.endsWith("...")).toBe(true);
    expect(t.length).toBeLessThanOrEqual(63);
    expect(t).not.toMatch(/\s\.\.\.$/);
  });

  it("falls back to New chat for an empty question", () => {
    expect(chatTitle("   ")).toBe("New chat");
  });
});

describe("restoreMessages", () => {
  const stored = [
    { _id: "a", question: "Q1", status: "done" as const, answer: "A1" },
    { _id: "b", question: "Q2", status: "loading" as const },
    { _id: "c", question: "Q3", status: "error" as const, error: "Timeout" },
  ];

  it("shows a loading message the page is not waiting for as interrupted", () => {
    const out = restoreMessages(stored, new Set());
    expect(out.map((m) => m.status)).toEqual(["done", "error", "error"]);
    expect(out[1].error).toBe(INTERRUPTED);
    expect(out[2].error).toBe("Timeout");
    expect(out[0]).toMatchObject({ answer: "A1", dbId: "a" });
  });

  it("keeps a loading message the page is still waiting for", () => {
    expect(restoreMessages(stored, new Set(["b"]))[1].status).toBe("loading");
  });
});

describe("groupChats", () => {
  const now = new Date(2026, 10, 13, 15, 0);
  const at = (d: number, h = 12) => new Date(2026, 10, d, h).getTime();

  it("puts each chat in its date band, in order", () => {
    const chats = [
      { id: 1, updatedAt: at(13, 9) },
      { id: 2, updatedAt: at(12) },
      { id: 3, updatedAt: at(9) },
      { id: 4, updatedAt: at(1) },
      { id: 5, updatedAt: new Date(2026, 5, 1).getTime() },
    ];
    expect(groupChats(chats, now).map((g) => [g.label, g.chats.map((c) => c.id)])).toEqual([
      ["Today", [1]],
      ["Yesterday", [2]],
      ["Previous 7 days", [3]],
      ["Previous 30 days", [4]],
      ["Older", [5]],
    ]);
  });

  it("drops empty bands", () => {
    expect(groupChats([{ updatedAt: at(13) }], now).map((g) => g.label)).toEqual(["Today"]);
  });
});
