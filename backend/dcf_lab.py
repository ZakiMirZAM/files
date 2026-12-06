"""DCF lab: price a reader's own inputs on the page's own forecast.

Glue between the cached individual payload and the pure lab math in
valuation/lab.py, in the shape of story_dcf.py. The model's numbers are the
exact arguments its chosen run used (forecast["engineInputs"]), the cost of
capital is the site's own function (compute_wacc on the same latest row, rates
and lease debt) until the reader replaces a part of it, and the result has the
shape of the page's forecast so the same components render it.

An untouched lab is the model's own run: same arguments, same cost of capital
function, so the same value to the cent.

Never mutates the forecast it is given: the payload is cached and shared.
"""
from __future__ import annotations

import logging
from typing import Any, Callable, Mapping, Optional

import individualanalysis as ia
from individualanalysis import MARGINAL_TAX_RATE, compute_wacc
from story_dcf import _finite, _not_applicable
from valuation.lab import (INPUT_NAMES, LabInputs, LabModel, _NAMES, lab_sensitivity,
                           recombine_wacc, value_lab)

log = logging.getLogger("dcf_lab")

_NO_LAB = "No valuation is available for this company, so there are no numbers to change."
_UNSOLVABLE = ("These numbers do not produce a solvable valuation: the operating profit is "
               "not positive, or the stable-phase cost of capital does not clear the stable "
               "growth rate.")

# The range each input accepts. The request model in api.py enforces the same
# numbers; they are sent to the page so its fields can say them.
BOUNDS: dict[str, tuple[float, float]] = {
    "baseRevenue": (1.0, 1e16), "revenueGrowth": (-0.5, 2.0),
    "highGrowthYears": (0, 30), "fadeYears": (0, 20), "stableGrowth": (-0.10, 0.10),
    "marginToday": (-5.0, 0.99), "targetMargin": (-1.0, 0.99), "marginYears": (1, 50),
    "taxRate": (0.0, 0.60), "returnOnCapital": (0.001, 5.0), "salesToCapital": (0.01, 100.0),
    "stableReturn": (0.001, 5.0), "wacc": (0.01, 0.50), "riskFree": (-0.02, 0.30),
    "equityPremium": (0.0, 0.30), "beta": (0.0, 5.0), "costOfDebt": (0.0, 0.60),
    "debtWeight": (0.0, 0.99), "marginalTax": (0.0, 0.60),
    "cash": (0.0, 1e16), "debt": (0.0, 1e16), "minorityInterest": (0.0, 1e16),
    "shares": (1.0, 1e14), "liquidationProceeds": (0.0, 1e16),
    "failureProbability": (0.0, 1.0), "distressProceeds": (0.0, 1e16),
}
REINVESTMENT_METHODS = ("earnings", "salesToCapital")
END_VALUES = ("perpetuity", "liquidation")


def lab_ready(forecast: Optional[dict]) -> bool:
    """True when the forecast is one the lab can re-price."""
    return bool(forecast) and forecast.get("applicable") is not False \
        and isinstance(forecast.get("engineInputs"), dict)


def lab_model(forecast: dict) -> LabModel:
    """The model's own numbers: the exact arguments its chosen run used."""
    e = forecast["engineInputs"]
    return LabModel(
        base_revenue=e["baseRevenue"], margin_cur=e["marginCurrent"], margin_tgt=e["marginTarget"],
        tax=e["tax"], g_high=e["gHigh"], g_stable=e["gStable"],
        n_high=e["nHigh"], n_transition=e["nTransition"], beta=e["beta"],
        roic_high=e["roicHigh"], roic_stable=e["roicStable"],
        reinvest_method=e["reinvestMethod"], sales_to_capital=e["salesToCapital"],
        equity_adjust=e["equityAdjust"] or 0.0,
        cash=forecast.get("cash") or 0.0, debt=forecast.get("grossDebt") or 0.0,
        minority=forecast.get("minorityInterest") or 0.0,
        shares=e["shares"], rf=forecast["waccBuild"]["riskFreeRate"],
    )


def lab_inputs_from_body(body: Mapping[str, Any]) -> LabInputs:
    """camelCase request body -> LabInputs; a missing key or null keeps the model's number."""
    return LabInputs(**{field: body.get(key) for key, field in _NAMES.items()})


def _weights(components: Mapping[str, Any]) -> float:
    """The debt weight compute_wacc used, from its own unrounded amounts."""
    e, d = components.get("marketValueEquity"), components.get("bookValueDebt") or 0.0
    return d / (e + d) if (e and e > 0 and d > 0) else 0.0


