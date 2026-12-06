// The reader's earlier conclusions, as the block carries them.
//
// Everything here is the pure half: the Convex read happens in React, at click
// time, and hands these rows over.

import { describe, expect, it } from "vitest";
import { decodeReasonedRating } from "../../components/ReasonedRating";
import {
  formatReaderNotes,
  isNoteQuestion,
  isSynthesis,
  labelFor,
  noteScopes,
  splitRating,
  type SavedAnswerRow,
} from "./readerNotes";

function row(
  section: string,
  questionId: string,
  answer: string,
  updatedAt = 0,
): SavedAnswerRow {
  return { section, scopeKey: "Semiconductors", questionId, answer, updatedAt };
}

describe("which saved answers are earlier conclusions", () => {
  it("keeps the connect decks, the economic verdict and the five forces", () => {
    expect(isNoteQuestion("economic", "econ.verdict.phase")).toBe(true);
    expect(isNoteQuestion("credit", "credit.connect.rates")).toBe(true);
    expect(isNoteQuestion("sector", "sec.connect.readings")).toBe(true);
    expect(isNoteQuestion("industry", "ind.connect.structure")).toBe(true);
    expect(isNoteQuestion("industry", "ind.forces.entry.rating")).toBe(true);
    expect(isNoteQuestion("comparative", "comp.connect.valuation")).toBe(true);
  });

  it("leaves out every other deck in the same scopes", () => {
    // The metric question banks, the integrity checks and the understanding
    // decks live under the same section and scope and would crowd out the
    // syntheses this is for.
    expect(isNoteQuestion("industry", "integrity-margin-drift")).toBe(false);
    expect(isNoteQuestion("industry", "ind.define.what")).toBe(false);
    expect(isNoteQuestion("economic", "econ.understand.regime")).toBe(false);
    expect(isNoteQuestion("individual", "indiv.connect.peers")).toBe(false);
  });

  it("knows which answers are a stage's closing account", () => {
    expect(isSynthesis("sec.connect.synthesis")).toBe(true);
    expect(isSynthesis("ind.forces.account")).toBe(true);
    expect(isSynthesis("sec.connect.readings")).toBe(false);
  });
});

describe("the rating a reader saved with their reasoning", () => {
  it("splits it the same way ReasonedRating does", () => {
    const cases = [
      "entry is hard || 4",
      "no rating here",
      "a reason with || inside it || 2",
      "out of range || 9",
      "",
    ];
    for (const raw of cases) {
      expect(splitRating(raw), raw).toEqual(decodeReasonedRating(raw));
    }
  });
});

describe("the words in front of one answer", () => {
  it("names the stage and what was answered", () => {
    expect(labelFor(row("sector", "sec.connect.score_vs_matrix", "x"))).toBe(
      "Sector stage, score vs matrix",
    );
    expect(labelFor(row("economic", "econ.verdict.phase", "x"))).toBe("Economic stage, phase");
    expect(labelFor(row("industry", "ind.forces.buyers.rating", "x"))).toBe(
      "Industry stage, five forces, bargaining power of buyers",
    );
    expect(labelFor(row("industry", "ind.forces.account", "x"))).toBe(
      "Industry stage, five forces, the reader's account",
    );
  });
});

describe("the block's READER'S EARLIER CONCLUSIONS body", () => {
  it("never includes the answer to the question being asked", () => {
    const rows = [
      row("industry", "ind.connect.structure", "my half-written draft"),
      row("industry", "ind.connect.groups", "the groups are two"),
    ];
    const text = formatReaderNotes(rows, "ind.connect.structure");
    expect(text).not.toContain("my half-written draft");
    expect(text).toContain("the groups are two");
  });

  it("puts the syntheses first, then the most recently edited", () => {
    const rows = [
      row("sector", "sec.connect.readings", "oldest", 1),
      row("sector", "sec.connect.credit", "newest", 9),
      row("sector", "sec.connect.synthesis", "the whole account", 2),
    ];
    const lines = formatReaderNotes(rows).split("\n");
    expect(lines[0]).toContain("the whole account");
    expect(lines[1]).toContain("newest");
    expect(lines[2]).toContain("oldest");
  });

  it("carries the rating beside the reasoning it was given for", () => {
    const text = formatReaderNotes([
      row("industry", "ind.forces.entry.rating", "plants cost billions || 4"),
    ]);
    expect(text).toBe(
      "Industry stage, five forces, threat of entry (the reader rated it 4 out of 5): " +
        "plants cost billions",
    );
  });

  it("folds an answer to one line of plain text", () => {
    const text = formatReaderNotes([row("sector", "sec.connect.readings", "one\n\ntwo   three")]);
    expect(text).toBe("Sector stage, readings: one two three");
  });

  it("drops the answers that do not fit and keeps the ones that do", () => {
    const rows = [
      row("sector", "sec.connect.synthesis", "K".repeat(400), 1),
      row("sector", "sec.connect.readings", "L".repeat(400), 2),
      row("sector", "sec.connect.credit", "M".repeat(400), 3),
    ];
    const text = formatReaderNotes(rows, undefined, 500);
    expect(text.length).toBeLessThanOrEqual(500);
    // The synthesis is first in the order, so it is the one that survives.
    expect(text).toContain("K".repeat(400));
    expect(text).not.toContain("L".repeat(400));
  });

  it("is empty when the reader has written nothing", () => {
    expect(formatReaderNotes([])).toBe("");
    expect(formatReaderNotes([row("sector", "sec.connect.readings", "   ")])).toBe("");
  });
});

