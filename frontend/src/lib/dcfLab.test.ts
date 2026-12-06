import { readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { StoryRow } from "./aiApi";
import {
  LAB_FIELDS,
  LAB_GROUPS,
  LAB_REASON_QUESTIONS,
  LAB_REASONS_TITLE,
  RULE_TEXT,
  buildLabReasonDeck,
  changedCount,
  fieldsOf,
  formatDisplay,
  fromStory,
  labBody,
  labErrorText,
  labField,
  parseLab,
  reasonGroupFor,
  ruleText,
  type LabState,
} from "./dcfLab";
import { QUALITATIVE_QUESTIONS } from "./questions";
import type { DcfLabDefaultsReady, StoryChecks } from "./types";

const here = dirname(fileURLToPath(import.meta.url));

const DEFAULTS: DcfLabDefaultsReady = {
  applicable: true,
  inputs: {
    baseRevenue: 1_000_000_000, revenueGrowth: 0.08, highGrowthYears: 5, fadeYears: 5,
    stableGrowth: 0.03, marginToday: 0.15, targetMargin: 0.2, marginYears: 10, taxRate: 0.21,
    reinvestment: "earnings", returnOnCapital: 0.15, salesToCapital: 1.5, stableReturn: 0.1,
    wacc: 0.085, riskFree: 0.042, equityPremium: 0.045, beta: 1.1, costOfDebt: 0.055,
    debtWeight: 0.12, marginalTax: 0.21, cash: 200_000_000, debt: 300_000_000,
    minorityInterest: 0, shares: 50_000_000, endValue: "perpetuity", liquidationProceeds: null,
    failureProbability: 0, distressProceeds: 0,
  },
  bounds: {
    baseRevenue: { min: 1, max: 1e16 }, revenueGrowth: { min: -0.5, max: 2 },
    highGrowthYears: { min: 0, max: 30 }, fadeYears: { min: 0, max: 20 },
    stableGrowth: { min: -0.1, max: 0.1 }, marginToday: { min: -5, max: 0.99 },
    targetMargin: { min: -1, max: 0.99 }, marginYears: { min: 1, max: 50 },
    failureProbability: { min: 0, max: 1 }, wacc: { min: 0.01, max: 0.5 },
    shares: { min: 1, max: 1e14 },
  },
  choices: { reinvestment: ["earnings", "salesToCapital"], endValue: ["perpetuity", "liquidation"] },
  baseYear: 2025,
  valuePerShare: 42.5,
  currentPrice: 40,
  riskFreeForStableGrowth: 0.042,
};

describe("the field catalogue", () => {
  it("lists all 28 backend inputs once, each with a help sentence", () => {
    expect(LAB_FIELDS).toHaveLength(28);
    expect(new Set(LAB_FIELDS.map((f) => f.key)).size).toBe(28);
    expect(new Set(LAB_FIELDS.map((f) => f.key))).toEqual(new Set(Object.keys(DEFAULTS.inputs)));
    for (const f of LAB_FIELDS) {
      expect(f.help.length, f.key).toBeGreaterThan(20);
      expect(f.help.trim().endsWith("."), f.key).toBe(true);
      expect(f.label.length).toBeGreaterThan(0);
    }
  });

  it("groups the fields in the order the panel shows them", () => {
    expect(fieldsOf("Growth").map((f) => f.key)).toEqual(
      ["revenueGrowth", "highGrowthYears", "fadeYears", "stableGrowth", "baseRevenue"]);
    expect(fieldsOf("Profit").map((f) => f.key)).toEqual(["marginToday", "targetMargin", "marginYears", "taxRate"]);
    expect(fieldsOf("Reinvestment").map((f) => f.key)).toEqual(
      ["reinvestment", "returnOnCapital", "salesToCapital", "stableReturn"]);
    expect(fieldsOf("Cost of capital").map((f) => f.key)).toEqual(
      ["wacc", "riskFree", "equityPremium", "beta", "costOfDebt", "debtWeight", "marginalTax"]);
    expect(fieldsOf("From business to shares").map((f) => f.key)).toEqual(["cash", "debt", "minorityInterest", "shares"]);
    expect(fieldsOf("End value and survival").map((f) => f.key)).toEqual(
      ["endValue", "liquidationProceeds", "failureProbability", "distressProceeds"]);
    expect(LAB_GROUPS.flatMap((g) => fieldsOf(g))).toHaveLength(28);
  });
});

describe("labBody", () => {
  it("sends nothing when the reader changed nothing", () => {
    expect(labBody({}, DEFAULTS)).toEqual({});
    expect(changedCount({}, DEFAULTS)).toBe(0);
  });

  it("sends only the inputs that differ from the model's number", () => {
    const state: LabState = { revenueGrowth: 12, stableGrowth: 3, highGrowthYears: 14, reinvestment: "earnings" };
    const body = labBody(state, DEFAULTS);
    expect(body).toEqual({ revenueGrowth: 0.12, highGrowthYears: 14 });
    expect(changedCount(state, DEFAULTS)).toBe(2);
  });

  it("converts percents to fractions and millions to dollars", () => {
    const body = labBody({ targetMargin: 25.5, baseRevenue: 1500, shares: 60 }, DEFAULTS);
    expect(body.targetMargin).toBeCloseTo(0.255, 10);
    expect(body.baseRevenue).toBe(1_500_000_000);
    expect(body.shares).toBe(60_000_000);
  });

  it("treats a number equal to the model's at the precision shown as unchanged", () => {
    expect(labBody({ revenueGrowth: 8.001 }, DEFAULTS)).toEqual({});
  });

  it("clamps to the route's bounds and sends whole years", () => {
    const body = labBody({ highGrowthYears: 45, fadeYears: 3.6, revenueGrowth: 500, failureProbability: -5 }, DEFAULTS);
    expect(body.highGrowthYears).toBe(30);
    expect(body.fadeYears).toBe(4);
    expect(body.revenueGrowth).toBe(2);
    expect(body.failureProbability).toBe(0);
    expect(Number.isInteger(body.highGrowthYears)).toBe(true);
  });

  it("sends a choice only when it differs, and the flat rate whenever its switch is on", () => {
    expect(labBody({ reinvestment: "salesToCapital", endValue: "perpetuity" }, DEFAULTS))
      .toEqual({ reinvestment: "salesToCapital" });
    expect(labBody({ wacc: 8.5 }, DEFAULTS)).toEqual({ wacc: 0.085 });
  });

  it("sends a number for an input whose model number is not set", () => {
    expect(labBody({ endValue: "liquidation", liquidationProceeds: 800 }, DEFAULTS))
      .toEqual({ endValue: "liquidation", liquidationProceeds: 800_000_000 });
  });

  it("keeps the body's keys in catalogue order, so the cache key is stable", () => {
    const a = JSON.stringify(labBody({ beta: 1.3, revenueGrowth: 10 }, DEFAULTS));
    const b = JSON.stringify(labBody({ revenueGrowth: 10, beta: 1.3 }, DEFAULTS));
    expect(a).toBe(b);
  });
});

describe("parse and format", () => {
  const pct = labField("revenueGrowth");
  const years = labField("highGrowthYears");
  it("parses typed numbers, the shown minus, commas and unit signs", () => {
    expect(parseLab(pct, "12.5")).toBe(12.5);
    expect(parseLab(pct, "−3")).toBe(-3);
    expect(parseLab(pct, "-3%")).toBe(-3);
    expect(parseLab(labField("baseRevenue"), "1,234.5")).toBe(1234.5);
    expect(parseLab(years, "7.6")).toBe(8);
    expect(parseLab(pct, "")).toBeNull();
    expect(parseLab(pct, "abc")).toBeNull();
    expect(parseLab(pct, "1e5")).toBeNull();
  });
  it("formats with the shown minus sign, never a hyphen", () => {
    expect(formatDisplay(pct, -3)).toBe("−3.00");
    expect(formatDisplay(pct, 12.345)).toBe("12.35");
    expect(formatDisplay(years, 14)).toBe("14");
    expect(formatDisplay(pct, -0.0001)).toBe("0.00");
  });
});

describe("rules", () => {
  const RULES = [
    "missingInput", "stableGrowthAboveRiskFree", "stableReturnTooLowForGrowth", "marginAtOrAbove100",
    "oneStageDoesNotUseIt", "needsSalesToCapital", "needsPositiveReturn", "notUsedOnSalesToCapital",
    "notUsedOnEarningsMethod", "flatCostOfCapitalSet", "marginYearsOutsidePeriod",
    "liquidationNeedsForecastYears", "endValueIsNotLiquidation",
  ];
  it("has one sentence for every rule the backend can return", () => {
    for (const r of RULES) {
      expect(RULE_TEXT[r], r).toBeTruthy();
      expect(ruleText(r)).toBe(RULE_TEXT[r]);
    }
    expect(Object.keys(RULE_TEXT).sort()).toEqual([...RULES].sort());
  });
  it("has the same rule names as backend/valuation/lab.py", () => {
    const py = readFileSync(resolve(here, "../../../backend/valuation/lab.py"), "utf8");
    const names = [...py.matchAll(/^RULE_\w+ = "(\w+)"/gm)].map((m) => m[1]);
    expect(names.sort()).toEqual([...RULES].sort());
  });
  it("falls back to a sentence for an unknown rule", () => {
    expect(ruleText("somethingNew")).toMatch(/model's number/);
    expect(ruleText(null)).toMatch(/model's number/);
  });
  it("names the refused field by its label", () => {
    expect(labErrorText("The server refused one of your numbers (highGrowthYears): too big."))
      .toBe("The server refused one of your numbers (High-growth years): too big.");
  });
});

describe("fromStory", () => {
  const row = (input: StoryRow["input"], value: number | null): StoryRow => ({
    input, value, storyQuote: "", unit: "fraction", proof: "", sources: [],
    verification: { status: "verified" },
  });
  const checks = (over: Partial<StoryChecks> = {}): StoryChecks => ({
    inputs: {
      targetMargin: { status: "applied", rule: null },
      salesToCapital: { status: "applied", rule: null },
      stableRoic: { status: "kept", rule: "stableRoicNotAboveStableGrowth" },
      distressProceeds: { status: "applied", rule: null },
      failureProbability: { status: "applied", rule: null },
    },
    revenueGrowth: { story: 0.2, model: 0.08, used: 0.18 },
    stages: { story: 3, used: 3 },
    marketYear10: null, revenueYear10: 1, impliedShareYear10: null, stableGrowth: 0.03,
    riskFreeRate: 0.042, ironTriangleReturn: null, wacc: 0.09, valueIfStoryWorksPerShare: 10,
    failureProbability: 0.1, distressPerShare: 1, failureAdjustedPerShare: 9,
    ...over,
  });
  const rows = [
    row("targetMargin", 0.25), row("salesToCapital", 2), row("stableRoic", 0.02),
    row("distressProceeds", 50_000_000), row("failureProbability", 0.1),
  ];

  it("seeds growth, years and the story numbers the site applied", () => {
    const s = fromStory(rows, checks());
    expect(s.revenueGrowth).toBeCloseTo(18, 10);
    expect(s.highGrowthYears).toBe(5);
    expect(s.fadeYears).toBe(5);
    expect(s.targetMargin).toBeCloseTo(25, 10);
    expect(s.salesToCapital).toBe(2);
    expect(s.reinvestment).toBe("salesToCapital");
    expect(s.failureProbability).toBeCloseTo(10, 10);
    expect(s.distressProceeds).toBe(50);
    // Kept by the site: the model's number stays.
    expect(s.stableReturn).toBeUndefined();
    const body = labBody(s, DEFAULTS);
    expect(body.revenueGrowth).toBeCloseTo(0.18, 10);
    expect(body.targetMargin).toBeCloseTo(0.25, 10);
    expect(body.highGrowthYears).toBeUndefined(); // 5 equals the model's 5
  });

  it("maps each stage count to its years", () => {
    expect(fromStory([], checks({ stages: { story: 1, used: 1 } }))).toMatchObject({ highGrowthYears: 0, fadeYears: 0 });
    expect(fromStory([], checks({ stages: { story: 2, used: 2 } }))).toMatchObject({ highGrowthYears: 5, fadeYears: 0 });
  });

  it("leaves out an applied input with no row", () => {
    const s = fromStory([], checks());
    expect(s.targetMargin).toBeUndefined();
    expect(s.reinvestment).toBeUndefined();
  });
});

describe("the reason deck", () => {
  it("fills the company and keeps the three ids", () => {
    const deck = buildLabReasonDeck("Acme Corp");
    expect(deck).toHaveLength(1);
    expect(deck[0].title).toBe(LAB_REASONS_TITLE);
    expect(deck[0].questions.map((q) => q.id)).toEqual(
      ["indiv.lab.why_years", "indiv.lab.why_growth", "indiv.lab.why_margin"]);
    for (const q of deck[0].questions) {
      expect(q.text).toContain("Acme Corp");
      expect(q.text).not.toContain("{company}");
    }
    expect(buildLabReasonDeck("")).toEqual([]);
  });

  it("puts each question under its input", () => {
    const deck = buildLabReasonDeck("Acme");
    expect(reasonGroupFor(deck, "highGrowthYears")[0].questions[0].id).toBe("indiv.lab.why_years");
    expect(reasonGroupFor(deck, "revenueGrowth")[0].questions[0].id).toBe("indiv.lab.why_growth");
    expect(reasonGroupFor(deck, "targetMargin")[0].questions[0].id).toBe("indiv.lab.why_margin");
    expect(reasonGroupFor(deck, "beta")).toEqual([]);
    expect(LAB_REASON_QUESTIONS).toHaveLength(3);
  });

  it("is not in the static deck, so the bottom deck cannot render it twice", () => {
    const titles = QUALITATIVE_QUESTIONS.individual.map((g) => g.title);
    expect(titles).not.toContain(LAB_REASONS_TITLE);
    const ids = QUALITATIVE_QUESTIONS.individual.flatMap((g) => g.questions.map((q) => q.id));
    for (const q of LAB_REASON_QUESTIONS) expect(ids).not.toContain(q.id);
  });
});

describe("copy rules in the lab's own files", () => {
  const files = [
    resolve(here, "dcfLab.ts"),
    resolve(here, "dcfLabStore.ts"),
    resolve(here, "../components/individual/DcfLabPanel.tsx"),
    resolve(here, "../content/individual/895-Your-Numbers.md"),
  ];
  it("has no em dash", () => {
    for (const f of files) expect(readFileSync(f, "utf8").includes("—"), f).toBe(false);
  });
  it("has no grey label class, uppercase text or extra-small text in the panel", () => {
    const src = readFileSync(files[2], "utf8");
    const classes = [...src.matchAll(/className=(?:"([^"]*)"|\{cn\(([^)]*)\))/g)].map((m) => m[1] ?? m[2]);
    expect(classes.length).toBeGreaterThan(10);
    for (const c of classes) {
      expect(c, c).not.toMatch(/(^|[\s"'])label($|[\s"'])/);
      expect(c, c).not.toMatch(/\beyebrow\b/);
      expect(c, c).not.toMatch(/\buppercase\b/);
      expect(c, c).not.toMatch(/\btext-xs\b|text-\[0\.\d+rem\]/);
      expect(c, c).not.toMatch(/text-white\/[1-6]\d\b/);
    }
  });
  it("makes every sub heading the house heading style", () => {
    const src = readFileSync(files[2], "utf8");
    for (const m of src.matchAll(/<h[3-6] className="([^"]*)"/g)) {
      expect(m[1]).toMatch(/font-display/);
      expect(m[1]).toMatch(/font-semibold text-white/);
    }
  });
  it("has no author names in the definition", () => {
    const md = readFileSync(files[3], "utf8");
    expect(md).not.toMatch(/Damodaran|McKinsey|Greenwald|Penman|Buffett/);
  });
});

afterEach(() => {
  vi.restoreAllMocks();
});
