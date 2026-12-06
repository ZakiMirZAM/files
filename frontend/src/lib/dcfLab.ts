// "Your numbers": the DCF lab's field catalogue and the pure helpers behind
// DcfLabPanel. The server prices every edit (backend/dcf_lab.py); nothing here
// does valuation arithmetic. The reader's numbers are held in DISPLAY units
// (percent fields as percents, amounts in millions), and labBody turns them
// into the request body: engine units, only the inputs that differ from the
// model's own number, each clamped to the range the route accepts.

import type { StoryRow } from "./aiApi";
import { fill } from "./connectQuestions";
import type {
  DcfLabDefaultsReady,
  DcfLabInputName,
  DcfLabInputs,
  RuntimeGroup,
  RuntimeQuestion,
  StoryChecks,
} from "./types";

export type LabUnit = "percent" | "number" | "money" | "years" | "choice";

export type LabGroup =
  | "Growth"
  | "Profit"
  | "Reinvestment"
  | "Cost of capital"
  | "From business to shares"
  | "End value and survival";

export const LAB_GROUPS: readonly LabGroup[] = [
  "Growth",
  "Profit",
  "Reinvestment",
  "Cost of capital",
  "From business to shares",
  "End value and survival",
];

export interface LabField {
  key: DcfLabInputName;
  label: string;
  group: LabGroup;
  unit: LabUnit;
  /** The input's step, in display units. */
  step: number;
  /** Decimals shown, in display units. */
  decimals: number;
  /** Display = engine / scale for amounts and share counts (millions). */
  scale?: number;
  /** The unit word shown after the input. */
  suffix: string;
  /** The definition the label opens. */
  def?: number;
  help: string;
}

const M = 1e6;

