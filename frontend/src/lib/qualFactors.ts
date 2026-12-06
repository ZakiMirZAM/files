// Other qualitative factors: where each one belongs in a valuation.
//
// The rule behind the table: one factor changes one input, one time. A
// factor already carried by margins, returns or the growth period must not
// also move the discount rate, and a risk weighted by a probability must
// not also raise the discount rate. The reader records which input each
// factor changed and why; the helpers below only check the reader's own
// record (a factor written against two inputs, an input with no reason).
// They give no score.

export const LAB_INPUTS = [
  "baseRevenue",
  "revenueGrowth",
  "targetMargin",
  "marginToday",
  "salesToCapital",
  "returnOnCapital",
  "stableReturn",
  "highGrowthYears",
  "fadeYears",
  "stableGrowth",
  "beta",
  "equityRiskPremium",
  "costOfDebt",
  "failureProbability",
  "distressProceeds",
  "probabilityOfChange",
  "adjustmentAfter",
] as const;

export type LabInput = (typeof LAB_INPUTS)[number];

export type BelongsIn =
  | "cashFlows"
  | "growth"
  | "growthPeriod"
  | "discountRate"
  | "probability"
  | "afterValuation";

export const BELONGS_LABEL: Record<BelongsIn, string> = {
  cashFlows: "Cash flows",
  growth: "Growth",
  growthPeriod: "Length of the growth period",
  discountRate: "Discount rate",
  probability: "Probability of an event",
  afterValuation: "Adjustment after the valuation",
};

export type QualFactor = {
  id: string;
  name: string;
  belongsIn: BelongsIn;
  alsoIn?: BelongsIn;
  input: LabInput;
  evidence: string;
  mistake: string;
};

