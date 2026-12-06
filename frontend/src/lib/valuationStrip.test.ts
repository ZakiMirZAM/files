import { describe, expect, it } from "vitest";
import type {
  DividendDiscount,
  FcfeRegulatory,
  IndividualForecast,
  ResidualIncome,
  StoryForecast,
} from "./types";
import {
  availableTabs,
  formatInput,
  initialTab,
  inputRows,
  stripItems,
  stripPrice,
  valuationTabKey,
} from "./valuationStrip";

// Only the fields the strip reads; the rest of the payload is irrelevant here.
const forecast = {
  applicable: true,
  intrinsicPerShare: 312.5,
  currentPrice: 420.1,
  assumptions: {
    revenueGrowthInitial: 0.104,
    revenueGrowthTerminal: 0.0412,
    operatingMarginTarget: 0.45,
    wacc: 0.092,
  },
  valuationSelection: { recommendedStages: 3, roicStable: 0.122 },
  growthReconciliation: { salesToCapitalUsed: 1.25 },
  eva: { intrinsicPerShare: 298.4 },
} as unknown as IndividualForecast;

const story = {
  intrinsicPerShare: 355.0,
  assumptions: { operatingMarginTarget: 0.5, stableRoic: 0.15, salesToCapital: 1.8 },
  storyChecks: {
    revenueGrowth: { used: 0.12 },
    stableGrowth: 0.04,
    wacc: 0.091,
    stages: { used: 2 },
  },
} as unknown as StoryForecast;

const ddm = { applicable: true, intrinsicPerShare: 150.2, currentPrice: 420.1 } as DividendDiscount;
const fcfeOff = { applicable: false, intrinsicPerShare: null, currentPrice: null } as unknown as FcfeRegulatory;
const ri = { applicable: true, intrinsicPerShare: 201.7, currentPrice: 420.1 } as ResidualIncome;

describe("stripItems", () => {
  it("reads each method's value per share as the payload carries it", () => {
    const items = stripItems({ forecast, hasStory: true, story, dividendDiscount: ddm, fcfeRegulatory: fcfeOff, residualIncome: ri });
    expect(items.map((i) => [i.method, i.value])).toEqual([
      ["model", 312.5],
      ["story", 355.0],
      ["dividend", 150.2],
      ["excessReturn", 201.7],
      ["eva", 298.4],
    ]);
  });

  it("leaves out the story when the reader has none, and holds its place while it loads", () => {
    expect(stripItems({ forecast, hasStory: false }).map((i) => i.method)).not.toContain("story");
    const loading = stripItems({ forecast, hasStory: true, story: null });
    expect(loading.find((i) => i.method === "story")?.value).toBeNull();
  });

  it("drops the FCFF methods when the forecast does not apply", () => {
    const bank = { applicable: false, eva: { intrinsicPerShare: 10 } } as unknown as IndividualForecast;
    const items = stripItems({ forecast: bank, hasStory: true, story, residualIncome: ri });
    expect(items.map((i) => i.method)).toEqual(["excessReturn"]);
  });
});

describe("stripPrice", () => {
  it("uses the forecast price, else the equity models' price", () => {
    expect(stripPrice({ forecast, hasStory: false })).toEqual({ value: 420.1, refusal: null });
    const bank = { applicable: false } as IndividualForecast;
    expect(stripPrice({ forecast: bank, hasStory: false, residualIncome: ri }).value).toBe(420.1);
  });

  it("shows the refusal instead of a price", () => {
    const adr = { ...forecast, currentPrice: null, priceComparison: { applicable: false, reason: "No share ratio" } } as IndividualForecast;
    expect(stripPrice({ forecast: adr, hasStory: false })).toEqual({ value: null, refusal: "No share ratio" });
  });
});

describe("inputRows", () => {
  it("puts the model's and the story's used numbers side by side", () => {
    const rows = inputRows(forecast, story);
    const by = Object.fromEntries(rows.map((r) => [r.key, r.values]));
    expect(by.revenueGrowth).toEqual({ model: 0.104, story: 0.12 });
    expect(by.targetMargin).toEqual({ model: 0.45, story: 0.5 });
    expect(by.stableGrowth).toEqual({ model: 0.0412, story: 0.04 });
    expect(by.returnOnNewCapital).toEqual({ model: 0.122, story: 0.15 });
    expect(by.wacc).toEqual({ model: 0.092, story: 0.091 });
    expect(by.salesToCapital).toEqual({ model: 1.25, story: 1.8 });
    expect(by.stages).toEqual({ model: 3, story: 2 });
  });

  it("leaves the story column empty without a story", () => {
    expect(inputRows(forecast, null).every((r) => r.values.story === null)).toBe(true);
  });
});

describe("formatInput", () => {
  it("formats each unit", () => {
    expect(formatInput("rate", 0.104)).toBe("10.400%");
    expect(formatInput("ratio", 1.25)).toBe("1.250x");
    expect(formatInput("count", 3)).toBe("3");
    expect(formatInput("rate", null)).toBe("n/a");
  });
});

describe("tabs", () => {
  it("lists the tabs that apply", () => {
    expect(availableTabs({ forecast, dividendDiscount: ddm })).toEqual(["model", "story", "lab", "reverse", "equity", "eva"]);
    expect(availableTabs({ forecast: { ...forecast, eva: null } })).toEqual(["model", "story", "lab", "reverse"]);
    const bank = { applicable: false } as IndividualForecast;
    expect(availableTabs({ forecast: bank, residualIncome: ri })).toEqual(["model", "reverse", "equity"]);
  });

  it("opens the stored tab, else the equity models for a bank, else the first", () => {
    expect(initialTab(["model", "story", "eva"], "eva", true)).toBe("eva");
    expect(initialTab(["model", "story"], "equity", true)).toBe("model");
    expect(initialTab(["model", "reverse", "equity"], null, false)).toBe("equity");
    expect(initialTab([], null, true)).toBeNull();
  });

  it("keys the stored tab by ticker", () => {
    expect(valuationTabKey("MSFT")).toBe("ifed.valuationTab.MSFT");
  });
});