/** Every lab input, in the order the panel shows them. */
export const LAB_FIELDS: readonly LabField[] = [
  // Growth
  { key: "revenueGrowth", label: "Revenue growth, high-growth years", group: "Growth", unit: "percent", step: 0.1, decimals: 2, suffix: "% a year", def: 188,
    help: "How fast revenue grows each year during the high-growth years." },
  { key: "highGrowthYears", label: "High-growth years", group: "Growth", unit: "years", step: 1, decimals: 0, suffix: "years", def: 883,
    help: "How many years revenue grows at the high rate before growth starts to slow." },
  { key: "fadeYears", label: "Fade years", group: "Growth", unit: "years", step: 1, decimals: 0, suffix: "years", def: 883,
    help: "How many years growth takes to step down, in equal steps, from the high rate to stable growth." },
  { key: "stableGrowth", label: "Stable growth rate", group: "Growth", unit: "percent", step: 0.1, decimals: 2, suffix: "% a year", def: 893,
    help: "The growth rate every year after the forecast ends, forever; it can be no higher than the risk-free rate." },
  { key: "baseRevenue", label: "Revenue today", group: "Growth", unit: "money", step: 1, decimals: 1, scale: M, suffix: "$ millions", def: 82,
    help: "The revenue of the last fiscal year, the starting point the growth is applied to." },
  // Profit
  { key: "marginToday", label: "Operating margin today", group: "Profit", unit: "percent", step: 0.1, decimals: 2, suffix: "%", def: 39,
    help: "Operating profit as a share of revenue in the last fiscal year." },
  { key: "targetMargin", label: "Target operating margin", group: "Profit", unit: "percent", step: 0.1, decimals: 2, suffix: "%", def: 892,
    help: "The operating margin the company reaches and keeps once its path is complete." },
  { key: "marginYears", label: "Years to reach the target margin", group: "Profit", unit: "years", step: 1, decimals: 0, suffix: "years", def: 892,
    help: "How many forecast years the margin takes to move from today's level to the target." },
  { key: "taxRate", label: "Tax rate on operating profit", group: "Profit", unit: "percent", step: 0.1, decimals: 2, suffix: "%", def: 37,
    help: "The share of operating profit paid in tax, which turns operating profit into after-tax operating profit." },
  // Reinvestment
  { key: "reinvestment", label: "Reinvestment method", group: "Reinvestment", unit: "choice", step: 0, decimals: 0, suffix: "", def: 47,
    help: "How the money the company must reinvest to grow is worked out each year." },
  { key: "returnOnCapital", label: "Return on capital, high-growth years", group: "Reinvestment", unit: "percent", step: 0.1, decimals: 2, suffix: "%", def: 48,
    help: "The return on each new dollar invested; on the earnings method, reinvestment is growth divided by this return." },
  { key: "salesToCapital", label: "Sales to capital", group: "Reinvestment", unit: "number", step: 0.1, decimals: 2, suffix: "x", def: 45,
    help: "The revenue each new dollar of capital adds; on this method, reinvestment is the new revenue divided by this ratio." },
  { key: "stableReturn", label: "Return on capital after growth ends", group: "Reinvestment", unit: "percent", step: 0.1, decimals: 2, suffix: "%", def: 880,
    help: "The return on new capital in the stable years, which sets how much of profit is reinvested to hold stable growth." },
  // Cost of capital
  { key: "wacc", label: "One flat cost of capital", group: "Cost of capital", unit: "percent", step: 0.1, decimals: 2, suffix: "%", def: 183,
    help: "One rate for every year in place of the build below; when it is on, the parts below are not used." },
  { key: "riskFree", label: "Risk-free rate", group: "Cost of capital", unit: "percent", step: 0.05, decimals: 2, suffix: "%", def: 500,
    help: "The yield on a government bond with no default risk, the base of the cost of equity and the cap on stable growth." },
  { key: "equityPremium", label: "Equity risk premium", group: "Cost of capital", unit: "percent", step: 0.05, decimals: 2, suffix: "%", def: 501,
    help: "The extra yearly return investors ask for holding shares of an average company instead of the risk-free bond." },
  { key: "beta", label: "Beta", group: "Cost of capital", unit: "number", step: 0.05, decimals: 2, suffix: "", def: 190,
    help: "How much the company's shares move with the market; the cost of equity is the risk-free rate plus beta times the premium." },
  { key: "costOfDebt", label: "Cost of debt before tax", group: "Cost of capital", unit: "percent", step: 0.05, decimals: 2, suffix: "%", def: 502,
    help: "The yearly interest rate the company would pay to borrow today." },
  { key: "debtWeight", label: "Debt weight", group: "Cost of capital", unit: "percent", step: 0.5, decimals: 2, suffix: "% of capital", def: 503,
    help: "Debt as a share of debt plus the market value of equity, the weight the cost of debt gets in the cost of capital." },
  { key: "marginalTax", label: "Marginal tax rate", group: "Cost of capital", unit: "percent", step: 0.5, decimals: 2, suffix: "%", def: 502,
    help: "The tax rate saved on each extra dollar of interest, which lowers the after-tax cost of debt." },
  // From business to shares
  { key: "cash", label: "Cash", group: "From business to shares", unit: "money", step: 1, decimals: 1, scale: M, suffix: "$ millions", def: 113,
    help: "Cash and short-term investments, added to the value of the business to reach the value of equity." },
  { key: "debt", label: "Gross debt", group: "From business to shares", unit: "money", step: 1, decimals: 1, scale: M, suffix: "$ millions", def: 141,
    help: "All debt the company owes, taken off the value of the business because lenders are paid before owners." },
  { key: "minorityInterest", label: "Minority interest", group: "From business to shares", unit: "money", step: 1, decimals: 1, scale: M, suffix: "$ millions", def: 143,
    help: "The part of subsidiaries owned by outside shareholders, taken off because it does not belong to the company's owners." },
  { key: "shares", label: "Shares outstanding", group: "From business to shares", unit: "number", step: 1, decimals: 2, scale: M, suffix: "millions", def: 508,
    help: "The number of shares the value of equity is divided by to give the value per share." },
  // End value and survival
  { key: "endValue", label: "End value", group: "End value and survival", unit: "choice", step: 0, decimals: 0, suffix: "", def: 505,
    help: "What the business is worth after the last forecast year: a business that grows forever, or a sale of its assets." },
  { key: "liquidationProceeds", label: "Proceeds from the sale of the assets", group: "End value and survival", unit: "money", step: 1, decimals: 1, scale: M, suffix: "$ millions", def: 505,
    help: "What the assets would sell for in the last forecast year, used only when the end value is a sale of the assets." },
  { key: "failureProbability", label: "Chance the business fails", group: "End value and survival", unit: "percent", step: 1, decimals: 1, suffix: "%", def: 894,
    help: "The chance the business does not survive, weighed against the value if it does." },
  { key: "distressProceeds", label: "What owners get if it fails", group: "End value and survival", unit: "money", step: 1, decimals: 1, scale: M, suffix: "$ millions", def: 894,
    help: "The total amount shareholders would receive if the business fails." },
];

