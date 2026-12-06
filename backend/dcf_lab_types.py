"""DCF lab: the model-type catalogue on this company, plus the lab's
advantage table, management table and value of control.

Glue on top of dcf_lab.py and valuation/selector.py. Every value here is one
dcf_lab.build_lab_forecast run on a partial lab body, so a figure in a table
is the figure the reader gets when they type the same numbers into the lab.
Nothing is saved and the cached forecast is never changed.

What each function returns is a set of figures and the inputs behind them. No
score, grade, class or label for the company is produced: a recommendation is
a suggested MODEL with its reasons (valuation/selector.recommend_model_type).

Sources (code comments only; reader-facing text names no author or book):
  * Advantage table: the owner's DCF notes ch. 19 to 21 (value with no excess
    return on new investment, with the advantage ending after the forecast,
    and with a longer growth period; the Procter & Gamble worked example is
    reproduced in test_dcf_lab_types.py to the cent).
  * Management table and value of control: the owner's DCF notes ch. 22 and
    23 (return on new investment at the same growth; expected value of
    control = (improved value - status quo value) x probability of change).
  * Presets: Investment Valuation ch. 12, 22, 23 (see valuation/selector.py).
"""
from __future__ import annotations

import logging
import math
from typing import Any, Mapping, Optional

import dcf_lab as dl
import individualanalysis as ia
from valuation import lab as L
from valuation import policy as vpolicy
from valuation.lab import LabInputs
from valuation.selector import MODEL_TYPES, recommend_model_type
from valuation.stages import stable_beta
from valuation.story import TEN_YEAR_DEFAULT_RATE, rating_class

log = logging.getLogger("dcf_lab_types")

__all__ = ["signals", "presets", "recommendation", "advantage_table",
           "management_table", "value_of_control",
           "CLASS_ORDER", "DECLINE_STABLE_FLOOR", "CYCLE_MARGIN_YEARS"]

# The default table's classes, best to worst (valuation/story.py).
CLASS_ORDER = ("AAA", "AA", "A", "BBB", "BB", "B", "CCC/C")
assert set(CLASS_ORDER) == set(TEN_YEAR_DEFAULT_RATE)
# The declining type's floor on stable growth (selector presetHints).
DECLINE_STABLE_FLOOR = -0.10
# The cyclical type reaches the cycle median margin in this many years.
CYCLE_MARGIN_YEARS = 2
_MAX_HIGH_YEARS = int(dl.BOUNDS["highGrowthYears"][1])

_NO_LAB = "No valuation is available for this company, so there are no numbers to change."

# Plain words for the inputs a preset or a table row sets.
_LABEL = {
    "highGrowthYears": "the high-growth years", "fadeYears": "the fade years",
    "marginToday": "today's margin", "targetMargin": "the target margin",
    "marginYears": "the years to reach the target margin",
    "revenueGrowth": "revenue growth", "stableGrowth": "stable growth",
    "reinvestment": "the reinvestment method", "salesToCapital": "sales to capital",
    "returnOnCapital": "the return on capital", "stableReturn": "the stable return",
    "endValue": "the end value", "liquidationProceeds": "the sale value of the assets",
    "failureProbability": "the failure chance",
    "distressProceeds": "what owners get in a failure",
}
# Plain words for each rule of the lab resolver (valuation/lab.py).
_RULE_TEXT = {
    L.RULE_STABLE_GROWTH_ABOVE_RF: "stable growth cannot be above the risk-free rate",
    L.RULE_RETURN_TOO_LOW: ("the stable return must fund stable growth with less than "
                            "90% of profit"),
    L.RULE_MARGIN_AT_100: "a margin must be below 100%",
    L.RULE_ONE_STAGE: "a stable perpetuity has no forecast years to use it",
    L.RULE_NEEDS_SALES_TO_CAPITAL: "the sales to capital method needs a ratio above zero",
    L.RULE_NEEDS_RETURN: "the earnings method needs a return on capital above zero",
    L.RULE_NOT_USED_ON_SALES_TO_CAPITAL: ("the sales to capital method does not read the "
                                          "return on capital"),
    L.RULE_NOT_USED_ON_EARNINGS: "the earnings method does not read sales to capital",
    L.RULE_FLAT_WACC: "one flat cost of capital replaces its parts",
    L.RULE_MARGIN_YEARS: "the years to reach the target margin must fall inside the forecast",
    L.RULE_LIQUIDATION_NEEDS_YEARS: "a sale of the assets needs at least one forecast year",
    L.RULE_NOT_LIQUIDATION: ("a sale value is read only when the end value is a sale of "
                             "the assets"),
}