def wacc_factory_for(forecast: dict, latest: Mapping) -> Callable[[dict], Callable]:
    """The cost of capital as a function of beta, for the parts the lab resolved.

    No part replaced: the site's own compute_wacc, argument for argument, as
    the model ran it. A new risk-free rate or equity premium goes into
    compute_wacc as its argument. A new cost of debt, debt weight or marginal
    tax rate replaces that part and the rate is recombined by the same formula.
    One flat rate replaces the build for every year."""
    e = forecast["engineInputs"]

    def factory(parts: dict) -> Callable[[Optional[float]], Optional[float]]:
        if parts.get("wacc") is not None:
            flat = parts["wacc"]
            return lambda b: flat
        rf = parts["riskFree"] if parts.get("riskFree") is not None else e["riskFree"]
        erp = parts["equityPremium"] if parts.get("equityPremium") is not None else e["equityPremium"]
        replaced = any(parts.get(k) is not None for k in ("costOfDebt", "debtWeight", "marginalTax"))
        memo: dict[Optional[float], Optional[float]] = {}

        def wacc_of_beta(b: Optional[float]) -> Optional[float]:
            if b not in memo:
                wacc, c = compute_wacc(latest, b, rf, erp, e["tax"], lease_debt=e["leaseDebt"] or 0.0)
                if replaced:
                    wacc = recombine_wacc(
                        ia.capm_discount_rate(b, rf=rf, erp=erp),
                        parts["costOfDebt"] if parts.get("costOfDebt") is not None else c["costOfDebtPretax"],
                        parts["marginalTax"] if parts.get("marginalTax") is not None else MARGINAL_TAX_RATE,
                        parts["debtWeight"] if parts.get("debtWeight") is not None else _weights(c))
                memo[b] = wacc
            return memo[b]
        return wacc_of_beta
    return factory


def _cost_of_capital_view(forecast: dict, latest: Mapping, parts: dict, beta: Optional[float],
                          wacc_of_beta: Callable) -> dict:
    """The parts in use, for the page: each one the reader's or the model's."""
    e = forecast["engineInputs"]
    rf = parts["riskFree"] if parts.get("riskFree") is not None else e["riskFree"]
    erp = parts["equityPremium"] if parts.get("equityPremium") is not None else e["equityPremium"]
    _, c = compute_wacc(latest, beta, rf, erp, e["tax"], lease_debt=e["leaseDebt"] or 0.0)
    flat = parts.get("wacc")
    return {
        "flat": flat is not None,
        "riskFree": c["riskFreeRate"], "equityPremium": c["equityRiskPremium"],
        "beta": beta, "costOfEquity": c["costOfEquity"],
        "costOfDebt": parts["costOfDebt"] if parts.get("costOfDebt") is not None else c["costOfDebtPretax"],
        "debtWeight": round(parts["debtWeight"] if parts.get("debtWeight") is not None else _weights(c), 4),
        "marginalTax": parts["marginalTax"] if parts.get("marginalTax") is not None else MARGINAL_TAX_RATE,
        "wacc": round(wacc_of_beta(beta), 4),
    }


_TYPES_FAILED = "This part of the lab could not be built for this company."


def lab_defaults(forecast: Optional[dict], latest: Mapping, *,
                 analysis: Optional[Mapping] = None, rows: Optional[list] = None) -> dict:
    """Every lab input with the model's own number, for the page to load.
    {"applicable": False, "reason"} when there is no valuation to change.

    With ``analysis`` and ``rows`` it also carries the model types priced on
    this company, the suggested type, the advantage table and the management
    table (dcf_lab_types.py). A failure in one of those four is logged and
    returned as not applicable for that key, so the defaults still load."""
    if not lab_ready(forecast):
        return {"applicable": False,
                "reason": _not_applicable(forecast)["reason"] if forecast else _NO_LAB}
    m = lab_model(forecast)
    factory = wacc_factory_for(forecast, latest)
    view = _cost_of_capital_view(forecast, latest, {}, m.beta, factory({}))
    inputs = {
        "baseRevenue": m.base_revenue, "revenueGrowth": m.g_high,
        "highGrowthYears": m.n_high, "fadeYears": m.n_transition, "stableGrowth": m.g_stable,
        "marginToday": m.margin_cur, "targetMargin": m.margin_tgt,
        "marginYears": (m.n_high + m.n_transition) or None, "taxRate": m.tax,
        "reinvestment": m.reinvest_method, "returnOnCapital": m.roic_high,
        "salesToCapital": m.sales_to_capital, "stableReturn": m.roic_stable,
        "wacc": view["wacc"], "riskFree": view["riskFree"], "equityPremium": view["equityPremium"],
        "beta": m.beta, "costOfDebt": view["costOfDebt"], "debtWeight": view["debtWeight"],
        "marginalTax": view["marginalTax"],
        "cash": m.cash, "debt": m.debt, "minorityInterest": m.minority, "shares": m.shares,
        "endValue": "perpetuity", "liquidationProceeds": None,
        "failureProbability": 0.0, "distressProceeds": 0.0,
    }
    assert set(inputs) == set(INPUT_NAMES)
    out = {
        "applicable": True,
        "inputs": inputs,
        "bounds": {k: {"min": lo, "max": hi} for k, (lo, hi) in BOUNDS.items()},
        "choices": {"reinvestment": list(REINVESTMENT_METHODS), "endValue": list(END_VALUES)},
        "baseYear": forecast.get("baseYear"),
        "valuePerShare": forecast.get("intrinsicPerShare"),
        "currentPrice": forecast.get("currentPrice"),
        "riskFreeForStableGrowth": m.rf,
    }
    if analysis is not None and rows is not None:
        import dcf_lab_types as types  # lazy: that module imports this one
        blocks = (
            ("modelTypes", lambda: types.presets(forecast, analysis, rows)),
            ("recommendation", lambda: types.recommendation(
                forecast, analysis, rows, model_types=out.get("modelTypes"))),
            ("advantage", lambda: types.advantage_table(forecast, latest)),
            ("management", lambda: types.management_table(forecast, latest, rows)),
        )
        for key, build in blocks:
            try:
                out[key] = build()
            except Exception:  # noqa: BLE001 - one block must not stop the defaults loading
                log.exception("dcf lab %s failed", key)
                out[key] = {"applicable": False, "reason": _TYPES_FAILED}
    return out