const BY_KEY = new Map(LAB_FIELDS.map((f) => [f.key, f]));

export function labField(key: DcfLabInputName): LabField {
  return BY_KEY.get(key)!;
}

/** The fields of one group, in catalogue order. */
export function fieldsOf(group: LabGroup): LabField[] {
  return LAB_FIELDS.filter((f) => f.group === group);
}

/** The words each choice shows. */
export const CHOICE_LABELS: Record<string, string> = {
  earnings: "From growth and the return on capital",
  salesToCapital: "From new revenue and sales to capital",
  perpetuity: "The business grows forever at the stable rate",
  liquidation: "The assets are sold in the last forecast year",
};

/** The reader's numbers, in display units; a missing key keeps the model's
 *  number. `wacc` present means the "one flat rate" switch is on. */
export type LabState = Partial<Record<DcfLabInputName, number | string>>;

const MINUS = "−";

// ── Units ────────────────────────────────────────────────────────────────

/** Engine value to display value (percent x100, amounts in millions). */
export function toDisplay(field: LabField, engine: number): number {
  if (field.unit === "percent") return engine * 100;
  if (field.scale) return engine / field.scale;
  return engine;
}

/** Display value to engine value. */
export function toEngine(field: LabField, display: number): number {
  if (field.unit === "percent") return display / 100;
  if (field.scale) return display * field.scale;
  return display;
}

/** The text a reader typed, as a display number, or null when it is not a
 *  number. Accepts the shown minus sign, commas and a trailing unit sign. */
export function parseLab(field: LabField, text: string): number | null {
  const clean = text.trim().split(MINUS).join("-").replace(/[,\s%x$]/g, "");
  if (clean === "" || !/^-?(\d+\.?\d*|\.\d+)$/.test(clean)) return null;
  const n = Number(clean);
  if (!Number.isFinite(n)) return null;
  return field.unit === "years" ? Math.round(n) : n;
}

/** A display number as the field shows it, with the shown minus sign. */
export function formatDisplay(field: LabField, display: number | null | undefined): string {
  if (display == null || !Number.isFinite(display)) return "";
  const fixed = Math.abs(display).toFixed(field.decimals);
  const sign = display < 0 && Number(fixed) !== 0 ? MINUS : "";
  return sign + fixed;
}

/** An engine value as the field shows it, with its unit word. */
export function formatLab(field: LabField, engine: number | string | null | undefined): string {
  if (engine == null) return "not set";
  if (typeof engine === "string") return CHOICE_LABELS[engine] ?? engine;
  const text = formatDisplay(field, toDisplay(field, engine));
  return field.suffix ? `${text} ${field.suffix}` : text;
}

/** The model's number for a field, in display units (choices as they are). */
export function defaultDisplay(field: LabField, defaults: DcfLabDefaultsReady): number | string | null {
  const v = defaults.inputs[field.key];
  if (v == null) return null;
  return typeof v === "string" ? v : toDisplay(field, v);
}

const sameAtShown = (field: LabField, a: number, b: number): boolean =>
  formatDisplay(field, a) === formatDisplay(field, b);

/** True when the reader's number differs from the model's at the precision shown. */
export function isChanged(field: LabField, state: LabState, defaults: DcfLabDefaultsReady): boolean {
  const mine = state[field.key];
  if (mine === undefined) return false;
  // The flat cost of capital is a switch: on is a change whatever the rate.
  if (field.key === "wacc") return typeof mine === "number";
  const model = defaultDisplay(field, defaults);
  if (typeof mine === "string" || typeof model === "string" || model == null) return mine !== model;
  return !sameAtShown(field, mine, model);
}

