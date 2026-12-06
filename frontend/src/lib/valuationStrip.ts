import type {
  DividendDiscount,
  FcfeRegulatory,
  IndividualForecast,
  ResidualIncome,
  StoryForecast,
} from "./types";

/**
 * The Valuation section's value strip and inputs table. Both only READ values
 * the payloads already carry (the page payload and the story-dcf result):
 * no arithmetic happens here, so a number in the strip is always the number
 * the method's own tab shows.
 */

export type StripMethod = "model" | "story" | "dividend" | "fcfe" | "excessReturn" | "eva";

export interface StripItem {
  method: StripMethod;
  label: string;
  /** The definition the label opens. */
  def: number;
  /** Value per share; null while the story valuation is still loading. */
  value: number | null;
}

export interface StripPrice {
  value: number | null;
  /** Why no price can be compared, when the quote is refused. */
  refusal: string | null;
}

export interface StripSources {
  forecast?: IndividualForecast | null;
  /** True when the reader has a stored story for this company. */
  hasStory: boolean;
  /** The settled story-dcf result, or null while it loads or when it does not apply. */
  story?: StoryForecast | null;
  dividendDiscount?: DividendDiscount | null;
  fcfeRegulatory?: FcfeRegulatory | null;
  residualIncome?: ResidualIncome | null;
}

/** True when the FCFF model ran for this company (Financials and REITs do not). */
export function forecastApplies(forecast?: IndividualForecast | null): forecast is IndividualForecast {
  return forecast != null && forecast.applicable !== false;
}

const num = (v: number | null | undefined): number | null =>
  v != null && Number.isFinite(v) ? v : null;

/** One item per method that applies to the company, in a fixed order. */
export function stripItems(s: StripSources): StripItem[] {
  const items: StripItem[] = [];
  const fcff = forecastApplies(s.forecast) ? s.forecast : null;
  if (fcff) items.push({ method: "model", label: "Model DCF", def: 71, value: num(fcff.intrinsicPerShare) });
  if (fcff && s.hasStory) {
    items.push({ method: "story", label: "Your story", def: 890, value: num(s.story?.intrinsicPerShare) });
  }
  const ddm = s.dividendDiscount;
  if (ddm?.applicable && num(ddm.intrinsicPerShare) != null) {
    items.push({ method: "dividend", label: "Dividend discount", def: 74, value: num(ddm.intrinsicPerShare) });
  }
  const fcfe = s.fcfeRegulatory;
  if (fcfe?.applicable && num(fcfe.intrinsicPerShare) != null) {
    items.push({ method: "fcfe", label: "FCFE", def: 74, value: num(fcfe.intrinsicPerShare) });
  }
  const ri = s.residualIncome;
  if (ri?.applicable && num(ri.intrinsicPerShare) != null) {
    items.push({ method: "excessReturn", label: "Excess return", def: 73, value: num(ri.intrinsicPerShare) });
  }
  const eva = fcff?.eva;
  if (eva && num(eva.intrinsicPerShare) != null) {
    items.push({ method: "eva", label: "Economic profit (EVA)", def: 72, value: num(eva.intrinsicPerShare) });
  }
  return items;
}

/**
 * The price the strip sets beside the values: the FCFF forecast's price, or,
 * where the FCFF model does not run, the equity models' price. A refused quote
 * (a depositary receipt with no share ratio on file) shows its reason.
 */
export function stripPrice(s: StripSources): StripPrice {
  const f = s.forecast;
  if (forecastApplies(f) && f.priceComparison?.applicable === false) {
    return { value: null, refusal: f.priceComparison.reason ?? null };
  }
  const value =
    (forecastApplies(f) ? num(f.currentPrice) : null) ??
    num(s.residualIncome?.currentPrice) ??
    num(s.dividendDiscount?.currentPrice) ??
    num(s.fcfeRegulatory?.currentPrice);
  return { value, refusal: null };
}

// ── Inputs table ─────────────────────────────────────────────

/** The columns the inputs table can show. "yours" arrives with the Your numbers tab. */
export type InputColumn = "model" | "story" | "yours";

