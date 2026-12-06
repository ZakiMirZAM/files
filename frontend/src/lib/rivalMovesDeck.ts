import type { RuntimeGroup } from "./types";

/**
 * "Rivals' Next Moves" (company page). Porter's competitor analysis: future
 * goals, assumptions, current strategy and capabilities lead to a prediction of
 * each rival's next move, then to the company's best response. One question set
 * covers the whole rival group; the reader names the rivals in the answers, so
 * no question repeats once per rival. Text approved by the owner on 2026-11-26
 * in `porterGaps.draft.md` and held to it by `porterGaps.conformance.test.ts`.
 * Sources (code comment only): Porter, Competitive Strategy Ch.3 (Future
 * Goals, Assumptions, Current Strategy, Capabilities, Competitor Response
 * Profile, Picking the Battleground) and Ch.5 (Threatening Moves, Commitment).
 * `{company}` is filled with the company's name.
 */
export const RIVAL_MOVES_DECK_TITLE = "Rivals' Next Moves";

export const RIVAL_MOVES_QUESTIONS = [
  {
    id: "indiv.rival.goals",
    text: "Name the two or three rivals in the list above that matter most to {company}, and say what each one is trying to achieve over the next few years: gain share, protect its margins, or produce cash for a parent company that wants it elsewhere. A rival its parent treats as the core business fights far harder than one kept for its cash.",
  },
  {
    id: "indiv.rival.assumptions",
    text: "What does each of these rivals believe about itself or about this industry that may no longer be true, such as that its product is the best, its customers are loyal, or demand will keep growing? A rival that never questions a belief will not see the move that exploits it.",
  },
  {
    id: "indiv.rival.strategy",
    text: "Describe how each of these rivals competes today: what it sells, to which customers, at what price next to {company}, and through which channels. Every rival has a strategy, even one it has never written down, and it shows in what the rival actually does.",
  },
  {
    id: "indiv.rival.capabilities",
    text: "Decide what each rival could do if it chose to: how much cash, borrowing room and spare capacity it has to answer a move quickly, and how long it could carry losses. Capability shows what a rival can do; its goals and beliefs decide what it will do.",
  },
  {
    id: "indiv.rival.next_move",
    text: "Which of these rivals is least content with where it stands, and what is its most likely next move against {company}? A rival satisfied with its position rarely starts a fight, while a dissatisfied one with spare cash usually does.",
  },
  {
    id: "indiv.rival.response",
    text: "Write the response {company} should make to these rivals: where it should compete so that rivals are slow or unwilling to answer, which moves would provoke a rival into a fight it cannot afford to lose, and what {company} could commit to that would make a rival think twice before moving. The best response gains ground without starting a price war. No length limit; pull together everything from the questions above into the best complete picture you can.",
  },
] as const;

export function buildRivalMovesDeck({
  company,
  dataContext,
}: {
  company: string;
  dataContext: string;
}): RuntimeGroup[] {
  return [
    {
      title: RIVAL_MOVES_DECK_TITLE,
      questions: RIVAL_MOVES_QUESTIONS.map((q) => ({
        id: q.id,
        text: q.text.split("{company}").join(company),
        dataContext,
      })),
    },
  ];
}