/** Clamp an engine value to the route's range for this input. */
function clamp(field: LabField, engine: number, defaults: DcfLabDefaultsReady): number {
  const b = defaults.bounds[field.key];
  let v = engine;
  if (b) v = Math.min(Math.max(v, b.min), b.max);
  return field.unit === "years" ? Math.round(v) : v;
}

/** The range a field accepts, in display units, or null when it has none. */
export function displayBounds(field: LabField, defaults: DcfLabDefaultsReady): { min: number; max: number } | null {
  const b = defaults.bounds[field.key];
  return b ? { min: toDisplay(field, b.min), max: toDisplay(field, b.max) } : null;
}

/** True when the reader's display number lies outside the accepted range. */
export function outOfBounds(field: LabField, display: number, defaults: DcfLabDefaultsReady): boolean {
  const b = defaults.bounds[field.key];
  if (!b) return false;
  const e = toEngine(field, display);
  return e < b.min - 1e-12 || e > b.max + 1e-12;
}

/** The request body: only the inputs that differ from the model's number, in
 *  engine units, clamped to the route's bounds, years as whole numbers. */
export function labBody(state: LabState, defaults: DcfLabDefaultsReady): DcfLabInputs {
  const body: Record<string, number | string> = {};
  for (const field of LAB_FIELDS) {
    const mine = state[field.key];
    if (mine === undefined || !isChanged(field, state, defaults)) continue;
    if (field.unit === "choice") {
      if (typeof mine === "string") body[field.key] = mine;
      continue;
    }
    if (typeof mine !== "number" || !Number.isFinite(mine)) continue;
    body[field.key] = clamp(field, toEngine(field, mine), defaults);
  }
  return body as DcfLabInputs;
}

/** How many inputs the reader changed. */
export function changedCount(state: LabState, defaults: DcfLabDefaultsReady): number {
  return Object.keys(labBody(state, defaults)).length;
}

// ── Rules ────────────────────────────────────────────────────────────────

/** One plain sentence for each rule that keeps the model's number
 *  (backend/valuation/lab.py RULE_*). */
export const RULE_TEXT: Record<string, string> = {
  missingInput: "You did not set this number, so the model's number is used.",
  stableGrowthAboveRiskFree:
    "Stable growth cannot be above the risk-free rate, because no company outgrows the whole economy forever, so the model's stable growth is used.",
  stableReturnTooLowForGrowth:
    "This return is too low to pay for the stable growth rate: the company would have to reinvest 90 percent or more of its profit forever, so the model's return is used.",
  marginAtOrAbove100:
    "A margin of 100 percent or more would mean operating profit as large as revenue, so the model's margin is used.",
  oneStageDoesNotUseIt:
    "With no high-growth years and no fade years the company is valued as already stable, so this number is not used.",
  needsSalesToCapital:
    "The sales to capital method needs a sales to capital ratio above zero, so the model's method is used.",
  needsPositiveReturn:
    "The earnings method needs a return on capital above zero, so the model's number is used.",
  notUsedOnSalesToCapital:
    "Reinvestment is worked out from sales to capital, so the return on capital does not change the value.",
  notUsedOnEarningsMethod:
    "Reinvestment is worked out from growth and the return on capital, so sales to capital does not change the value. Switch the reinvestment method to use it.",
  flatCostOfCapitalSet:
    "One flat cost of capital is on, so this part of the cost of capital build is not used.",
  marginYearsOutsidePeriod:
    "The years to reach the target margin must be at least 1 and no more than the forecast years, so the model's margin path is used.",
  liquidationNeedsForecastYears:
    "A sale of the assets needs at least one forecast year to happen in, so the business is valued as growing forever.",
  endValueIsNotLiquidation:
    "The proceeds count only when the end value is a sale of the assets, so this number is not used.",
};

export function ruleText(rule: string | null | undefined): string {
  return (rule && RULE_TEXT[rule]) || "The site kept the model's number for this input.";
}

/** A refusal message with the field name the server used replaced by its label. */
export function labErrorText(message: string): string {
  return message.replace(/\((\w+)\)/, (m, key: string) => {
    const f = BY_KEY.get(key as DcfLabInputName);
    return f ? `(${f.label})` : m;
  });
}

