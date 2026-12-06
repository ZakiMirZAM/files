# Power Formation: question template for young and unproven companies

Status: DRAFT template, 2026-11-27. Not wired into the app. Nothing committed.

## 1. Purpose

The new section answers one question for a young company: can this company create a competitive advantage that it does not hold yet, or does it already hold one that years of stable margins have not proven yet?

The section covers two cases.

| Case | Description | What the existing decks miss |
|---|---|---|
| A. Power not held yet | The company is in its first years of growth. Its numbers show no lasting advantage, because the advantage does not exist yet. | The 7 Powers deck asks for evidence of a power held today. A young company fails every question, so the deck gives it no credit. |
| B. Power held but not proven | The company has an advantage now, but losses or thin margins hide it, because the company spends heavily to grow. | The valuation engine reads only the company's own past margins and returns. Growth spending hides the advantage, so the engine gives no credit. |

The section is a deck of reasoning questions in the house voice. The reader writes each answer first. The AI tutor helps only after the reader has tried. The section adds no score, grade, or label.

## 2. When the section appears

1. The section appears when the Life-Cycle Stage reads "emerging" or "high growth".
2. The section also appears when the company reports an operating loss in any of the last three fiscal years, whatever its stage.
3. For a mature or declining company, the section stays closed. The reader can still open it.

## 3. Duplicate check

The questions below do not repeat these existing questions. Each new question asks how an advantage forms, or how to prove an advantage that the margins do not show yet.

| Existing question | What it asks | How the new deck differs |
|---|---|---|
| `ind.pw.*` (7 Powers) | Which powers does the company hold today? | The new deck asks which powers the company can still win at its stage, and how. |
| `indiv.moat_dir.powers` | Is each claimed power being built or worn down? | The new deck tests a power before the reader can claim it. |
| `indiv.story.edge`, `indiv.story.edge_duration` | What is the edge, and do returns stay above the cost of capital after growth ends? | The new deck asks for the source of the edge and the evidence that it is real under the losses. |
| `indiv.story.size` | Does size make the next customer easier to win? | The new deck asks whether the company wins the race for size while the window is open. |
| `indiv.story_test`, `indiv.big_market` | Is the growth story possible, plausible, probable? Are many rivals chasing a big market? | The new deck asks for a precedent for the advantage, and for the capital that is entering the niche now. |
| Growth Viability tier 5 | Is the growth story for a small or young company probable? | Growth Viability tests the growth rate. The new deck tests the source of the advantage. |

## 4. The deck: 28 questions

Deck title: "Power Formation". Question ids use the family `indiv.formation.*`. `{company}` is the company name.

The questions are in five groups. The groups go from the source of the advantage, to the evidence under the losses, to the risks, to the valuation.

### Group 1. Where the advantage comes from

**Q1. `indiv.formation.why_now`**
Name the specific change outside {company} that makes its product possible now and not ten years ago: a new technology that crossed a cost or speed threshold, a new law, a shift in who the customers are, or a change in how an industry is organized. Check that the change already shows in data today, not only in management's forecast. An advantage built on a change that has already happened carries far less risk than one that depends on a change the company must cause itself.

**Q2. `indiv.formation.invention`**
Does {company} have anything new (a product, a way of producing, a business model, or a brand), or is it a better-run version of what rivals already sell? Better execution, a cleaner app, and more testing do not count as new, because rivals copy operating improvements within a few years. Every lasting advantage starts with something new, and a company with nothing new can earn excess returns only until rivals catch up.

**Q3. `indiv.formation.compelling_value`**
Do customers adopt {company}'s product because it is many times better, faster, or cheaper for them, or because it is somewhat better, heavily marketed, or given away? Look for signs of strong pull: customers who pay more than planned, customers who bring other customers, and growth that continues when marketing spending stops. A product that is only slightly better spreads slowly and gives the company no time to build a barrier before rivals arrive, and only a change of that size reorders an industry.

### Group 2. Which advantage the company can still win

**Q4. `indiv.formation.window`**
Read {company}'s revenue growth row. Is the company still in explosive growth, or has its unit growth fallen below roughly 30 to 40 percent a year? Then name which kinds of advantage are still open to it. A company before takeoff can win only a business model that leaders refuse to copy or an exclusive resource. During explosive growth it can win scale, a network, or customer switching costs. Brand and hard-to-copy processes form only after years of stable operation. Once growth slows, scale, network, and switching-cost advantages can no longer be started, so a company that has not won one by then is unlikely to win it later.