# ── small helpers ────────────────────────────────────────────────────────────

def _finite(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _pct(x: float) -> str:
    """A percent with the true minus sign (U+2212) for negatives."""
    return f"{x:.1%}".replace("-", "−")


def _money(x: float) -> str:
    return f"{x:,.0f}".replace("-", "−")


def _by_year(rows) -> list:
    return sorted(rows or [], key=lambda r: int(r["Calendar Year"]))


def _na(reason: str) -> dict:
    return {"applicable": False, "reason": reason}


def _not_ready(forecast: Optional[dict]) -> dict:
    """The same refusal build_lab_forecast gives."""
    return dl.build_lab_forecast(forecast, {}, LabInputs()) if forecast else _na(_NO_LAB)


def _lab_inputs(body: Mapping[str, Any]) -> LabInputs:
    return LabInputs(**{L._NAMES[k]: v for k, v in body.items()})


def _out_of_bounds(body: Mapping[str, Any]) -> list[str]:
    bad = []
    for name, value in body.items():
        if name in dl.BOUNDS and value is not None:
            lo, hi = dl.BOUNDS[name]
            if not lo <= value <= hi:
                bad.append(name)
    return bad


def _bounds_reason(body: Mapping[str, Any], bad: list[str]) -> str:
    parts = []
    for name in bad:
        lo, hi = dl.BOUNDS[name]
        parts.append(f"{_LABEL.get(name, name)} would be {body[name]:.4g}, outside the "
                     f"range the lab accepts ({lo:g} to {hi:g})")
    return "On this company " + "; ".join(parts) + "."


def _kept_reason(kept: Mapping[str, str]) -> str:
    parts = [f"{_LABEL.get(name, name)}, because {_RULE_TEXT.get(rule, rule)}"
             for name, rule in kept.items()]
    return "The lab kept the model's number for " + "; and for ".join(parts) + "."


def _run(forecast: dict, latest: Mapping, body: Mapping[str, Any]) -> dict:
    """One build_lab_forecast run on a partial body. ``kept`` names each input
    of the body the lab refused, with its rule."""
    lf = dl.build_lab_forecast(forecast, latest, _lab_inputs(body))
    if lf.get("applicable") is False:
        return {"applicable": False, "reason": lf["reason"], "valuePerShare": None,
                "kept": {}, "lab": None}
    checks = lf["labChecks"]["inputs"]
    kept = {k: checks[k]["rule"] for k in body if checks[k]["status"] == "kept"}
    return {"applicable": True, "reason": None, "valuePerShare": lf["intrinsicPerShare"],
            "kept": kept, "lab": lf}


def _costs_of_capital(forecast: dict, latest: Mapping, m: L.LabModel) -> tuple[float, float]:
    """The cost of capital in use: the high-years rate (today's beta) and the
    stable rate (the stable beta the engine picks for this shape)."""
    wacc_of_beta = dl.wacc_factory_for(forecast, latest)({})
    total = m.n_high + m.n_transition
    return (wacc_of_beta(m.beta),
            wacc_of_beta(stable_beta(m.beta, from_high_growth=total > 0)))


def _margins(rows: list) -> tuple[list, list]:
    """Revenue and operating margin by year, as compute_forecast builds them."""
    revs = [ia._row_val(r, "Revenue") for r in rows]
    margins = [ia._safe_div(ia._row_val(r, "Operating Income"), ia._row_val(r, "Revenue"))
               for r in rows]
    return revs, margins


# ── 1. signals ───────────────────────────────────────────────────────────────

def signals(forecast: dict, analysis: Optional[Mapping], latest: Mapping,
            rows: Optional[list] = None) -> dict:
    """The keyword arguments of recommend_model_type, read from what the
    payload already carries. Missing data gives None, never a guess.

      stage             forecast["lifecycle"]["stage"] (None when not applicable)
      excess_return     assumptions roic - assumptions wacc (the model's own)
      size_usd          the latest row's market cap in USD (_market_cap_usd)
      g_fund            the growth the model ran (engineInputs gHigh), which is
                        what compute_forecast hands select_model as g_fund
      rf                waccBuild riskFreeRate (the model's fallback when absent)
      roic              assumptions roic
      margin_current    assumptions operatingMarginCurrent
      margin_cyclical   the model's own test: the life-cycle growth-swing flag
                        AND policy.margin_is_cyclical on the rows (None, no rows)
      revenue_trend     growthReconciliation organicTrend
      interest_coverage waccBuild interestCoverage
      rating_class      the analysis credit block's synthetic rating, as story_dcf reads it
      is_financial      not fcff_applicable(latest): a company valued on equity models
      growth_persistent None: the payload carries no measured slowdown signal
    """
    a = forecast.get("assumptions") or {}
    life = forecast.get("lifecycle") or {}
    gr = forecast.get("growthReconciliation") or {}
    wb = forecast.get("waccBuild") or {}
    e = forecast.get("engineInputs") or {}
    roic, wacc = a.get("roic"), a.get("wacc")
    cyclical: Optional[bool] = None
    if rows:
        revs, margins = _margins(_by_year(rows))
        cyclical = bool(life.get("cyclicalSwings")) and vpolicy.margin_is_cyclical(revs, margins)
    letter = (((analysis or {}).get("creditAnalysis") or {}).get("rating") or {}).get("letter")
    fcff_ok, _ = ia.fcff_applicable(latest)
    g = e.get("gHigh") if _finite(e.get("gHigh")) else gr.get("growthUsed")
    return {
        "stage": life.get("stage") if life.get("applicable") else None,
        "excess_return": (roic - wacc) if (_finite(roic) and _finite(wacc)) else None,
        "size_usd": ia._market_cap_usd(latest),
        "g_fund": g if _finite(g) else None,
        "rf": wb["riskFreeRate"] if _finite(wb.get("riskFreeRate")) else ia.RISK_FREE_RATE,
        "roic": roic if _finite(roic) else None,
        "margin_current": (a["operatingMarginCurrent"]
                           if _finite(a.get("operatingMarginCurrent")) else None),
        "margin_cyclical": cyclical,
        "revenue_trend": gr["organicTrend"] if _finite(gr.get("organicTrend")) else None,
        "interest_coverage": (wb["interestCoverage"]
                              if _finite(wb.get("interestCoverage")) else None),
        "rating_class": rating_class(letter),
        "is_financial": not fcff_ok,
        "growth_persistent": None,
    }


# ── 2. presets ───────────────────────────────────────────────────────────────

def _margin_years(m: L.LabModel, total_new: int) -> Optional[int]:
    """The margin reaches its target in the year the model's own path does, so
    a new shape changes the growth years and not the margin path. A stable
    perpetuity reads no margin path."""
    if total_new <= 0:
        return None
    model_total = m.n_high + m.n_transition
    return model_total if 1 <= model_total <= total_new else total_new


def _cycle_margin(forecast: dict, m: L.LabModel, rows: list) -> tuple[Optional[float], str]:
    """The cycle median margin on the model's margin basis (research treated as
    an investment when the model does), and a sentence on how it was found."""
    _, margins = _margins(rows)
    target = vpolicy.margin_target(margins, cyclical=True)
    if target is None:
        return None, "No operating margin is on file to take a cycle median from."
    raw_today = margins[-1] if margins else None
    shift = (m.margin_cur - raw_today) if raw_today is not None else 0.0
    value = target["value"] + shift
    n = len([x for x in margins if x is not None][-10:])
    note = (f"The target margin is the median operating margin of the last {n} years, "
            f"{_pct(value)}, reached in year {CYCLE_MARGIN_YEARS}; today's margin is "
            f"{_pct(m.margin_cur)}.")
    if abs(shift) > 1e-12:
        note += " Research spending is treated as an investment, as the model does."
    return value, note


def _rating_rate(analysis: Optional[Mapping], *, worse: bool) -> tuple[Optional[float], str]:
    letter = (((analysis or {}).get("creditAnalysis") or {}).get("rating") or {}).get("letter")
    cls = rating_class(letter)
    if cls is None:
        return None, ("No credit rating is on file, so the failure chance starts at zero; "
                      "type your own.")
    if not worse:
        p = TEN_YEAR_DEFAULT_RATE[cls]
        return p, (f"The failure chance starts at {_pct(p)}, the ten-year default rate for "
                   f"the {cls} rating class.")
    i = CLASS_ORDER.index(cls)
    used = CLASS_ORDER[min(i + 1, len(CLASS_ORDER) - 1)]
    p = TEN_YEAR_DEFAULT_RATE[used]
    if used == cls:
        return p, (f"The failure chance starts at {_pct(p)}, the ten-year default rate for "
                   f"the {cls} rating class, which is already the lowest class.")
    return p, (f"The failure chance starts at {_pct(p)}, the ten-year default rate one "
               f"rating class below the company's {cls}, at {used}.")


def _preset_body(t, forecast: dict, analysis: Optional[Mapping], m: L.LabModel,
                 rows: list, latest: Mapping) -> tuple[dict, Optional[str], Optional[str]]:
    """(partial lab body, preset note, refusal reason) for one model type.

    Every body also resets the inputs another type sets (end value, failure
    chance, reinvestment method), so it can be laid over the model's defaults
    or over another type and still select this type."""
    gr = forecast.get("growthReconciliation") or {}
    hy, fy = t.high_years, t.fade_years
    body: dict[str, Any] = {"highGrowthYears": hy, "fadeYears": fy,
                            "endValue": t.end_value,
                            "failureProbability": 0.0, "distressProceeds": 0.0,
                            "reinvestment": m.reinvest_method}
    my = _margin_years(m, hy + fy)
    if my is not None:
        body["marginYears"] = my
    note: Optional[str] = None

    if t.id == "stable":
        if m.margin_cur is None or m.margin_cur <= 0:
            return body, None, (f"Today's operating margin is {_pct(m.margin_cur or 0.0)}, and a "
                                "stable perpetuity grows today's profit forever, so a loss "
                                "today has no value on this type.")
        note = "Growth is the stable rate from next year, on today's margin."

    elif t.id == "cyclical":
        value, note = _cycle_margin(forecast, m, rows)
        if value is None:
            return body, None, note
        if value <= 0:
            return body, None, (f"The median operating margin over the cycle is {_pct(value)}, "
                                "a loss, so the cycle gives no mid-cycle profit to value. The "
                                "young or loss-making type is built for a company with losses.")
        body.update(marginToday=m.margin_cur, targetMargin=value,
                    marginYears=CYCLE_MARGIN_YEARS)

    elif t.id == "declining":
        trend = gr.get("organicTrend")
        if _finite(trend) and trend < 0:
            stable = max(trend, DECLINE_STABLE_FLOOR)
            body.update(revenueGrowth=trend, stableGrowth=stable)
            note = (f"Revenue changes by {_pct(trend)} a year for {hy} years, the company's "
                    f"own organic trend, and then by {_pct(stable)} a year forever"
                    + (", the lowest stable rate the type allows." if stable != trend else "."))
        else:
            shown = _pct(trend) if _finite(trend) else "not on file"
            note = (f"The organic revenue trend is {shown}, not a decline, so the model's own "
                    "growth and stable growth are kept.")

    elif t.id == "liquidation":
        pre = {k: v for k, v in body.items() if k != "endValue"}
        run = _run(forecast, latest, pre)
        if not run["applicable"]:
            return body, None, run["reason"]
        capital = ia._valuation_capital(latest)
        if capital is None:
            return body, None, ("No positive invested capital is on file, so there is no "
                                "starting figure for the sale value.")
        added = sum(r["reinvestment"] for r in run["lab"]["rows"])
        proceeds = capital + added
        if proceeds < 0:
            return body, None, (f"The book value of invested capital at the end of year "
                                f"{hy + fy} would be {_money(proceeds)}, below zero, so there "
                                "is no starting figure for the sale value. Type your own.")
        body["liquidationProceeds"] = proceeds
        note = (f"The sale value starts at the book value of invested capital at the end of "
                f"year {hy + fy}: today's equity plus debt minus cash and short-term "
                f"investments ({_money(capital)}), plus the reinvestment in each forecast "
                f"year ({_money(added)}), which gives {_money(proceeds)}. Change it to what "
                "the assets would fetch, less the cost of closing.")

    elif t.id in ("young", "distressed"):
        s2c, source = m.sales_to_capital, "the model's own"
        if not (_finite(s2c) and s2c > 0):
            s2c, source = gr.get("industrySalesToCapital"), "the industry's, as the model has none"
        if not (_finite(s2c) and s2c > 0):
            return body, None, ("No sales to capital ratio is on file for the company or its "
                                "industry, so reinvestment cannot be tied to revenue.")
        p, p_note = _rating_rate(analysis, worse=(t.id == "distressed"))
        body.update(reinvestment="salesToCapital", salesToCapital=s2c,
                    failureProbability=p if p is not None else 0.0, distressProceeds=0.0)
        note = (f"Reinvestment uses sales to capital of {s2c:.2f}, {source}. {p_note} What "
                "owners get in a failure starts at zero.")

    return body, note, None


def _finish_preset(t, forecast: dict, latest: Mapping, body: dict,
                   note: Optional[str], refusal: Optional[str]) -> dict:
    bad = _out_of_bounds(body)
    inputs = {k: v for k, v in body.items() if k not in bad}
    out = {**t.to_dict(), "applicable": False, "reason": None, "inputs": inputs,
           "presetNote": note, "valuePerShare": None}
    if bad:
        return {**out, "reason": _bounds_reason(body, bad)}
    if refusal:
        return {**out, "reason": refusal}
    run = _run(forecast, latest, inputs)
    if not run["applicable"]:
        return {**out, "reason": run["reason"]}
    if run["kept"]:
        return {**out, "reason": _kept_reason(run["kept"])}
    return {**out, "applicable": True, "valuePerShare": run["valuePerShare"]}


def presets(forecast: Optional[dict], analysis: Optional[Mapping], rows) -> Any:
    """For each of the 10 model types: the catalogue entry plus
    {"applicable", "reason", "inputs", "presetNote", "valuePerShare"}, where
    inputs is the partial lab body that selects the type on this company and
    valuePerShare is that body's build_lab_forecast value. A list in catalogue
    order, or {"applicable": False, "reason"} when there is no lab."""
    if not dl.lab_ready(forecast):
        return _not_ready(forecast)
    rows = _by_year(rows)
    if not rows:
        return _na(_NO_LAB)
    latest = rows[-1]
    m = dl.lab_model(forecast)
    out = []
    for t in MODEL_TYPES:
        body, note, refusal = _preset_body(t, forecast, analysis, m, rows, latest)
        out.append(_finish_preset(t, forecast, latest, body, note, refusal))
    return out


# ── 3. recommendation ────────────────────────────────────────────────────────

def recommendation(forecast: Optional[dict], analysis: Optional[Mapping], rows, *,
                   model_types: Optional[list] = None) -> dict:
    """recommend_model_type on this company's signals, with the value per
    share of the recommended type and of each alternative (each from its
    preset). ``model_types`` reuses a presets() result already computed."""
    if not dl.lab_ready(forecast):
        return _not_ready(forecast)
    rows = _by_year(rows)
    if not rows:
        return _na(_NO_LAB)
    rec = recommend_model_type(**signals(forecast, analysis, rows[-1], rows))
    types = model_types if isinstance(model_types, list) else presets(forecast, analysis, rows)
    by_id = {p["id"]: p for p in types} if isinstance(types, list) else {}

    def priced(type_id: Optional[str]) -> dict:
        p = by_id.get(type_id)
        if type_id is None or p is None:
            return {"valuePerShare": None, "valueReason": None}
        return {"valuePerShare": p["valuePerShare"] if p["applicable"] else None,
                "valueReason": None if p["applicable"] else p["reason"]}

    return {
        "applicable": True,
        **rec,
        **priced(rec["recommended"]),
        "alternatives": [{**alt, **priced(alt["id"])} for alt in rec["alternatives"]],
    }


# ── 4. tables ────────────────────────────────────────────────────────────────

def _row(id_: str, name: str, run: dict, base_value: Optional[float], inputs: dict,
         note: Optional[str], refusal: Optional[str] = None) -> dict:
    out = {"id": id_, "name": name, "valuePerShare": None, "changeFromBase": None,
           "changeFromBasePct": None, "applicable": False, "reason": refusal,
           "note": note, "inputs": inputs}
    if refusal:
        return out
    if not run["applicable"]:
        return {**out, "reason": run["reason"]}
    if run["kept"]:
        return {**out, "reason": _kept_reason(run["kept"])}
    v = run["valuePerShare"]
    return {**out, "applicable": True, "valuePerShare": v,
            "changeFromBase": round(v - base_value, 2) if base_value is not None else None,
            "changeFromBasePct": (round(v / base_value - 1.0, 4)
                                  if base_value is not None and base_value > 0 else None)}


def _priced_row(forecast, latest, base_value, id_, name, inputs, note, refusal=None) -> dict:
    if refusal:
        return _row(id_, name, {}, base_value, inputs, note, refusal)
    bad = _out_of_bounds(inputs)
    if bad:
        return _row(id_, name, {}, base_value, inputs, note, _bounds_reason(inputs, bad))
    return _row(id_, name, _run(forecast, latest, inputs), base_value, inputs, note)


def advantage_table(forecast: Optional[dict], latest: Mapping) -> dict:
    """Value per share as the competitive advantage is shortened or kept:
    no excess return on new investment, the advantage ending after the
    forecast years, the base case, a growth period 5 and 10 years longer, and
    today's return kept forever. Each row is one build_lab_forecast run."""
    if not dl.lab_ready(forecast):
        return _not_ready(forecast)
    m = dl.lab_model(forecast)
    base = _run(forecast, latest, {})
    if not base["applicable"]:
        return _na(base["reason"])
    base_value = base["valuePerShare"]
    high, stable = _costs_of_capital(forecast, latest, m)
    total = m.n_high + m.n_transition
    earnings = m.reinvest_method == "earnings"
    rows = []

    # 1. No excess return on new investment.
    if not earnings:
        inputs = {"stableReturn": stable}
        note = (f"New money earns the cost of capital of {_pct(stable)} after the forecast "
                "years. On the sales to capital method the growth years have no return on "
                "capital to set, so only the stable return is set.")
    elif total == 0:
        inputs = {"stableReturn": stable}
        note = (f"New money earns the cost of capital of {_pct(stable)}. A stable perpetuity "
                "has no growth years, so only the stable return is set.")
    else:
        inputs = {"returnOnCapital": high, "stableReturn": stable}
        note = (f"New money earns the cost of capital: {_pct(high)} in the growth years and "
                f"{_pct(stable)} after them, so growth adds no value.")
    rows.append(_priced_row(forecast, latest, base_value, "noExcessReturn",
                            "No excess return on new investment", inputs, note))

    # 2. The advantage ends after the forecast years.
    note = (f"New money earns the cost of capital of {_pct(stable)} once the {total} forecast "
            "years end." if total else
            "This model has no forecast years, so the advantage ends today and this row is "
            "the one above.")
    rows.append(_priced_row(forecast, latest, base_value, "advantageEndsAfterForecast",
                            "Advantage ends after the forecast years",
                            {"stableReturn": stable}, note))

    # 3. Base case.
    rows.append(_row("base", "Base case", base, base_value, {},
                     "The model's own numbers."))

    # 4 and 5. A longer growth period, the margin path unchanged.
    for extra in (5, 10):
        new_high = min(m.n_high + extra, _MAX_HIGH_YEARS)
        inputs = {"highGrowthYears": new_high}
        if total >= 1:
            inputs["marginYears"] = total
        refusal = None
        if new_high == m.n_high:
            refusal = (f"The model already has {m.n_high} high-growth years, the most the "
                       "lab accepts.")
        note = (f"{m.n_high} high-growth years become {new_high}"
                + (f", capped at {_MAX_HIGH_YEARS}, the most the lab accepts" if
                   new_high < m.n_high + extra else "")
                + (f"; the margin still reaches its target in year {total}." if total >= 1
                   else "; the margin moves to its target over those years."))
        rows.append(_priced_row(forecast, latest, base_value, f"growthLonger{extra}",
                                f"Growth period {extra} years longer", inputs, note, refusal))

    # 6. Today's return kept forever.
    if not (_finite(m.roic_high) and m.roic_high > 0):
        rows.append(_priced_row(forecast, latest, base_value, "returnKeptForever",
                                "Today's return kept forever", {}, None,
                                "This model has no return on capital to keep, because it "
                                "ties reinvestment to revenue through sales to capital."))
    else:
        rows.append(_priced_row(forecast, latest, base_value, "returnKeptForever",
                                "Today's return kept forever",
                                {"stableReturn": m.roic_high},
                                f"New money earns today's return of {_pct(m.roic_high)} "
                                "forever."))

    return {
        "applicable": True,
        "baseValuePerShare": base_value,
        "costOfCapital": {"growthYears": round(high, 4), "stable": round(stable, 4)},
        "returnOnCapital": m.roic_high,
        "stableReturn": m.roic_stable,
        "rows": rows,
    }


_INCREMENTAL_BASIS = ("The rise in operating profit after tax divided by the rise in "
                      "invested capital. Invested capital is equity plus debt minus cash "
                      "and short-term investments, as in the valuation's return on capital; "
                      "research spending is not treated as an investment here.")
_GOODWILL_BASIS = ("Operating profit after tax over book equity plus debt, cash not "
                   "subtracted, the same base as the capital base figures. Without goodwill "
                   "also takes out acquired intangibles.")


def _incremental_return(rows: list, years: int) -> dict:
    out = {"years": years, "fromYear": None, "toYear": None,
           "riseInOperatingProfitAfterTax": None, "riseInInvestedCapital": None,
           "value": None, "reason": None}
    if not rows:
        return {**out, "reason": "No years are on file."}
    end = rows[-1]
    end_year = int(end["Calendar Year"])
    start_year = end_year - years
    start = next((r for r in rows if int(r["Calendar Year"]) == start_year), None)
    out.update(fromYear=start_year, toYear=end_year)
    if start is None:
        return {**out, "reason": f"No figures for {start_year} are on file."}
    n0, n1 = ia._nopat_for_row(start), ia._nopat_for_row(end)
    c0, c1 = ia._valuation_capital(start), ia._valuation_capital(end)
    if None in (n0, n1, c0, c1):
        return {**out, "reason": (f"The operating income or a positive invested capital for "
                                  f"{start_year} or {end_year} is not on file.")}
    d_nopat, d_cap = n1 - n0, c1 - c0
    out.update(riseInOperatingProfitAfterTax=round(d_nopat, 2),
               riseInInvestedCapital=round(d_cap, 2))
    if d_cap <= 0:
        return {**out, "reason": (f"Invested capital did not rise from {start_year} to "
                                  f"{end_year} (change {_money(d_cap)}), so there is no new "
                                  "capital to measure a return on.")}
    return {**out, "value": round(d_nopat / d_cap, 4)}


def _goodwill_returns(latest: Mapping, wacc: Optional[float]) -> dict:
    cb = ia._capital_base(latest, wacc)
    out = {"year": int(latest["Calendar Year"]), "withGoodwill": None,
           "withoutGoodwill": None, "goodwill": None, "goodwillAndIntangibles": None,
           "basis": _GOODWILL_BASIS, "reason": None}
    if not cb.get("applicable"):
        return {**out, "reason": cb.get("reason")}
    out.update(withGoodwill=cb["roic"], withoutGoodwill=cb["roicTangible"],
               goodwill=cb["goodwill"], goodwillAndIntangibles=cb["goodwillAndIntangibles"])
    if cb["roic"] is None:
        out["reason"] = "No operating profit is on file for this year."
    elif cb["roicTangible"] is None:
        out["reason"] = ("Capital without goodwill and intangibles is not positive, so the "
                         "return without them cannot be measured.")
    return out


_LEVELS = (
    ("costOfCapital", "The cost of capital"),
    ("midpoint", "Halfway between the cost of capital and today's return"),
    ("today", "Today's return"),
    ("today125", "1.25 times today's return"),
    ("today150", "1.5 times today's return"),
)


def management_table(forecast: Optional[dict], latest: Mapping, rows) -> dict:
    """Value per share at five levels of return on new investment in the
    growth years, growth held, each with the reinvestment rate that growth
    needs (growth / return); plus the company's measured return on
    incremental invested capital (3 and 5 years) and its return on capital
    with and without goodwill."""
    if not dl.lab_ready(forecast):
        return _not_ready(forecast)
    rows = _by_year(rows)
    m = dl.lab_model(forecast)
    measured = {
        "incrementalReturn": [_incremental_return(rows, 3), _incremental_return(rows, 5)],
        "incrementalBasis": _INCREMENTAL_BASIS,
        "returnOnCapital": _goodwill_returns(latest, (forecast.get("assumptions") or {}).get("wacc")),
    }
    high, _ = _costs_of_capital(forecast, latest, m)
    total = m.n_high + m.n_transition
    out = {"applicable": True, "growth": m.g_high, "costOfCapital": round(high, 4),
           "returnOnCapital": m.roic_high, "levels": [], "levelsReason": None,
           "measured": measured}
    if m.reinvest_method != "earnings" or not (_finite(m.roic_high) and m.roic_high > 0):
        out["levelsReason"] = ("This model ties reinvestment to revenue through sales to "
                               "capital, so there is no return on new investment to change.")
        return out
    if total == 0:
        out["levelsReason"] = ("A stable perpetuity has no growth years, so the return on new "
                               "investment in the growth years does not apply.")
        return out
    base = _run(forecast, latest, {})
    base_value = base["valuePerShare"]
    roic = m.roic_high
    values = (high, (high + roic) / 2.0, roic, 1.25 * roic, 1.5 * roic)
    for (id_, name), level in zip(_LEVELS, values):
        row = _priced_row(forecast, latest, base_value, id_, name,
                          {"returnOnCapital": level}, None)
        row["returnOnNewInvestment"] = level
        row["reinvestmentRate"] = round(m.g_high / level, 4) if level > 0 else None
        out["levels"].append(row)
    return out


def value_of_control(forecast: Optional[dict], latest: Mapping, improved: LabInputs,
                     probability: float) -> dict:
    """Expected value of control: (value under the improved inputs - value
    today) x the probability that management changes."""
    if not (_finite(probability) and 0.0 <= probability <= 1.0):
        return _na("The chance of the change must be a number from 0 to 1.")
    if not dl.lab_ready(forecast):
        return _not_ready(forecast)
    status_quo = _run(forecast, latest, {})
    if not status_quo["applicable"]:
        return _na(status_quo["reason"])
    lf = dl.build_lab_forecast(forecast, latest, improved)
    if lf.get("applicable") is False:
        return _na(lf["reason"])
    sq, imp = status_quo["valuePerShare"], lf["intrinsicPerShare"]
    control = imp - sq
    expected = probability * control
    return {
        "applicable": True,
        "statusQuo": sq,
        "improved": imp,
        "valueOfControl": round(control, 2),
        "probability": probability,
        "expectedValueOfControl": round(expected, 2),
        "valueWithChance": round(sq + expected, 2),
        "improvedChecks": lf["labChecks"]["inputs"],
    }