export type InputUnit = "rate" | "ratio" | "count";

export interface InputRow {
  key: string;
  label: string;
  def: number;
  unit: InputUnit;
  values: Partial<Record<InputColumn, number | null>>;
}

/** The main inputs, model side and story side, as each valuation used them. */
export function inputRows(forecast: IndividualForecast, story?: StoryForecast | null): InputRow[] {
  const a = forecast.assumptions;
  const sel = forecast.valuationSelection ?? null;
  const gr = forecast.growthReconciliation ?? null;
  const sa = story?.assumptions;
  const sc = story?.storyChecks;
  const row = (
    key: string, label: string, def: number, unit: InputUnit,
    model: number | null | undefined, fromStory: number | null | undefined,
  ): InputRow => ({ key, label, def, unit, values: { model: num(model), story: story ? num(fromStory) : null } });
  return [
    row("revenueGrowth", "Revenue growth", 188, "rate", a.revenueGrowthInitial, sc?.revenueGrowth.used),
    row("targetMargin", "Target operating margin", 892, "rate", a.operatingMarginTarget, sa?.operatingMarginTarget),
    row("stableGrowth", "Stable growth", 893, "rate", a.revenueGrowthTerminal, sc?.stableGrowth),
    row("returnOnNewCapital", "Return on new capital", 822, "rate", sel?.roicStable, sa?.stableRoic),
    row("wacc", "WACC", 183, "rate", a.wacc, sc?.wacc),
    row("salesToCapital", "Sales to capital", 45, "ratio", gr?.salesToCapitalUsed, sa?.salesToCapital),
    row("stages", "Number of stages", 883, "count", sel?.recommendedStages, sc?.stages.used),
  ];
}

/** One input in its unit. */
export function formatInput(unit: InputUnit, v: number | null | undefined): string {
  if (v == null || !Number.isFinite(v)) return "n/a";
  if (unit === "rate") return `${(v * 100).toFixed(3)}%`;
  if (unit === "ratio") return `${v.toFixed(3)}x`;
  return String(v);
}

// ── Tabs ─────────────────────────────────────────────

export type ValuationTab = "model" | "story" | "lab" | "reverse" | "equity" | "eva";

export interface TabSources {
  forecast?: IndividualForecast | null;
  dividendDiscount?: DividendDiscount | null;
  fcfeRegulatory?: FcfeRegulatory | null;
  residualIncome?: ResidualIncome | null;
}

export const TAB_LABELS: Record<ValuationTab, string> = {
  model: "Model",
  story: "Story",
  lab: "Your numbers",
  reverse: "Reverse DCF",
  equity: "Equity models",
  eva: "Economic profit",
};

/** True when at least one equity model (dividend, FCFE, excess return) applies. */
export function equityModelsApply(s: TabSources): boolean {
  return Boolean(s.dividendDiscount?.applicable || s.fcfeRegulatory?.applicable || s.residualIncome?.applicable);
}

/**
 * The tabs the company gets, in order. Model and Reverse DCF show whenever a
 * forecast exists (a not-applicable forecast explains why on the Model tab);
 * Story and Your numbers only where the FCFF model runs (both re-price that
 * model); Equity models only where one applies.
 */
export function availableTabs(s: TabSources): ValuationTab[] {
  const tabs: ValuationTab[] = [];
  if (s.forecast) tabs.push("model");
  if (forecastApplies(s.forecast)) tabs.push("story", "lab");
  if (s.forecast) tabs.push("reverse");
  if (equityModelsApply(s)) tabs.push("equity");
  if (s.forecast?.eva) tabs.push("eva");
  return tabs;
}

/** The tab to open: the stored one when the company has it, else the first that applies. */
export function initialTab(tabs: ValuationTab[], stored: string | null, fcffApplies: boolean): ValuationTab | null {
  if (stored && (tabs as string[]).includes(stored)) return stored as ValuationTab;
  if (!fcffApplies && tabs.includes("equity")) return "equity";
  return tabs[0] ?? null;
}

export const valuationTabKey = (ticker: string): string => `ifed.valuationTab.${ticker}`;