**Q5. `indiv.formation.counter_position`**
Would the largest established company lose profit on its existing business if it copied {company}'s model today? Then say whether {company} has any edge over other newcomers that use the same model. An established company that refuses to copy a newcomer protects the newcomer only from itself, not from other newcomers with the same idea, and the protection fades as the established company's old business shrinks.

**Q6. `indiv.formation.cornered_resource`**
Does {company} control a scarce asset that rivals cannot get: a patent with years left to run, an exclusive contract, a unique data set, or a team that stays? Say whether the company secured the asset before its value was obvious, on terms that let the company keep the value. An asset bought at full price passes its value to the seller, and a star executive is not an exclusive resource unless the results continue without that person.

**Q7. `indiv.formation.takeoff_race`**
Read {company}'s share of industry revenue now and three years ago. Is the company pulling ahead of its nearest rival while the market still grows fast? Then say what the larger share gives it: costs that fall as volume grows because most costs are fixed, a product that becomes more useful as more people use it, or customers who lose time and money if they switch. Share won while a market grows fast is cheap, and share bought after growth slows is usually competed away.

**Q8. `indiv.formation.network_reach`**
If {company} claims a network advantage, does winning one city, country, or customer group make winning the next one easier, or does each market have to be won again from zero? A network that stays local supports a modest share in each market. Only a network that spreads from one market to the next supports a dominant share of the whole market.

### Group 3. Evidence of a real advantage under the losses

**Q9. `indiv.formation.unit_economics`**
Read the gross margin and operating margin rows. Then remove the spending aimed at future growth (research, sales and marketing to win new customers, and new locations) from the operating loss. Does the business that already exists earn a positive margin? Many young companies report losses because the accounts expense their investment in growth. A company that loses money on each sale, before any growth spending, has no hidden advantage to find.

**Q10. `indiv.formation.cohorts`**
In the annual report or investor presentation, find what {company} discloses about groups of customers by the year they joined: retention, revenue per customer, or revenue kept from existing customers. Do newer groups stay and spend at least as much as older groups did at the same age, and do older groups stop shrinking after a few years? Totals for users and revenue can rise while every group of customers is worse than the last one, so only the view by joining year shows whether the business is improving.

**Q11. `indiv.formation.growth_engine`**
Say which single engine drives {company}'s growth: existing customers who stay and buy more, customers who bring in new customers, or paid sales and marketing. Then read the one measure that decides that engine: the share of customers kept each year, the number of new customers each customer brings, or the profit from a customer compared with the cost to win that customer. The direction of that measure over the last three years says more about the future than its level does today.

**Q12. `indiv.formation.acquisition_cost`**
When {company} increased its sales and marketing spending, did it win new customers at the same cost per customer or at a higher cost? Then say whether {company} earns more from each customer than its rivals do. Competition raises the cost of every source of new customers over time, and only a company that earns more per customer than its rivals can keep paying that rising cost.

**Q13. `indiv.formation.price_holds`**
Has {company} held its price, or its share of each transaction, while new rivals entered and while cheaper or free alternatives appeared? Compare its price with the main rival's price. A price that survives new competition is the clearest outside sign that entry is restricted and that customers value the product, while a company that wins only by charging less has no margin to survive on.

**Q14. `indiv.formation.mainstream_proof`**
Are {company}'s reference customers using the product in daily operations, in the same industry as the next buyers, and buying again? Or are the early sales a few large custom projects and trials for enthusiastic first buyers? First buyers accept an unfinished product to gain an edge, but mainstream buyers wait until companies like theirs have used the product successfully, so early sales do not prove that a mainstream market exists.

**Q15. `indiv.formation.beachhead`**
Does {company} lead one specific customer group, such as one industry or one type of buyer, with a large share of that group's new orders? Or does it hold small shares of many groups? Then say whether the company has already moved from its first group into a second one. Customers in a group that has chosen a leader recommend that leader to each other and help keep it in place, while small shares in many groups create no such support.

**Q16. `indiv.formation.first_in_mind`**
When buyers name the product category, do they name {company}, or do they name a rival or a general term? Check whether the company's name is used for the category itself, and whether first-time buyers in the category choose it most often. A company that owns the category in the buyer's mind holds a position that is very costly to take away, while a company that was first to market but not first in the buyer's mind holds no such position.

**Q17. `indiv.formation.whole_product`**
Can a mainstream customer get the full result from {company} today without building the missing pieces: the connections to other systems, the service, the training, and the add-ons from other companies? Count the other companies that build products, services, or training around {company}'s product, and check that the payment systems, standards, rules, and infrastructure customers need already exist. An advantage cannot form while the surrounding pieces are missing. Once the core products of rivals look alike, customers choose the most complete solution, and the other companies that build around the leader make the lead harder to take away.

