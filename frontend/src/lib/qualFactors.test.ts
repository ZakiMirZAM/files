import { describe, expect, it } from "vitest";
import {
  BELONGS_LABEL,
  LAB_INPUTS,
  QUAL_FACTORS,
  byId,
  doubleCounts,
  isLabInput,
  missingReasons,
  type FactorEntry,
} from "./qualFactors";

const NAMES = [
  "Damodaran",
  "Mauboussin",
  "McKinsey",
  "Schilit",
  "Helmer",
  "Dorsey",
  "Silber",
  "Villalonga",
];

describe("QUAL_FACTORS table", () => {
  it("has 14 factors with unique kebab-case ids in the chapter's order", () => {
    expect(QUAL_FACTORS).toHaveLength(14);
    const ids = QUAL_FACTORS.map((f) => f.id);
    expect(new Set(ids).size).toBe(14);
    for (const id of ids) expect(id).toMatch(/^[a-z]+(-[a-z]+)*$/);
    expect(ids[0]).toBe("governance-share-structure");
    expect(ids[13]).toBe("complexity");
  });

  it("every string is non-empty, free of em dashes and author names", () => {
    const strings = [
      ...QUAL_FACTORS.flatMap((f) => [f.id, f.name, f.evidence, f.mistake]),
      ...Object.values(BELONGS_LABEL),
    ];
    for (const s of strings) {
      expect(s.trim().length).toBeGreaterThan(0);
      expect(s).not.toContain(String.fromCharCode(0x2014));
      for (const n of NAMES) expect(s.toLowerCase()).not.toContain(n.toLowerCase());
    }
  });

  it("evidence and mistake are sentences ending in a period; names are not", () => {
    for (const f of QUAL_FACTORS) {
      expect(f.evidence.endsWith(".")).toBe(true);
      expect(f.mistake.endsWith(".")).toBe(true);
      expect(f.evidence[0]).toBe(f.evidence[0].toUpperCase());
      expect(f.mistake[0]).toBe(f.mistake[0].toUpperCase());
      expect(f.name.endsWith(".")).toBe(false);
    }
  });

  it("every input key is an allowed lab input and every place has a label", () => {
    expect(LAB_INPUTS).toHaveLength(17);
    for (const f of QUAL_FACTORS) {
      expect(isLabInput(f.input)).toBe(true);
      expect(BELONGS_LABEL[f.belongsIn]).toBeTruthy();
      if (f.alsoIn) {
        expect(BELONGS_LABEL[f.alsoIn]).toBeTruthy();
        expect(f.alsoIn).not.toBe(f.belongsIn);
      }
    }
    expect(Object.keys(BELONGS_LABEL)).toHaveLength(6);
  });

  it("matches the chapter's placements for a few rows", () => {
    expect(byId("governance-share-structure")?.belongsIn).toBe("probability");
    expect(byId("country-risk")?.belongsIn).toBe("discountRate");
    expect(byId("country-risk")?.alsoIn).toBe("probability");
    expect(byId("technological-disruption")?.belongsIn).toBe("growthPeriod");
    expect(byId("illiquidity")?.input).toBe("adjustmentAfter");
    expect(byId("no-such-factor")).toBeUndefined();
  });
});

describe("reader record helpers", () => {
  const e = (factorId: string, input: string, reason: string): FactorEntry => ({
    factorId,
    input,
    reason,
  });

  it("doubleCounts finds a factor recorded against two inputs", () => {
    const entries = [
      e("country-risk", "equityRiskPremium", "Most revenue comes from one market."),
      e("country-risk", "failureProbability", "A takeover by the state is possible."),
      e("illiquidity", "adjustmentAfter", "Thin trading."),
      e("illiquidity", "adjustmentAfter", "Same input again."),
      e("complexity", "", ""),
    ];
    expect(doubleCounts(entries)).toEqual(["country-risk"]);
  });

  it("doubleCounts ignores empty inputs and returns nothing for a clean record", () => {
    expect(doubleCounts([])).toEqual([]);
    expect(
      doubleCounts([e("optionality", "adjustmentAfter", "x"), e("optionality", " ", "")]),
    ).toEqual([]);
  });

  it("missingReasons lists entries with an input but no reason", () => {
    const blank = e("currency-risk", "revenueGrowth", "   ");
    const entries = [
      blank,
      e("complexity", "", ""),
      e("illiquidity", "adjustmentAfter", "Thin trading."),
    ];
    expect(missingReasons(entries)).toEqual([blank]);
  });
});