def build_lab_forecast(forecast: Optional[dict], latest: Mapping, lab: LabInputs) -> dict:
    """The page's forecast re-priced on the reader's numbers, or
    {"applicable": False, "reason"}."""
    if not lab_ready(forecast):
        return {"applicable": False,
                "reason": _not_applicable(forecast)["reason"] if forecast else _NO_LAB}
    model = lab_model(forecast)
    v = value_lab(model, lab, wacc_factory_for(forecast, latest))
    if v is None:
        return {"applicable": False, "reason": _UNSOLVABLE}

    a, engine, kw = forecast["assumptions"], v["engine"], v["kwargs"]
    value = v["valuePerShare"]
    price = forecast.get("currentPrice")
    comparable = (forecast.get("priceComparison") or {}).get("applicable") is not False
    mos = (round((value - price) / price, 4)
           if comparable and _finite(price) and price > 0 else None)
    horizon = len(engine["rows"])
    bridge = v["bridge"]
    view = _cost_of_capital_view(forecast, latest, v["waccParts"], kw["beta_high"], v["waccOfBeta"])
    return {
        **forecast,
        "assumptions": {
            **a, "horizonYears": horizon,
            "baseRevenue": kw["base_revenue"],
            # A stable perpetuity has no high-growth years: it grows at stable growth from today.
            "revenueGrowthInitial": kw["g_high"] if horizon else kw["g_stable"],
            "revenueGrowthTerminal": kw["g_stable"],
            "operatingMarginCurrent": kw["margin_cur"],
            "operatingMarginTarget": kw["margin_tgt"],
            "taxRate": kw["tax"], "roic": kw["roic_high"], "wacc": view["wacc"],
            "reinvestmentMethod": kw["reinvest_method"],
            "salesToCapital": kw["sales_to_capital"], "stableRoic": kw["roic_stable"],
            "cash": bridge["cash"], "grossDebt": bridge["debt"],
            "minorityInterest": bridge["minorityInterest"],
            "netDebt": bridge["debt"] - bridge["cash"], "dilutedShares": kw["shares"],
        },
        "years": [forecast["baseYear"] + t for t in range(1, horizon + 1)],
        "valuationSelection": None,
        "engineInputs": None,
        "rows": engine["rows"],
        "pvExplicit": engine["pvExplicit"],
        "terminalValue": v["terminalValue"],
        "pvTerminal": v["pvTerminal"],
        "firmValue": v["firmValue"],
        "cash": bridge["cash"], "grossDebt": bridge["debt"],
        "minorityInterest": bridge["minorityInterest"],
        "netDebt": bridge["debt"] - bridge["cash"],
        "equityValue": v["equityValue"],
        "intrinsicPerShare": value,
        "marginOfSafety": mos,
        "exitCrossCheckPerShare": None,
        "evEbitdaCrossCheckPerShare": None,
        "evEbitdaImpliedGrowth": None,
        "betaOneIntrinsicPerShare": None,
        "eva": None,
        "reverseDcf": None,
        # A liquidation value and a stable perpetuity have no growth grid.
        "sensitivity": (lab_sensitivity(v, wacc=view["wacc"])
                        if v["endValue"] == "perpetuity" else None),
        "labChecks": {
            "inputs": v["checks"],
            "highGrowthYears": kw["n_high"], "fadeYears": kw["n_transition"],
            "marginYears": kw["margin_years"],
            "costOfCapital": view,
            "waccStable": engine["waccStable"],
            "riskFreeUsed": v["riskFreeUsed"],
            "reinvestmentStable": engine.get("reinvestmentStable"),
            "endValue": v["endValue"],
            "liquidationProceeds": v["liquidationProceeds"] if v["endValue"] == "liquidation" else None,
            "terminalShare": v["terminalShare"],
            "valueIfItWorksPerShare": v["valueIfItWorksPerShare"],
            "failureProbability": v["failureProbability"],
            "distressPerShare": v["distressPerShare"],
            "valuePerShare": value,
            "modelValuePerShare": forecast.get("intrinsicPerShare"),
        },
    }