**Q18. `indiv.formation.margin_choice`**
Is {company}'s low margin a choice or a result of competition? Check whether its oldest markets, products, or customer groups already earn a high margin while the new ones absorb the investment, and whether it prices below rivals to gain share on purpose. If the company prices low for volume, check that its cost per unit falls fast enough to make that price profitable at scale. A low margin chosen to win a leading position differs from a low margin forced by rivals, and only the first can turn into a high margin later.

**Q19. `indiv.formation.after_sale`**
Does {company} make money after the first sale: from consumables, service, upgrades, more seats, or more usage by customers it already has? Compare the gross margin on that repeat revenue with the margin on the first sale, and check whether {company} or another company captures the repeat purchases. The first sale happens when the buyer is most careful about price, so the profit of an installed base comes later, and it belongs to the company only when rivals cannot take the follow-on purchases.

### Group 4. What could stop the advantage from lasting

**Q20. `indiv.formation.category_peak`**
Would {company}'s margin survive if growth in its whole category stopped next year? Compare its margin with the margins of weaker rivals in the same category, and say whether its lead over them is measured in months or in years. In a new category even weak companies earn good margins while demand grows faster than supply, and total industry profit rises, peaks, and falls, so only a company with a lasting edge keeps its margin after the peak.

**Q21. `indiv.formation.incumbent_response`**
Has any established company named {company}'s market as a priority, launched a copy, or bought a rival in the same space? Then list where {company} shares suppliers, sales channels, or partners with the established companies. A newcomer is safe while the established companies do not want its market, and the protection ends when they decide they do, especially when they already control the channels the newcomer depends on.

**Q22. `indiv.formation.capital_inflow`**
How much new money has entered {company}'s niche in the last two years through share offerings, private funding rounds, and new capacity? Add up the market share that the prices of all funded rivals imply. If the total is above 100 percent of the market, some of them must fail. High expected returns attract capital, and the supply of new competitors, more than customer demand, usually decides the profits that are left.

**Q23. `indiv.formation.future_barrier`**
When {company}'s industry stops growing fast, which barrier will protect profits: size and low cost, a trusted brand, control of the channels to customers, or high costs for customers to switch? Is {company} building that barrier now? The barriers that protect a young company (early technology, scarce know-how) usually weaken as the industry grows, because knowledge spreads through suppliers, former staff, and copying, and the barriers of a mature industry favor whoever built them during growth.

**Q24. `indiv.formation.self_attack`**
Since its first success, has {company} kept raising its research spending, cut its own prices as its costs fell, and replaced its own products before rivals could? A leader that keeps prices high and research flat after success funds the newcomers that will replace it. Then say whether the company has launched a second successful product without the founders doing the work themselves, because an advantage that depends on a few people ends when they leave.

### Group 5. Survival, the outside view, and the valuation

**Q25. `indiv.formation.funding`**
Can {company} fund its plan until it earns a profit without selling new shares at a lower price? Read its cash, its yearly cash burn, and the share of pay it makes in stock. Then say whether the company would survive if investors stopped funding its whole sector for two years, and check whether overhead grows faster than revenue. A young company that depends on its share price to raise money and pay staff can lose the advantage it is building when its share price falls, and overhead that outgrows revenue is the first visible sign that a growing company is losing control of its costs.

**Q26. `indiv.formation.outside_view`**
Name a company that already built the same kind of advantage, and compare {company} with that company at the same age: revenue, gross margin, retention, and share of its market. Then estimate how many companies tried the same strategy and failed. Investors study the winners of a strategy and rarely see the companies that had the same traits and failed, so an advantage story is believable only when a precedent exists and the company's record so far matches it.

**Q27. `indiv.formation.signposts`**
Name the two figures that you will check over the next two years to learn whether {company}'s advantage is forming, and say which result would prove you wrong. Choose figures that the company reports now, such as retention, cost to win a customer, price compared with rivals, or share of new orders in its main customer group. Signposts named in advance turn a story into a claim you can test, and they show a change before reported profit does.

**Q28. `indiv.formation.synthesis`**
Write the full account of the advantage {company} is building: which kind of advantage, why it can be won at the company's stage, what evidence under the losses shows it is real, what could stop it, and how long it can last once it is built. Then say what that account means for the valuation: which mature company with the same business model sets the margin {company} can reach, how many years its returns can stay above the cost of capital and which barrier holds them there, and what chance there is that the company fails before it gets there. No length limit; pull together everything from the questions above into the best complete picture you can.

