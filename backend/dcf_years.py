"""Years of excess growth a target needs, on the company's own numbers.

Glue between the page's forecast (through the DCF lab) and the pure solver
reverse_breakeven.implied_growth_years. The drivers are the lab's resolved
inputs (an empty lab is the model's own numbers), the cost of capital is the
lab's (the site's compute_wacc until the reader replaces a part), and the
target is today's price, the model's value per share or the reader's number.

Never mutates the forecast it is given: the payload is cached and shared.
"""
from __future__ import annotations

from typing import Mapping, Optional

from dcf_lab import lab_model, lab_ready, wacc_factory_for
from reverse_breakeven import implied_growth_years
from story_dcf import _finite, _not_applicable
from valuation.engines import run_fcff_revenue
from valuation.lab import LabInputs, resolve_lab
from valuation.story import failure_adjusted

TARGET_KINDS = ("price", "modelValue", "custom")

_NO_PRICE = "No usable current price is on file, so there is no price to reach."
_NO_TARGET = "No positive number is given to reach."
_UNSOLVABLE = ("These numbers do not produce a solvable valuation: the operating profit is "
               "not positive, or the stable-phase cost of capital does not clear the stable "
               "growth rate.")


def _target(forecast: dict, target: Optional[float], kind: str) -> tuple[Optional[float], Optional[str]]:
    if kind == "price":
        if (forecast.get("priceComparison") or {}).get("applicable") is False:
            return None, forecast["priceComparison"].get("reason") or _NO_PRICE
        price = forecast.get("currentPrice")
        return (price, None) if _finite(price) and price > 0 else (None, _NO_PRICE)
    if kind == "modelValue":
        value = forecast.get("intrinsicPerShare")
        return (value, None) if _finite(value) and value > 0 else (
            None, "The model's value per share is not positive, so there is nothing to reach.")
    return (target, None) if _finite(target) and target > 0 else (None, _NO_TARGET)


def growth_years(forecast: Optional[dict], latest: Mapping, *, lab: Optional[LabInputs],
                 target: Optional[float], target_kind: str) -> dict:
    """How many years of growth with excess returns the target needs, every
    other driver held at the lab's numbers (the model's when lab is None).

    target_kind: "price" (today's price; target ignored), "modelValue" (the
    page's model value per share; target ignored) or "custom" (target).
    The runner is the production engine with the lab's resolved kwargs and
    cost of capital; a failure probability in the lab is applied to each
    value, as the lab does. wacc_stable is the lab's cost of capital at beta
    1.0, the stable beta of every run with forecast years.

    Returns {"applicable": True, "targetKind", "heldDrivers", **the solver's
    result} or {"applicable": False, "reason"}."""
    if target_kind not in TARGET_KINDS:
        return {"applicable": False, "reason": "The target must be the price, the model's value "
                                               "or your own number."}
    if not lab_ready(forecast):
        return _not_applicable(forecast)
    goal, reason = _target(forecast, target, target_kind)
    if goal is None:
        return {"applicable": False, "reason": reason}

    resolved = resolve_lab(lab_model(forecast), lab or LabInputs())
    kw = resolved["kwargs"]
    wacc_of_beta = wacc_factory_for(forecast, latest)(resolved["waccParts"])
    p = resolved["failureProbability"]
    distress = resolved["distressProceeds"] / kw["shares"]

    def run(k: dict) -> Optional[dict]:
        out = run_fcff_revenue(wacc_of_beta=wacc_of_beta, **k)
        if out is None or p == 0:
            return out
        return {**out, "intrinsicPerShare": round(
            failure_adjusted(out["intrinsicPerShare"], p, distress), 2)}

    if run(kw) is None:
        return {"applicable": False, "reason": _UNSOLVABLE}
    wacc_stable = wacc_of_beta(1.0)
    result = implied_growth_years(kw, run, goal, wacc_stable=wacc_stable)
    s2c = kw["reinvest_method"] == "salesToCapital"
    return {
        "applicable": True,
        "targetKind": target_kind,
        **result,
        "heldDrivers": {
            "revenueGrowth": kw["g_high"],
            "stableGrowth": kw["g_stable"],
            "marginToday": kw["margin_cur"],
            "targetMargin": kw["margin_tgt"],
            "reinvestment": kw["reinvest_method"],
            "returnOnCapital": None if s2c else kw["roic_high"],
            "salesToCapital": kw["sales_to_capital"] if s2c else None,
            "taxRate": kw["tax"],
            "costOfCapitalGrowthYears": round(wacc_of_beta(kw["beta_high"]), 4),
            "fadeYears": result["nTransition"],
            "failureProbability": p,
        },
    }
