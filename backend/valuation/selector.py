"""Model-structure selection (Damodaran Ch. 12/13/14/15 decision rules).

Which cash-flow track, how many stages, and how long a high-growth period a
firm deserves are DECISIONS THE BOOK MAKES FROM OBSERVABLES, not free
parameters:

  * track — financials are valued on dividends ("we have no choice": a bank's
    reinvestment is unobservable), non-financials on FCFF (the safe default
    whenever the debt ratio may change, Ch. 15), loss-makers on the
    revenue-driven n-stage path (Ch. 11/22);
  * high-growth period length — Ch. 12's three factors (size, current excess
    returns, competitive advantage via the life-cycle stage), mapped to the
    book's own archetypes: Con Ed 0 years, P&G 5, Amgen 10;
  * stage count — already-stable firms take a single-stage perpetuity;
    moderate growers a two-stage ("a firm growing at 7 percent... more
    reasonable than one growing at 40 percent"); very high growth (the >25%
    rule of thumb) or multi-dimensional change takes three stages with a
    transition;
  * the H model — a cross-check only, for high-payout firms whose growth is
    already declining (Vodafone's profile).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Mapping, Optional

__all__ = ["ModelChoice", "high_growth_period", "select_model",
           "VERY_HIGH_GROWTH", "H_MODEL_MIN_PAYOUT",
           "ModelType", "MODEL_TYPES", "MODEL_TYPE_IDS", "model_type",
           "recommend_model_type"]

# Ch. 13.6 footnote: "growth rates over 25 percent would qualify as very high
# when the stable growth rate is 6 to 8 percent" — the three-stage trigger.
VERY_HIGH_GROWTH = 0.25
# The H model needs "high growth and high payout" — a firm paying out less
# has no dividend base for the model to work from (Ch. 13.5).
H_MODEL_MIN_PAYOUT = 0.40
# An excess return below this is noise, not a competitive advantage.
_EXCESS_SMALL = 0.02
# An excess return above this is a durable advantage worth a long window.
_EXCESS_LARGE = 0.08
# Ch. 12 size factor: small firms in large markets sustain excess returns
# longest. $5B mirrors the synthetic-rating size split used elsewhere.
_SMALL_CAP = 5e9


@dataclass(frozen=True)
class ModelChoice:
    track: str                    # "ddm" | "fcff" | "nstage"
    stages: int                   # recommended stage count: 1 | 2 | 3
    high_growth_years: int        # 0 | 5 | 10
    archetype: str                # "con-ed" | "pg" | "amgen"
    rationale: list[str] = field(default_factory=list)
    h_model_applicable: bool = False


def high_growth_period(stage: Optional[str],
                       excess_return: Optional[float],
                       size_usd: Optional[float],
                       g_fund: Optional[float],
                       rf: float) -> tuple[int, str, list[str]]:
    """Ch. 12's three determinants, scored to the book's archetypes.

    Returns (years, archetype, rationale sentences)."""
    reasons: list[str] = []
    score = 0

    if stage in ("emerging", "growth"):
        score += 2
        reasons.append("The company is still in its "
                       f"{'young' if stage == 'emerging' else 'high'}-growth "
                       "phase of the life cycle, which argues for a long "
                       "high-growth window.")
    elif stage == "mature":
        score += 1
        reasons.append("The company's revenue and margin history read as "
                       "mature, so the high-growth window is short.")
    elif stage == "declining":
        reasons.append("The company's history reads as declining; a "
                       "perpetual-decline stable model fits better than any "
                       "high-growth phase.")
    else:
        score += 1

    if excess_return is not None:
        if excess_return >= _EXCESS_LARGE:
            score += 2
            reasons.append(f"Returns run {excess_return:.0%} above the cost of "
                           "capital; an advantage that wide usually erodes "
                           "slowly, which lengthens the high-growth period.")
        elif excess_return >= _EXCESS_SMALL:
            score += 1
            reasons.append(f"Returns exceed the cost of capital by "
                           f"{excess_return:.0%}, a modest advantage that "
                           "competition should close over a few years.")
        else:
            reasons.append("Returns do not meaningfully exceed the cost of "
                           "capital; growth without excess returns adds no "
                           "value, so the high-growth window is short.")

    if size_usd is not None and size_usd < _SMALL_CAP and score > 0:
        score += 1
        reasons.append("A smaller company has more room to run before its own "
                       "scale becomes the constraint.")

    already_stable = (
        stage in ("mature", "declining")
        and (excess_return is None or excess_return < _EXCESS_SMALL)
        and (g_fund is None or g_fund <= rf)
    )
    if already_stable:
        reasons.append("Growth at or below the risk-free rate with no excess "
                       "returns is stable growth already; the perpetuity "
                       "starts today (the Con Ed case).")
        return 0, "con-ed", reasons

    if g_fund is not None and g_fund > VERY_HIGH_GROWTH:
        reasons.append(f"Fundamental growth of {g_fund:.0%} is far above any "
                       "stable rate; growth, reinvestment and risk all have to "
                       "change on the way down, which takes a transition "
                       "phase (the Amgen case).")
        return 10, "amgen", reasons

    if score >= 4:
        reasons.append("Taken together, the advantages support roughly a "
                       "decade of above-stable growth with a gradual descent "
                       "(the Amgen case).")
        return 10, "amgen", reasons
    reasons.append("A five-year high-growth window with an abrupt shift to "
                   "stable growth fits a moderate advantage (the P&G case).")
    return 5, "pg", reasons


def select_model(*,
                 fcff_ok: bool,
                 stage: Optional[str],
                 excess_return: Optional[float],
                 size_usd: Optional[float],
                 g_fund: Optional[float],
                 rf: float,
                 roic: Optional[float],
                 margin_current: Optional[float],
                 payout: Optional[float],
                 historical_growth: Optional[float]) -> ModelChoice:
    """The consolidated decision table."""
    rationale: list[str] = []

    if not fcff_ok:
        track = "ddm"
        rationale.append("For a financial company the reinvestment that drives "
                         "a cash-flow model is not observable, so the "
                         "valuation rests on the dividends the company "
                         "actually pays (with the FCFE regulatory-capital "
                         "model alongside).")
    elif roic is None or roic <= 0 or (margin_current is not None
                                       and margin_current < 0):
        track = "nstage"
        rationale.append("With negative returns on capital, growth cannot be "
                         "read off earnings; the valuation builds from the "
                         "revenue path, a margin that converges on the "
                         "industry's, and reinvestment tied to sales (the "
                         "young-company method).")
    else:
        track = "fcff"
        rationale.append("The firm model (FCFF at the cost of capital) is the "
                         "dependable choice whenever the mix of debt and "
                         "equity could shift over time.")

    n, archetype, period_reasons = high_growth_period(
        stage, excess_return, size_usd, g_fund, rf)
    rationale.extend(period_reasons)

    stages = 1 if n == 0 else (2 if n == 5 else 3)
    if track == "nstage":
        # The revenue-driven path always carries a full explicit period —
        # a loss-maker is never "already stable".
        stages = max(stages, 3)
        n = max(n, 10)
        archetype = "amgen"

    h_ok = bool(payout is not None and payout >= H_MODEL_MIN_PAYOUT
                and historical_growth is not None and g_fund is not None
                and historical_growth > (g_fund if g_fund is not None else 0)
                and stage in ("mature", "declining", None))

    return ModelChoice(track=track, stages=stages, high_growth_years=n,
                       archetype=archetype, rationale=rationale,
                       h_model_applicable=h_ok)


# ── Model types (Slice 5) ───────────────────────────────────────────────────
# A model type is a PRESET on the existing engines: a stage shape, a few
# inputs loaded differently, and an end-value rule. It is a suggestion with
# its reasons shown; the reader picks. Nothing here is saved for a company.
#
# Sources (code comments only; reader-facing text names no author or book):
#   * stable / two_stage / three_stage / long_growth: Damodaran, Investment
#     Valuation ch. 12 (length of the high-growth period; Con Ed 0, P&G 5,
#     Amgen / Lilly 10) and the owner's DCF notes ch. 6-7 (large advantage:
#     5 to 10 high-growth years then 5 or more fade years).
#   * linear_fade: Investment Valuation ch. 13 (H model geometry); for a firm
#     model the fade is built year by year (three stages, zero high years).
#   * cyclical: Investment Valuation ch. 22 (normalized margin over a cycle,
#     reached in one to two years; terminal value on mid-cycle profit).
#   * declining / liquidation: Investment Valuation ch. 12 (negative stable
#     growth, -5% to -10%) and ch. 22 (finite life, liquidation value);
#     "Valuing Distressed and Declining Companies" (Sears: -5% for 5 years,
#     then a stable core), hence the (5, 0) default shape.
#   * young / distressed: Investment Valuation ch. 23 (revenue, target
#     margin, sales to capital, failure probability) and ch. 30 / ch. 22
#     (distress as a probability, never a higher discount rate).

@dataclass(frozen=True)
class ModelType:
    id: str
    name: str
    when_it_fits: str
    track: str                    # "fcff" | "fcffSalesToCapital" | "equity"
    high_years: int
    fade_years: int
    end_value: str                # "perpetuity" | "liquidation"
    preset_hints: Mapping[str, Any]
    how_it_works: str

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "whenItFits": self.when_it_fits,
            "track": self.track,
            "shape": {"highYears": self.high_years, "fadeYears": self.fade_years},
            "endValue": self.end_value,
            "presetHints": dict(self.preset_hints),
            "howItWorks": self.how_it_works,
        }


def _mt(id_, name, when, track, high, fade, end, hints, how) -> ModelType:
    return ModelType(id_, name, when, track, high, fade, end,
                     MappingProxyType(dict(hints)), how)


MODEL_TYPES: tuple[ModelType, ...] = (
    _mt("stable", "Stable growth",
        "Growth is at or below the risk-free rate and the return on capital "
        "is within 2 points of the cost of capital.",
        "fcff", 0, 0, "perpetuity", {},
        "Next year's cash flow grows at one steady rate forever. The value is "
        "that cash flow divided by the cost of capital minus the growth rate."),
    _mt("two_stage", "Two stages",
        "The return on capital is 2 to 8 points above the cost of capital and "
        "the revenue history looks mature.",
        "fcff", 5, 0, "perpetuity", {},
        "Growth stays at the high rate for five years and then drops to the "
        "stable rate at once. The end value is a perpetuity that earns a "
        "little more than the cost of capital on new money."),
    _mt("three_stage", "Three stages",
        "Growth is far above the stable rate, above 25% a year, or the edge "
        "is wide enough to last about ten years.",
        "fcff", 5, 5, "perpetuity", {},
        "Growth holds at the high rate for five years, then steps down in "
        "equal amounts over five more years to the stable rate. Reinvestment "
        "and risk move toward stable levels during those fade years."),
    _mt("long_growth", "Long growth period",
        "The return on capital has stayed at least 8 points above the cost of "
        "capital, and the company is still small next to its market or still "
        "in its growth years.",
        "fcff", 10, 10, "perpetuity", {},
        "Growth holds at the high rate for ten years and then fades over ten "
        "more. Use it only when you can name the edge that keeps rivals out "
        "for that long, because most fast growth fades within a few years."),
    _mt("linear_fade", "Steady slowdown",
        "Growth is high today but has already started to slow.",
        "fcff", 0, 10, "perpetuity", {},
        "Growth falls in equal steps from the first year until it reaches the "
        "stable rate in year ten. No year holds the high rate."),
    _mt("cyclical", "Cyclical",
        "Revenue fell in two or more of the last ten years and the margin "
        "moved over a range wider than half its median.",
        "fcff", 5, 0, "perpetuity",
        {"marginSource": "cycleMedian", "marginYears": 2},
        "Today's margin is replaced by the median margin over a full cycle, "
        "reached within two years. The end value rests on mid-cycle profit, "
        "so a peak year or a trough year is not carried forward forever."),
    _mt("declining", "Declining",
        "Organic revenue is falling and the return on capital is at or below "
        "the cost of capital.",
        "fcff", 5, 0, "perpetuity", {"stableGrowthFloor": -0.10},
        "Revenue keeps shrinking for five years and then settles at a stable "
        "rate that can be below zero, down to −10% a year. Reinvestment "
        "turns negative as the company sells or runs down assets, so cash "
        "flow can be larger than profit."),
    _mt("liquidation", "Finite life",
        "The business has a named end, such as the last year of its reserves, "
        "a patent, a contract or a lease.",
        "fcff", 10, 0, "liquidation", {"endValue": "liquidation"},
        "Cash flows run to the end date and then the remaining assets are "
        "sold. The end value is what those assets would fetch, less the cost "
        "of closing, and no perpetuity follows."),
    _mt("young", "Young or loss-making",
        "The operating margin is negative, or the return on capital has no "
        "meaning yet.",
        "fcffSalesToCapital", 5, 5, "perpetuity",
        {"reinvestment": "salesToCapital", "failureProbability": "fromRating"},
        "The value is built from revenue growth, a target margin taken from "
        "established companies in the industry, and sales to capital for "
        "reinvestment. The result is then weighted by the chance the company "
        "survives, taken from the default rate for its credit rating."),
    _mt("distressed", "Distressed",
        "The company makes a loss or no measurable return, and its rating is "
        "CCC or below or its operating profit does not cover its interest.",
        "fcffSalesToCapital", 5, 5, "perpetuity",
        {"reinvestment": "salesToCapital", "failureProbability": "fromRating"},
        "The path is built like a young company's, from revenue, a target "
        "margin and sales to capital. The going-concern value is weighted "
        "against what owners would get in a failure, using a failure chance "
        "from the credit rating instead of a higher discount rate."),
)
MODEL_TYPE_IDS: tuple[str, ...] = tuple(m.id for m in MODEL_TYPES)
_BY_ID = {m.id: m for m in MODEL_TYPES}


def model_type(type_id: str) -> ModelType:
    """The catalogue entry for an id (KeyError when unknown)."""
    return _BY_ID[type_id]


# What each type needs, said to a reader when the type is not offered.
_NEEDS = {
    "stable": "This type needs growth at or below the risk-free rate and a "
              "return close to the cost of capital.",
    "two_stage": "This type needs a profitable company with a modest edge "
                 "that lasts about five years.",
    "three_stage": "This type needs a profitable company whose growth is far "
                   "above the stable rate or whose edge lasts about ten years.",
    "long_growth": "This type needs a return at least 8 points above the cost "
                   "of capital, ten years from the rules, and a company that "
                   "is small or still in its growth years.",
    "linear_fade": "This type needs high growth that is already slowing.",
    "cyclical": "This type needs revenue that fell in two or more of the last "
                "ten years and a margin that swings widely.",
    "declining": "This type needs falling organic revenue and a return at or "
                 "below the cost of capital.",
    "liquidation": "This type needs a named end date, such as the last year "
                   "of reserves, a patent or a contract, and the history "
                   "gives none.",
    "young": "This type needs a negative operating margin or a return on "
             "capital that cannot be measured.",
    "distressed": "This type needs a loss or an unmeasurable return together "
                  "with a rating of CCC or below or interest coverage under 1.",
}
_DISTRESS_CLASSES = {"CCC/C", "CCC", "CC", "C", "D"}


def _pct(x: float) -> str:
    """A percent with the true minus sign (U+2212) for negatives."""
    return f"{x:.1%}".replace("-", "−")


def _pts(x: float) -> str:
    return f"{x * 100:.1f}".replace("-", "−") + " percentage points"


def _num(x: float) -> str:
    return f"{x:.2f}".replace("-", "−")


def _observed(*, margin_current, roic, excess_return, g_fund, revenue_trend,
              interest_coverage) -> str:
    """One sentence with the figures this company's history shows."""
    parts = []
    if margin_current is not None:
        parts.append(f"an operating margin of {_pct(margin_current)}")
    if roic is not None:
        parts.append(f"a return on capital of {_pct(roic)}")
    if excess_return is not None:
        parts.append(f"a return minus cost of capital of {_pts(excess_return)}")
    if g_fund is not None:
        parts.append(f"fundamental growth of {_pct(g_fund)}")
    if revenue_trend is not None:
        parts.append(f"an organic revenue trend of {_pct(revenue_trend)} a year")
    if interest_coverage is not None:
        parts.append(f"interest coverage of {_num(interest_coverage)}")
    if not parts:
        return "The history on file gives none of the figures this type reads."
    body = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]
    return f"This company's history shows {body}."