// ── From a converted story ───────────────────────────────────────────────

/** The story's stage count as lab years (lib/story.ts stageShapeLabel). */
const STAGE_YEARS: Record<1 | 2 | 3, { high: number; fade: number }> = {
  1: { high: 0, fade: 0 },
  2: { high: 5, fade: 0 },
  3: { high: 5, fade: 5 },
};

/**
 * Lab state seeded from a converted story: the revenue growth the story's
 * valuation used, its stage years, and each story number the story valuation
 * applied (target margin, sales to capital, stable return, the chance the
 * story ends and what owners get). A story number the site kept is left out,
 * so that field keeps the model's number.
 */
export function fromStory(storyRows: StoryRow[], storyChecks: StoryChecks): LabState {
  const state: LabState = {};
  const set = (key: DcfLabInputName, engine: number) => {
    state[key] = toDisplay(labField(key), engine);
  };
  const applied = (input: keyof StoryChecks["inputs"]) => {
    if (storyChecks.inputs[input]?.status !== "applied") return null;
    const row = storyRows.find((r) => r.input === input);
    return row?.value != null && Number.isFinite(row.value) ? row.value : null;
  };

  set("revenueGrowth", storyChecks.revenueGrowth.used);
  const years = STAGE_YEARS[storyChecks.stages.used] ?? STAGE_YEARS[3];
  state.highGrowthYears = years.high;
  state.fadeYears = years.fade;

  const margin = applied("targetMargin");
  if (margin != null) set("targetMargin", margin);
  const s2c = applied("salesToCapital");
  if (s2c != null) {
    set("salesToCapital", s2c);
    state.reinvestment = "salesToCapital";
  }
  const stable = applied("stableRoic");
  if (stable != null) set("stableReturn", stable);
  set("failureProbability", storyChecks.failureProbability);
  const distress = applied("distressProceeds");
  if (distress != null) set("distressProceeds", distress);
  return state;
}

// ── The three reason fields ──────────────────────────────────────────────

export const LAB_REASONS_TITLE = "Your Reasons";

/** The reason questions, and the input each one sits under. */
export const LAB_REASON_QUESTIONS: ReadonlyArray<{ id: string; under: DcfLabInputName; text: string }> = [
  {
    id: "indiv.lab.why_years",
    under: "highGrowthYears",
    text: "Why will {company} grow faster than the economy, and earn more than its cost of capital, for the number of years you set? Name the edge that keeps rivals out for that long and the evidence that it has held so far.",
  },
  {
    id: "indiv.lab.why_growth",
    under: "revenueGrowth",
    text: "Why will {company}'s revenue grow at the rate you set? Say where the extra sales come from (a growing market, share taken from named rivals, or higher prices) and what that growth will cost.",
  },
  {
    id: "indiv.lab.why_margin",
    under: "targetMargin",
    text: "Why will {company} earn the operating margin you set? Say what lets it keep prices above costs when rivals respond, and how that margin compares with what the best companies in the industry earn.",
  },
];

/**
 * The reason deck: one runtime group with the company's name filled in. It is
 * passed to QualitativeBlock through `groups`, never added to the static
 * QUALITATIVE_QUESTIONS list, so the page's bottom deck cannot render it a
 * second time. Empty when the name is missing.
 */
export function buildLabReasonDeck(companyName: string): RuntimeGroup[] {
  const questions: RuntimeQuestion[] = [];
  for (const q of LAB_REASON_QUESTIONS) {
    const text = fill(q.text, { company: companyName });
    if (text == null) return [];
    questions.push({ id: q.id, text });
  }
  return [{ title: LAB_REASONS_TITLE, questions }];
}

/** The one-question group that sits under one input. */
export function reasonGroupFor(deck: RuntimeGroup[], under: DcfLabInputName): RuntimeGroup[] {
  const meta = LAB_REASON_QUESTIONS.find((q) => q.under === under);
  const q = meta && deck[0]?.questions.find((x) => x.id === meta.id);
  return q ? [{ title: LAB_REASONS_TITLE, questions: [q] }] : [];
}
