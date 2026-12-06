# Porter gaps: question review sheet (Slice 0, for owner approval)

Status: DRAFT. Nothing below is wired into the app yet. Slices 1 to 3 build these strings word for word after the owner approves them. Each slice adds a conformance test that holds the module to this sheet.

Process applied to every string:
1. Draft per `.claude/skills/question-maker/SKILL.md`.
2. Apply the section 9 checklist.
3. Do a humanizer pass, but skip its "personality" section.
4. Re-check that the humanizer pass kept the panel references and the teaching points.
5. Run the duplicate check (section 7) against `questions.ts`, `industryForcesCopy.ts`, `industryDecksB.ts`, `moatDirectionDeck.ts`, `comparisonQuestions.ts`, `connectQuestions.ts`, `backend/individualanalysis.py` and `backend/group_scoring.py`.

Grounding: Porter's Competitive Strategy, read in full:
- Ch.2: generic strategies
- Ch.3: competitor analysis
- Ch.5: competitive moves, skimmed for the best response
- Ch.8: industry evolution

The source references go in code comments only, never in the question text.

Owner rules applied:
- No new score or label.
- Ratings are reason first, number last.
- The questions are qualitative judgments about the future.
- Each question asks one thing, followed by one teaching sentence.
- No em dashes, no author names, straight quotes only.

---

## Slice 1. Company page: new deck "Rivals' Next Moves" (Q2)

- **Where it saves:** section `individual`, scope = ticker.
- **Context the deck shows:** the existing rival list (`GET /api/individual/{ticker}/rivals`).
- **Id family:** `indiv.rival.*`, a family already reserved in question-maker section 8.
- **Shape:** the reader names the rivals in the answers. One set of questions covers the whole rival group, so no question repeats once per rival.

| Id | Text | Porter DO applied | Duplicate check |
|---|---|---|---|
| `indiv.rival.goals` | Name the two or three rivals in the list above that matter most to {company}, and say what each one is trying to achieve over the next few years: gain share, protect its margins, or produce cash for a parent company that wants it elsewhere. A rival its parent treats as the core business fights far harder than one kept for its cash. | Goals tied to the parent and to the unit's portfolio role; not only financial goals | `ind.forces.rivalry.3` asks how DIVERSE the industry's rivals are (industry level, today). This question asks each rival's own FUTURE goals relative to {company}. Different ask. |
| `indiv.rival.assumptions` | What does each of these rivals believe about itself or about this industry that may no longer be true, such as that its product is the best, its customers are loyal, or demand will keep growing? A rival that never questions a belief will not see the move that exploits it. | Assumptions and blind spots, not facts | No existing question asks about rivals' beliefs or blind spots. NEW. |
| `indiv.rival.strategy` | Describe how each of these rivals competes today: what it sells, to which customers, at what price next to {company}, and through which channels. Every rival has a strategy, even one it has never written down, and it shows in what the rival actually does. | Current strategy read from actions (explicit or implicit) | `ind.sg_movement` asks where companies are DRIFTING on the group map. This question asks how each rival competes now. Different ask. |
| `indiv.rival.capabilities` | Decide what each rival could do if it chose to: how much cash, borrowing room and spare capacity it has to answer a move quickly, and how long it could carry losses. Capability shows what a rival can do; its goals and beliefs decide what it will do. | Quick response and staying power; capabilities alone do not predict | `ind.forces.entry.5` asks whether incumbents hold cash to fight ENTRANTS. This question asks each rival's capacity to answer {company}. Partial overlap, kept because the target differs. |
| `indiv.rival.next_move` | Which of these rivals is least content with where it stands, and what is its most likely next move against {company}? A rival satisfied with its position rarely starts a fight, while a dissatisfied one with spare cash usually does. | Ask about satisfaction before predicting moves | `comp.h2h.q3` asks what rivals do in a DOWNTURN ("two bad years"). This question asks their next offensive move in normal conditions. Different ask. |
| `indiv.rival.response` (closing) | Write the response {company} should make to these rivals: where it should compete so that rivals are slow or unwilling to answer, which moves would provoke a rival into a fight it cannot afford to lose, and what {company} could commit to that would make a rival think twice before moving. The best response gains ground without starting a price war. No length limit; pull together everything from the questions above into the best complete picture you can. | Pick the battleground; avoid the rival's sensitive points; commitment; no brute force | `ind.compete` asks how YOU would attack {company}. This question asks how {company} should respond to its rivals. Different ask. |

---

## Slice 2. Industry page: force forecast and evolution drivers (Q3)

### 2a. Force cards: five-years-out rating, plus new questions only where none exist

Each force card gets a reason-first rating `ind.forces.<force>.future_rating`, labelled "Five years out". The reader's own numbers draw a second outline on the radar chart.

**Duplicate check result:** existing questions already ask the drivers of three forces:
- Entry: `ind.evolve.5` (barriers rising, holding, or falling).
- Buyers: `ind.evolve.1` (buyer learning), `ind.chain.3` (buyer industry consolidating) and `ind.forces.buyers.3` (backward integration threat).
- Suppliers: `ind.chain.3` (supplier industry consolidating) and `ind.forces.suppliers.4` (forward integration threat).