export const QUAL_FACTORS: readonly QualFactor[] = [
  {
    id: "governance-share-structure",
    name: "Governance and share structure",
    belongsIn: "probability",
    input: "probabilityOfChange",
    evidence:
      "Value the company as it is run today and as it would be run well, then judge how likely a change in management is given the board, the voting rights and the share classes.",
    mistake:
      "Raising the beta for poor governance, when what it really lowers is the chance that a badly run company gets fixed.",
  },
  {
    id: "accounting-quality",
    name: "Accounting quality",
    belongsIn: "cashFlows",
    input: "marginToday",
    evidence:
      "Restate the base-year earnings and invested capital after checking how much of profit turns into cash and how large the accruals are.",
    mistake:
      "Raising the discount rate for low-quality earnings instead of fixing the base-year numbers, and adding a failure probability only when the risk of fraud is material.",
  },
  {
    id: "regulation-legal-risk",
    name: "Regulation and legal risk",
    belongsIn: "probability",
    alsoIn: "cashFlows",
    input: "failureProbability",
    evidence:
      "Value the company with and without an adverse ruling and weight the two by the chance of the ruling, while an ongoing compliance cost goes into the cash flows instead.",
    mistake:
      "Using the discount rate for a single yes-or-no regulatory event, which it handles badly.",
  },
  {
    id: "customer-supplier-concentration",
    name: "Customer and supplier concentration",
    belongsIn: "cashFlows",
    alsoIn: "probability",
    input: "targetMargin",
    evidence:
      "Use the top customer's share of revenue and the contract terms to set the margin, and run a scenario in which that customer leaves, weighted by its chance.",
    mistake:
      "Putting this in the discount rate, when the risk belongs to this one company and an investor who holds many stocks is not paid for bearing it.",
  },
  {
    id: "key-person-dependence",
    name: "Key-person dependence",
    belongsIn: "cashFlows",
    alsoIn: "probability",
    input: "targetMargin",
    evidence:
      "Value the company twice, with and without the person, and multiply the gap by the chance that the person leaves.",
    mistake:
      "Applying a flat rule-of-thumb discount, when the issue is mostly real for small service businesses and much smaller for large companies.",
  },
  {
    id: "culture-employee-quality",
    name: "Culture and employee quality",
    belongsIn: "cashFlows",
    alsoIn: "growthPeriod",
    input: "salesToCapital",
    evidence:
      "Compare revenue and profit per employee and staff turnover with peers, and lengthen the growth period only when rivals cannot hire the same talent.",
    mistake:
      "Giving culture any value when it cannot be tied to margin, turnover or how efficiently the company reinvests.",
  },
  {
    id: "environmental-social-liabilities",
    name: "Environmental and social liabilities",
    belongsIn: "afterValuation",
    alsoIn: "probability",
    input: "adjustmentAfter",
    evidence:
      "Subtract the present value of known clean-up or carbon-cost obligations from the disclosed provisions, and weight contingent ones by their chance.",
    mistake:
      "Cutting the discount rate for a good rating while the same benefits are already projected in the cash flows.",
  },
  {
    id: "cyclicality-macro-exposure",
    name: "Cyclicality and macro exposure",
    belongsIn: "cashFlows",
    alsoIn: "discountRate",
    input: "marginToday",
    evidence:
      "Set the base-year operating income at its average margin over a full cycle, and leave the market-wide part of the risk to the beta.",
    mistake:
      "Valuing the company on peak earnings instead of valuing it on normal earnings first and adding a view on the cycle afterwards.",
  },
  {
    id: "country-risk",
    name: "Country risk",
    belongsIn: "discountRate",
    alsoIn: "probability",
    input: "equityRiskPremium",
    evidence:
      "Set the equity risk premium from where the company earns its revenue, not where it is incorporated, and treat a takeover by the state as a separate probability.",
    mistake:
      "Putting nationalisation or expropriation into the discount rate, when it is a single event that belongs in a probability.",
  },
  {
    id: "currency-risk",
    name: "Currency risk",
    belongsIn: "cashFlows",
    alsoIn: "discountRate",
    input: "revenueGrowth",
    evidence:
      "Keep the cash flows and the cost of capital in the same currency, converting the cost of capital by the gap in expected inflation between the two currencies.",
    mistake:
      "Adding a separate currency risk premium on top, when a sudden devaluation of a fixed rate is a single event that may break the story.",
  },
  {
    id: "technological-disruption",
    name: "Technological disruption",
    belongsIn: "growthPeriod",
    input: "highGrowthYears",
    evidence:
      "Shorten the growth period and speed up the fade when market shares are unstable and the company sells the technology rather than using it.",
    mistake:
      "Raising the discount rate for disruption, when it shortens how long the cash flows last rather than changing the beta.",
  },
  {
    id: "optionality",
    name: "Optionality",
    belongsIn: "afterValuation",
    input: "adjustmentAfter",
    evidence:
      "Value an option separately only when the first investment is needed for the later one, the company has an exclusive right or a strong advantage on the later one, and that advantage lasts.",
    mistake:
      "Calling any hoped-for expansion an option, when growth that already includes the expansion means the option is already in the valuation.",
  },
  {
    id: "illiquidity",
    name: "Illiquidity",
    belongsIn: "afterValuation",
    input: "adjustmentAfter",
    evidence:
      "Apply a discount that is smaller for larger and profitable companies and close to nothing for a listed stock that trades every day.",
    mistake:
      "Applying a private-company rule of thumb to a listed stock, or applying both a discount and a higher required return.",
  },
  {
    id: "complexity",
    name: "Complexity",
    belongsIn: "afterValuation",
    input: "adjustmentAfter",
    evidence:
      "Size a discount from how hard the filings are to read, such as the number of segments and pages, and from how conglomerates trade against focused peers.",
    mistake:
      "Applying a discount with no reason beyond complexity itself, when the real case is that opaque companies tend to hide bad news, so negative surprises cluster there.",
  },
];

const BY_ID: ReadonlyMap<string, QualFactor> = new Map(QUAL_FACTORS.map((f) => [f.id, f]));

/** The factor with this id, or undefined. */
export function byId(id: string): QualFactor | undefined {
  return BY_ID.get(id);
}

export function isLabInput(key: string): key is LabInput {
  return (LAB_INPUTS as readonly string[]).includes(key);
}

/** One row of the reader's record: the input a factor changed and why. */
export type FactorEntry = { factorId: string; input: string; reason: string };

/** Factor ids the reader recorded against more than one input, in first-seen order. */
export function doubleCounts(entries: readonly FactorEntry[]): string[] {
  const inputs = new Map<string, Set<string>>();
  for (const e of entries) {
    const input = e.input.trim();
    if (input === "") continue;
    const set = inputs.get(e.factorId) ?? new Set<string>();
    set.add(input);
    inputs.set(e.factorId, set);
  }
  return [...inputs].filter(([, set]) => set.size > 1).map(([id]) => id);
}

/** Entries that name an input but give no reason. */
export function missingReasons(entries: readonly FactorEntry[]): FactorEntry[] {
  return entries.filter((e) => e.input.trim() !== "" && e.reason.trim() === "");
}
