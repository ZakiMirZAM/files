// Copy conformance for the Porter-gaps decks: every question string in the
// three modules must appear, word for word, in the owner-approved review sheet
// porterGaps.draft.md, and every question id the sheet names must be carried
// by a module. The check runs both ways so neither side can drift.

import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

import { RIVAL_MOVES_QUESTIONS, RIVAL_MOVES_DECK_TITLE } from "./rivalMovesDeck";
import { POSITION_QUESTIONS, POSITION_DECK_TITLE } from "./positionDeck";
import {
  EVOLUTION_DRIVER_QUESTIONS,
  FIVE_YEARS_OUT,
  FORCE_FORECAST_QUESTIONS,
  FUTURE_RATING_IDS,
} from "./forceForecastCopy";

const HERE = dirname(fileURLToPath(import.meta.url));
const DRAFT = readFileSync(join(HERE, "porterGaps.draft.md"), "utf8");

const QUESTIONS: { id: string; text: string }[] = [
  ...RIVAL_MOVES_QUESTIONS,
  ...Object.values(FORCE_FORECAST_QUESTIONS).map((q) => ({ id: q!.id, text: q!.text })),
  ...EVOLUTION_DRIVER_QUESTIONS,
  ...POSITION_QUESTIONS,
];

describe("Porter-gaps copy matches the approved review sheet", () => {
  it("carries every question text word for word", () => {
    const missing = QUESTIONS.filter((q) => !DRAFT.includes(q.text)).map((q) => q.id);
    expect(missing).toEqual([]);
  });

  it("carries the deck titles and the rating label", () => {
    expect(DRAFT).toContain(`"${RIVAL_MOVES_DECK_TITLE}"`);
    expect(DRAFT).toContain(`"${POSITION_DECK_TITLE}"`);
    expect(DRAFT).toContain(`"${FIVE_YEARS_OUT}"`);
  });

  it("builds every question id the sheet names, and no other", () => {
    const sheetIds = new Set(
      [...DRAFT.matchAll(/^\| `((?:indiv|ind)\.[a-z0-9_.]+)`/gm)].map((m) => m[1]),
    );
    expect([...sheetIds].sort()).toEqual(QUESTIONS.map((q) => q.id).sort());
  });

  it("uses unique ids that never reuse an existing one", () => {
    const ids = [...QUESTIONS.map((q) => q.id), ...Object.values(FUTURE_RATING_IDS)];
    expect(new Set(ids).size).toBe(ids.length);
  });

  it("uses no em dash and no curly quote", () => {
    for (const q of QUESTIONS) {
      expect(q.text).not.toContain(String.fromCharCode(0x2014));
      expect(q.text).not.toMatch(/[‘’“”]/);
    }
  });
});