## 5. From answers to valuation inputs

The engine now credits only advantages that past margins and returns prove. The table shows which answers can replace that rule for a young company. Each change needs owner approval, because it changes money math used across the site (LARGE size).

| Input | Engine rule now | What the answers can set | Questions |
|---|---|---|---|
| Target operating margin | Own 5-year median or current margin. For a loss-making company, the industry margin. | The margin of a mature company with the same business model and a similar scale. Reached along a path over the explicit period. | Q9, Q18, Q26, Q28 |
| Perpetual return on new capital | WACC plus a share of past excess return, which needs 4 of 5 years above WACC. A young company gets no excess. If its ROIC is below WACC, it keeps that low return forever. `moat_documented` exists but no code sets it. | Let a documented barrier (Q5 to Q8, Q23) set `moat_documented` or a modest excess for the named barrier. | Q5 to Q8, Q23, Q28 |
| Length of the high-growth period | Life-cycle stage, current excess return, and size. | Years tied to the named barrier, checked against the period the current price implies. | Q4, Q23, Q28 |
| Sales-to-capital | The company's short history. | The business model: light assets, or heavy assets such as plants and networks. | Q9, Q11 |
| Chance of failure | Not modeled separately. | An explicit probability with a sale value, from Q25 and the base rates in Q26. | Q25, Q26 |
| Market share at year 10 | Story DCF input. | The network reach (Q8) and the leadership of a customer group (Q15). | Q7, Q8, Q15 |

## 6. Source map (for code comments only, never in question text)

| Question | Main sources in the vault |
|---|---|
| Q1 | Drucker, Innovation and Entrepreneurship (seven sources); Maples, Pattern Breakers (inflections) |
| Q2 | Helmer, 7 Powers Ch.8 (invention as first cause) |
| Q3 | Helmer Ch.8 (compelling value); Maples (desperate early customers) |
| Q4 | Helmer Ch.9 (Power Progression) |
| Q5 | Helmer Ch.3 (Counter-Positioning); Christensen, Innovator's Dilemma (value networks) |
| Q6 | Helmer Ch.6 (Cornered Resource, five tests) |
| Q7 | Helmer Ch.9; Porter, Competitive Advantage Ch.5 (first-mover conditions) |
| Q8 | Damodaran, Narrative and Numbers Ch.8 and Ch.14 (local versus global networks) |
| Q9 | Damodaran, Investment Valuation Ch.22 and Ch.23 (growth spending as capital) |
| Q10, Q11 | Ries, The Lean Startup (cohorts, engines of growth) |
| Q12 | Ries (cost per acquisition bid up); Blank and Dorf, Startup Owner's Manual (metrics that matter) |
| Q13 | Magretta, Understanding Michael Porter (relative price and cost); Dorsey, Little Book That Builds Wealth Ch.5; Mullins, The Knack |
| Q14, Q15 | Moore, Crossing the Chasm (pragmatists, beachhead) |
| Q16 | Ries and Trout, Positioning and The 22 Immutable Laws of Marketing (law of leadership, law of the mind) |
| Q17 | Moore (whole product); McGrath, Seeing Around Corners Ch.4 (incomplete ecosystems) |
| Q18 | Chancellor, Capital Returns Ch.2; Helmer (Vanguard: value through share, not margin); Grove, Only the Paranoid Survive Ch.5 (price for volume, then work on cost) |
| Q19 | Slywotzky, The Art of Profitability (installed base, after-sale, customer solution profit) |
| Q20 | Slywotzky (profit parabola, time profit); Perez, Technological Revolutions and Financial Capital (frenzy and turning point) |
| Q21 | Christensen, Seeing What's Next Ch.2 and Ch.3 (co-option, value-network overlap) |
| Q22 | Chancellor, Capital Returns (supply response); Damodaran Ch.7 (big market delusion) |
| Q23 | Porter, Competitive Strategy Ch.8 and Ch.10 (mobility barriers change with industry evolution) |
| Q24 | Drucker (defending a lead); Christensen, Innovator's Dilemma Ch.8 (resources, processes, values) |
| Q25 | Rappaport and Mauboussin, Expectations Investing (reflexivity); Drucker Ch.3 (new venture) |
| Q26 | Damodaran Ch.7 (possible, plausible, probable); Mauboussin, The Success Equation Ch.2 and Ch.10 |
| Q27 | Porter Ch.10 (scenarios and signposts); Expectations Investing (leading indicators) |
| Q28 | Damodaran, Investment Valuation Ch.12 and Ch.23 |