def recommend_model_type(*,
                         stage: Optional[str],
                         excess_return: Optional[float],
                         size_usd: Optional[float],
                         g_fund: Optional[float],
                         rf: float,
                         roic: Optional[float],
                         margin_current: Optional[float],
                         margin_cyclical: Optional[bool],
                         revenue_trend: Optional[float],
                         interest_coverage: Optional[float],
                         rating_class: Optional[str],
                         is_financial: bool,
                         growth_persistent: Optional[bool] = None) -> dict:
    """Suggest one model type from the company's history, with reasons.

    Rules, first match wins (owner's DCF notes ch. 7 table):
      1. financial company -> None (equity models apply, not this catalogue);
      2. negative margin or a return on capital with no meaning (None or <= 0,
         the same test select_model uses) -> young, or distressed when the
         rating class is CCC/C or interest coverage is below 1;
      3. negative organic revenue trend with excess return <= 0 -> declining
         (liquidation only ever an alternative: it needs a named end date);
      4. cyclical margin flag -> cyclical;
      5. high_growth_period years: 0 stable, 5 two_stage, 10 three_stage, or
         long_growth when excess >= _EXCESS_LARGE, the rules give 10, and the
         company is small (< _SMALL_CAP) or in the emerging / growth stage.
    ``growth_persistent`` False means recent growth is below the longer
    trend (already slowing); it adds linear_fade as an alternative when
    growth is above the risk-free rate. Every id not recommended or offered
    as an alternative is listed in ``notOffered`` with its reason.
    """
    observed = _observed(margin_current=margin_current, roic=roic,
                         excess_return=excess_return, g_fund=g_fund,
                         revenue_trend=revenue_trend,
                         interest_coverage=interest_coverage)

    def result(recommended, reasons, alternatives):
        shown = {recommended, *(a["id"] for a in alternatives)}
        not_offered = [{"id": m.id, "reason": f"{_NEEDS[m.id]} {observed}"}
                       for m in MODEL_TYPES if m.id not in shown]
        return {"recommended": recommended, "reasons": reasons,
                "alternatives": alternatives, "notOffered": not_offered}

    # 1. Banks and insurers.
    if is_financial:
        return {
            "recommended": None,
            "reasons": ["This is a bank or an insurer, so it is valued with "
                        "equity models: dividends, the cash left for owners "
                        "after regulatory capital, or the return on equity "
                        "above its cost. Its reinvestment cannot be seen in "
                        "the statements, so a whole-firm cash flow model does "
                        "not apply."],
            "alternatives": [],
            "notOffered": [{"id": m.id,
                            "reason": "These types value the whole firm from "
                                      "its operating cash flow, which does not "
                                      "fit a bank or an insurer."}
                           for m in MODEL_TYPES],
        }

    # 2. Losses or a return on capital with no meaning.
    loss = margin_current is not None and margin_current < 0
    no_return = roic is None or roic <= 0
    if loss or no_return:
        why = []
        if loss:
            why.append(f"The operating margin is {_pct(margin_current)}, so "
                       "nothing can be read from today's earnings.")
        if roic is None:
            why.append("The return on capital cannot be measured from the "
                       "history on file.")
        elif roic <= 0:
            why.append(f"The return on capital is {_pct(roic)}, which has no "
                       "meaning as a guide to future growth.")
        low_rating = rating_class in _DISTRESS_CLASSES
        low_cover = interest_coverage is not None and interest_coverage < 1
        if low_rating or low_cover:
            if low_rating:
                why.append(f"The credit rating class is {rating_class}, where "
                           "about half of companies default within ten years.")
            if low_cover:
                why.append("Operating profit covers interest only "
                           f"{_num(interest_coverage)} times, so the company "
                           "may not survive to the years the forecast relies "
                           "on.")
            why.append("The distressed type weighs the going-concern value "
                       "against what owners would get in a failure.")
            return result("distressed", why, [{
                "id": "young",
                "reason": "If you expect the company to raise the money it "
                          "needs, the young company path with a lower failure "
                          "chance is the alternative."}])
        rating_txt = (f"the rating class is {rating_class}" if rating_class
                      else "no rating class is on file")
        cover_txt = (f"interest coverage is {_num(interest_coverage)}"
                     if interest_coverage is not None
                     else "no interest coverage is on file")
        why.append(f"There is no sign of distress yet: {rating_txt} and "
                   f"{cover_txt}.")
        why.append("The young company path builds value from revenue, a "
                   "target margin and sales to capital, with a failure "
                   "chance from the rating.")
        return result("young", why, [{
            "id": "distressed",
            "reason": "If the company may run out of cash before it reaches "
                      "a profit, weight the value with a higher failure "
                      "chance using the distressed type."}])

    # 3. Shrinking with no excess return.
    if (revenue_trend is not None and revenue_trend < 0
            and excess_return is not None and excess_return <= 0):
        why = [f"Organic revenue is changing by {_pct(revenue_trend)} a year.",
               "The return on capital minus the cost of capital is "
               f"{_pts(excess_return)}, so growth would not add value.",
               "A shrinking business should not be forced back to positive "
               "growth, so the declining type lets stable growth go below "
               "zero."]
        return result("declining", why, [
            {"id": "liquidation",
             "reason": "If you can name the year the business ends, such as "
                       "the last year of its reserves, a patent or a "
                       "contract, value it to that year and add the sale "
                       "value of what is left."},
            {"id": "stable",
             "reason": "If you expect the decline to stop soon, a stable "
                       "perpetuity from today is the alternative."}])

    # Years from the existing rules (thresholds live in high_growth_period).
    n, _archetype, period_reasons = high_growth_period(
        stage, excess_return, size_usd, g_fund, rf)
    mapped = {0: "stable", 5: "two_stage", 10: "three_stage"}[n]

    # 4. Cyclical margin.
    if margin_cyclical:
        why = ["Revenue fell in two or more of the last ten years and the "
               "margin moved over a wide range, so today's margin may be a "
               "peak or a trough."]
        if margin_current is not None:
            why.append(f"Today's operating margin is {_pct(margin_current)}; "
                       "the cyclical type replaces it with the median over "
                       "a full cycle, reached within two years.")
        else:
            why.append("The cyclical type uses the median margin over a full "
                       "cycle, reached within two years.")
        return result("cyclical", why, [{
            "id": mapped,
            "reason": f"The growth rules alone give {n} years of above-stable "
                      f"growth, which is the {_BY_ID[mapped].name.lower()} "
                      "type, if you judge the margin is not at a peak or a "
                      "trough."}])

    # 5. Shape from the years of above-stable growth.
    why = list(period_reasons)
    alternatives: list[dict] = []
    small = size_usd is not None and size_usd < _SMALL_CAP
    growing = stage in ("emerging", "growth")
    recommended = mapped
    if (n == 10 and excess_return is not None
            and excess_return >= _EXCESS_LARGE and (small or growing)):
        recommended = "long_growth"
        who = (f"a market value of USD {size_usd / 1e9:.1f} billion"
               if small else "a history that still reads as a growth stage")
        why.append(f"The return runs {_pts(excess_return)} above the cost of "
                   f"capital and the company has {who}, so a longer window "
                   "of ten high-growth years and ten fade years is offered "
                   "first.")
        alternatives.append({
            "id": "three_stage",
            "reason": "If you cannot name the edge that keeps rivals out for "
                      "twenty years, five high-growth years and five fade "
                      "years is the shorter choice."})
    else:
        why.append(f"The rules give {n} years of above-stable growth, which "
                   f"is the {_BY_ID[mapped].name.lower()} type.")
        if mapped == "stable":
            alternatives.append({
                "id": "two_stage",
                "reason": "If you see an edge the history does not show yet, "
                          "five years of higher growth is the alternative."})
        elif mapped == "two_stage":
            alternatives.append({
                "id": "stable",
                "reason": "If you judge the edge is already gone, a stable "
                          "perpetuity from today is the alternative."})
            alternatives.append({
                "id": "three_stage",
                "reason": "If you can name an edge that lasts about ten "
                          "years, add five fade years after the high-growth "
                          "years."})
        else:
            alternatives.append({
                "id": "two_stage",
                "reason": "If you expect the edge to close within five years, "
                          "drop to stable growth after year five."})
    if (growth_persistent is False and n > 0 and g_fund is not None
            and g_fund > rf):
        alternatives.append({
            "id": "linear_fade",
            "reason": f"Growth of {_pct(g_fund)} is above the risk-free rate "
                      f"of {_pct(rf)} and is already slowing, so growth that "
                      "falls in equal steps from the first year is a fair "
                      "alternative."})
    return result(recommended, why, alternatives)
