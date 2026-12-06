import type { RuntimeQuestion } from "./types";

/**
 * Force forecast and evolution drivers (industry page). Text approved by the
 * owner on 2026-11-26 in `porterGaps.draft.md`; `porterGaps.conformance.test.ts`
 * holds this module to it. Kept apart from `industryForcesCopy.ts` and
 * `industryDecksB.ts` so those two keep matching their own approved drafts.
 *
 * Only rivalry and substitutes get a new question: existing questions already
 * ask the drivers of entry (`ind.evolve.5`), buyers (`ind.evolve.1`,
 * `ind.chain.3`, `ind.forces.buyers.3`) and suppliers (`ind.chain.3`,
 * `ind.forces.suppliers.4`). Every force gets the reader's own five-years-out
 * rating, reason first, which the radar draws beside today's.
 *
 * Sources (code comment only): Porter, Competitive Strategy Ch.8 (Evolutionary
 * Processes; Changes in Buyer Segments Served; Expansion (or Contraction) in
 * Scale; Changes in Input Costs and Exchange Rates; Changes in Industry
 * Boundaries; Structural Change in Adjacent Industries).
 */

export type ForceKey = "entry" | "rivalry" | "substitutes" | "buyers" | "suppliers";

/** The label on every five-years-out rating. */
export const FIVE_YEARS_OUT = "Five years out";

/** Saved under the industry scope, beside `ind.forces.<force>.rating`. */
export const FUTURE_RATING_IDS: Record<ForceKey, string> = {
  entry: "ind.forces.entry.future_rating",
  rivalry: "ind.forces.rivalry.future_rating",
  substitutes: "ind.forces.substitutes.future_rating",
  buyers: "ind.forces.buyers.future_rating",
  suppliers: "ind.forces.suppliers.future_rating",
};

export const FORCE_FORECAST_QUESTIONS: Partial<Record<ForceKey, RuntimeQuestion>> = {
  rivalry: {
    id: "ind.forces.rivalry.future",
    text: "Over the next five years, will competition here become harsher or calmer? Consider whether growth is slowing while capacity keeps arriving, whether weak companies will stay in rather than leave, and whether cheaper transport will bring in competitors from other regions. Once growth slows, companies can grow only by taking customers from each other.",
  },
  substitutes: {
    id: "ind.forces.substitutes.future",
    text: "Name a product that does not compete with this industry today but could do the same job for its buyers within five years, and say what would have to change for buyers to switch. New technology can turn an unrelated product into a substitute before either industry notices.",
  },
};

/** Shown in the Industry Evolution deck before its closing question `ind.evolve.5`. */
export const EVOLUTION_DRIVER_QUESTIONS: readonly { id: string; text: string }[] = [
  {
    id: "ind.evolve.6",
    text: "Are companies in this industry moving into their suppliers' or their customers' businesses, or pulling back out of them? A company that starts making its own inputs, or selling straight to end users, becomes a competitor to the firms it used to trade with.",
  },
  {
    id: "ind.evolve.7",
    text: "Name a group of customers this industry does not serve yet, or serves poorly, and say what that group would need: credit, service on site, a simpler standard product, or a different way to buy. A new customer group with different needs can change which companies have the size and skills to win.",
  },
  {
    id: "ind.evolve.8",
    text: "Decide whether the industry's growth or shrinkage, or a lasting change in a major cost such as wages, materials, energy, transport or an exchange rate, is changing the size a company needs to reach the lowest cost. The first company to build at the new efficient size usually takes the cost lead.",
  },
];