So the entry, buyers and suppliers cards get the rating only, with no new question. New questions go only on rivalry and substitutes:

| Id | Text | Porter DO applied | Duplicate check |
|---|---|---|---|
| `ind.forces.rivalry.future` | Over the next five years, will competition here become harsher or calmer? Consider whether growth is slowing while capacity keeps arriving, whether weak companies will stay in rather than leave, and whether cheaper transport will bring in competitors from other regions. Once growth slows, companies can grow only by taking customers from each other. | Direction and mechanism; slowdown and exit barriers; changing geographic boundaries | `ind.forces.factors.1` asks whether PAST growth made the industry attractive or drew entrants. This question asks the FUTURE path of rivalry. Different ask. |
| `ind.forces.substitutes.future` | Name a product that does not compete with this industry today but could do the same job for its buyers within five years, and say what would have to change for buyers to switch. New technology can turn an unrelated product into a substitute before either industry notices. | Innovation redraws industry boundaries | `ind.forces.substitutes.1/.2` ask about TODAY'S substitutes and their trend. This question asks about a substitute that does not exist yet. Different ask. |

Rating label on all five cards (UI label, not a question): "Five years out". The reason field comes first, as on the existing rating.

### 2b. Evolution deck: three driver questions, shown before the closing question `ind.evolve.5`

| Id | Text | Porter DO applied | Duplicate check |
|---|---|---|---|
| `ind.evolve.6` | Are companies in this industry moving into their suppliers' or their customers' businesses, or pulling back out of them? A company that starts making its own inputs, or selling straight to end users, becomes a competitor to the firms it used to trade with. | Shifts in vertical integration; integrators become competitors | `ind.forces.buyers.3` and `ind.forces.suppliers.4` ask about THREATS from buyers or suppliers. This question asks about moves by the industry's OWN companies over time. Different actor. |
| `ind.evolve.7` | Name a group of customers this industry does not serve yet, or serves poorly, and say what that group would need: credit, service on site, a simpler standard product, or a different way to buy. A new customer group with different needs can change which companies have the size and skills to win. | Changes in buyer segments served | `indiv.story.new_customers` asks who switches to ONE company. This question asks about a new segment for the whole industry and what it needs. Different scope. |
| `ind.evolve.8` | Decide whether the industry's growth or shrinkage, or a lasting change in a major cost such as wages, materials, energy, transport or an exchange rate, is changing the size a company needs to reach the lowest cost. The first company to build at the new efficient size usually takes the cost lead. | Scale changes; input costs and exchange rates | No existing question asks about the efficient scale. NEW. |

---

## Slice 3. Company page: new section "Choose and Defend the Position" (Q4)

- **What the section shows above the deck:**
  - The existing `genericStrategy` figures, each as a value with "rank N of M": cost of goods plus SG&A to revenue, R&D to revenue, SG&A to revenue, revenue share, and gross margin gap.
  - The reader's own five force ratings from the industry page, read only.
  - The app applies no label.
- **Where it saves:** section `individual`, scope = ticker.
- **Id family:** `indiv.position.*`.

| Id | Text | Porter DO applied | Duplicate check |
|---|---|---|---|
| `indiv.position.choice` | Read the cost and margin figures above, each shown with {company}'s rank in its industry. Decide whether {company} competes on the lowest cost, on a product buyers will pay more for, or on serving one narrow group of customers better than broader rivals can, or whether it has made no clear choice. No single figure settles the answer: a high gross margin can come from a temporary shortage as easily as from a product buyers value. | No inference from one ratio; "no clear choice" (stuck in the middle) is an allowed answer | `ind.sg_stuck` and `ind.env.mature.6` scan the INDUSTRY map for stuck companies. This question makes the reader choose for {company} from its own figures. Different scope. |
| `indiv.position.forces` | Put the position you chose next to your five force ratings shown above. For each force, say whether the position protects {company} or leaves it exposed, and why. A low-cost company can be pushed on price only down to the cost of the next most efficient rival, and a company whose product buyers value has fewer buyers able to walk away. | How each strategy defends against each force | No existing question maps a company's position onto each force. NEW. |
| `indiv.position.durability` (closing) | How long can {company} hold this position, and what is most likely to wear it down: rivals copying its methods or building newer plants, buyers needing its special feature less as they learn, or broader rivals becoming cheap enough to win its narrow group? No length limit; pull together everything from the questions above into the best complete picture you can. | The risks of each generic strategy | `indiv.story.edge_duration` asks whether RETURNS stay above the cost of capital after growth ends, and `comp.h2h.q8` asks ahead or behind rivals in five years. This question asks which specific risk wears down the chosen POSITION. Partial overlap, kept because the decision differs. |

---

## Already added (owner text, word for word, not part of this approval)

`econ.pessimist`, `sec.pessimist`, `ind.pessimist`, `indiv.bubble_seller`, in `questions.ts` on 2026-11-26.