describe("the later decks the block now carries", () => {
  it("keeps industry evolution, strategic groups, Head to Head and the company decks", () => {
    expect(isNoteQuestion("industry", "ind.evolve.3")).toBe(true);
    expect(isNoteQuestion("industry", "ind.sg_stuck")).toBe(true);
    expect(isNoteQuestion("industry", "ind.sg_movement")).toBe(true);
    expect(isNoteQuestion("industry", "ind.forces.rivalry.future")).toBe(true);
    expect(isNoteQuestion("industry", "ind.forces.rivalry.future_rating")).toBe(true);
    expect(isNoteQuestion("comparative", "comp.h2h.q1")).toBe(true);
    expect(isNoteQuestion("individual", "indiv.rival.next_move")).toBe(true);
    expect(isNoteQuestion("individual", "indiv.position.choice")).toBe(true);
  });

  it("still leaves out an unrelated deck in the same scopes", () => {
    expect(isNoteQuestion("individual", "indiv.moat.width")).toBe(false);
    expect(isNoteQuestion("comparative", "comp.metric.roic")).toBe(false);
    expect(isNoteQuestion("industry", "ind.define.what")).toBe(false);
    // A company deck id under another section is not read.
    expect(isNoteQuestion("industry", "indiv.rival.goals")).toBe(false);
  });

  it("reads the company scope only when a ticker is given", () => {
    const withTicker = noteScopes({ sector: "Tech", industry: "Semiconductors", ticker: "NVDA" });
    expect(withTicker).toContainEqual({ section: "individual", scopeKey: "NVDA" });
    const without = noteScopes({ sector: "Tech", industry: "Semiconductors" });
    expect(without.some((s) => s.section === "individual")).toBe(false);
    expect(noteScopes({ ticker: null }).some((s) => s.section === "individual")).toBe(false);
  });

  it("puts the new closing answers first", () => {
    for (const id of [
      "indiv.rival.response",
      "indiv.position.durability",
      "ind.evolve.5",
      "comp.h2h.q8",
    ]) {
      expect(isSynthesis(id), id).toBe(true);
    }
    expect(isSynthesis("ind.evolve.4")).toBe(false);
    expect(isSynthesis("comp.h2h.q7")).toBe(false);

    const rows = [
      { ...row("individual", "indiv.rival.goals", "newer note", 9), scopeKey: "NVDA" },
      { ...row("individual", "indiv.rival.response", "closing account", 1), scopeKey: "NVDA" },
    ];
    expect(formatReaderNotes(rows).split("\n")[0]).toContain("closing account");
  });

  it("gives the new families readable labels", () => {
    expect(labelFor(row("industry", "ind.evolve.6", "x"))).toBe(
      "Industry stage, industry evolution 6",
    );
    expect(labelFor(row("industry", "ind.sg_stuck", "x"))).toBe(
      "Industry stage, strategic groups: stuck",
    );
    expect(labelFor(row("comparative", "comp.h2h.q3", "x"))).toBe(
      "Comparative stage, Head to Head 3",
    );
    expect(labelFor(row("individual", "indiv.rival.next_move", "x"))).toBe(
      "Company stage, rivals: next move",
    );
    expect(labelFor(row("individual", "indiv.position.choice", "x"))).toBe(
      "Company stage, position: choice",
    );
    expect(labelFor(row("industry", "ind.forces.rivalry.future", "x"))).toBe(
      "Industry stage, five forces, rivalry among existing companies five years out",
    );
  });

  it("tells the future rating apart from today's rating", () => {
    const text = formatReaderNotes([
      row("industry", "ind.forces.entry.rating", "plants cost billions || 4", 2),
      row("industry", "ind.forces.entry.future_rating", "capacity is coming || 2", 1),
    ]);
    expect(text.split("\n")).toEqual([
      "Industry stage, five forces, threat of entry (the reader rated it 4 out of 5): " +
        "plants cost billions",
      "Industry stage, five forces, threat of entry five years out, rating " +
        "(the reader rated it 2 out of 5): capacity is coming",
    ]);
  });
});
