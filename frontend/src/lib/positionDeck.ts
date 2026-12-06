import type { RuntimeGroup } from "./types";

/**
 * The "Choose and Defend the Position" deck on the company page. Question text
 * approved by the owner 2026-11-26 in porterGaps.draft.md, placed word for
 * word. Sources (comment only, never shown): Porter, Competitive Strategy
 * ch.2 (Three Generic Strategies; Stuck in the Middle; Risks of the Generic
 * Strategies). {company} is filled with the company's name. The page shows
 * figures and the reader's own force ratings; it never labels the position.
 */
export const POSITION_DECK_TITLE = "Choose and Defend the Position";

/** MetricTerm keys for the figure labels on the section, only where a
 *  definition resolves (positionDeck.test.ts checks each). Cost of goods plus
 *  SG&A and share of industry revenue have no definition, so stay plain. */
export const POSITION_METRICS = {
  grossMargin: "Gross Margin",
  rdToRevenue: "R&D / revenue",
  sgaToRevenue: "SG&A / Sales",
} as const;

export const POSITION_QUESTIONS = [
  {
    id: "indiv.position.choice",
    text: "Read the cost and margin figures above, each shown with {company}'s rank in its industry. Decide whether {company} competes on the lowest cost, on a product buyers will pay more for, or on serving one narrow group of customers better than broader rivals can, or whether it has made no clear choice. No single figure settles the answer: a high gross margin can come from a temporary shortage as easily as from a product buyers value.",
  },
  {
    id: "indiv.position.forces",
    text: "Put the position you chose next to your five force ratings shown above. For each force, say whether the position protects {company} or leaves it exposed, and why. A low-cost company can be pushed on price only down to the cost of the next most efficient rival, and a company whose product buyers value has fewer buyers able to walk away.",
  },
  {
    id: "indiv.position.durability",
    text: "How long can {company} hold this position, and what is most likely to wear it down: rivals copying its methods or building newer plants, buyers needing its special feature less as they learn, or broader rivals becoming cheap enough to win its narrow group? No length limit; pull together everything from the questions above into the best complete picture you can.",
  },
] as const;

export function buildPositionDeck({
  company,
  dataContext,
}: {
  company: string;
  dataContext: string;
}): RuntimeGroup[] {
  return [
    {
      title: POSITION_DECK_TITLE,
      questions: POSITION_QUESTIONS.map((q) => ({
        id: q.id,
        text: q.text.split("{company}").join(company),
        dataContext,
      })),
    },
  ];
}
