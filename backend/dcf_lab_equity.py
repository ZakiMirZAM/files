"""DCF lab, equity track: price a reader's own inputs on the page's dividend
model, bank FCFE model and excess-return model.

Glue between the cached individual payload and the pure math in
valuation/lab_equity.py, in the shape of dcf_lab.py. The model's numbers are
the exact arguments each page run used (the payload's "engineInputs", written
under the damodaran engine only), and the result has the shape of that page
payload so the same section renders it, plus "labChecks".

An untouched lab is the page's own run: same arguments, same engine, so the
same value to the cent. Under VALUATION_ENGINE=legacy the payloads carry no
engineInputs and every model reports "not applicable".

Never mutates the analysis it is given: the payload is cached and shared.
"""
from __future__ import annotations

from typing import Any, Mapping, Optional

from valuation.lab_equity import (
    DIVIDEND_NAMES, EXCESS_NAMES, FCFE_NAMES,
    NA_COST_OF_EQUITY_AT_OR_BELOW_GROWTH, NA_UNSOLVABLE,
    DividendInputs, DividendModel, ExcessInputs, ExcessModel, FcfeInputs, FcfeModel,
    ke_function, value_dividend, value_excess, value_fcfe,
)

MODEL_IDS = ("dividend", "fcfe", "excessReturn")
# model id -> the page payload key it re-prices.
PAYLOAD_KEYS = {"dividend": "dividendDiscount", "fcfe": "fcfeRegulatory",
                "excessReturn": "residualIncome"}

_NO_LAB = "No valuation is available for this company, so there are no numbers to change."
_NO_MODEL = "This model has no value for this company, so there are no numbers to change."
_NO_INPUTS = ("The lab needs the exact inputs of the page's run, and this valuation "
              "does not record them.")
_REASONS = {
    NA_COST_OF_EQUITY_AT_OR_BELOW_GROWTH: (
        "The cost of equity in use is at or below the stable growth rate, so the value "
        "in stable growth has no finite answer. Use a higher cost of equity or a lower "
        "stable growth rate."),
    NA_UNSOLVABLE: (
        "These numbers do not produce a solvable valuation: earnings or book value per "
        "share is not positive, or the stable return on equity is not positive."),
}

# The range each input accepts. The request models in api.py enforce the same
# numbers; they are sent to the page so its fields can say them.
_KE_BOUNDS = {"costOfEquity": (0.01, 0.50), "riskFree": (-0.02, 0.30),
              "equityPremium": (0.0, 0.30), "beta": (0.0, 5.0)}
BOUNDS: dict[str, dict[str, tuple[float, float]]] = {
    "dividend": {
        "eps0": (0.0001, 1e6), "payout": (0.0, 1.0), "growth": (-0.5, 2.0),
        "highYears": (0, 30), "fadeYears": (0, 20), "stableGrowth": (-0.10, 0.10),
        "stableReturnOnEquity": (0.001, 5.0), "stablePayout": (0.0, 1.0), **_KE_BOUNDS,
    },
    "fcfe": {
        "bookValue": (0.0001, 1e7), "returnOnEquity": (0.001, 5.0),
        "growthStart": (-0.5, 2.0), "stableGrowth": (-0.10, 0.10), "years": (1, 30),
        **_KE_BOUNDS,
    },
    "excessReturn": {
        "bookValue": (0.0001, 1e7), "returnOnEquity": (0.001, 5.0),
        "retention": (0.0, 1.0), "stableGrowth": (-0.10, 0.10), "years": (1, 30),
        **_KE_BOUNDS,
    },
}
INTEGER_INPUTS = ("highYears", "fadeYears", "years")


# ── The page's own numbers ───────────────────────────────────────────────────

def _page(analysis: Optional[Mapping], model_id: str) -> Optional[dict]:
    return (analysis or {}).get(PAYLOAD_KEYS[model_id]) if model_id in PAYLOAD_KEYS else None


def _ready(page: Optional[Mapping]) -> bool:
    return bool(page) and page.get("applicable") is True \
        and isinstance(page.get("engineInputs"), dict)


def _not_ready_reason(page: Optional[Mapping]) -> str:
    if not page:
        return _NO_MODEL
    if page.get("applicable") is not True:
        return page.get("reason") or _NO_MODEL
    return _NO_INPUTS


def _model(model_id: str, e: Mapping):
    if model_id == "dividend":
        return DividendModel(
            eps0=e["eps0"], payout_high=e["payoutHigh"], g_high=e["gHigh"],
            g_stable=e["gStable"], beta=e["beta"], rf=e["riskFree"], erp=e["equityPremium"],
            roe_used=e["roeUsed"], roe_stable=e["roeStable"],
            n_high=e["nHigh"], n_transition=e["nTransition"], price=e["price"])
    if model_id == "fcfe":
        return FcfeModel(
            bvps0=e["bvps0"], roe=e["roe"], ke=e["ke"], g_start=e["gStart"],
            g_term=e["gTerm"], horizon=e["horizon"], beta=e["beta"], rf=e["riskFree"],
            erp=e["equityPremium"], price=e["price"])
    return ExcessModel(
        bvps0=e["bvps0"], roe=e["roe"], ke=e["ke"], retention=e["retention"],
        g_bv=e["gBv"], g_term=e["gTerm"], horizon=e["horizon"], fade=e["fade"],
        beta=e["beta"], rf=e["riskFree"], erp=e["equityPremium"], price=e["price"])


_NAMES = {"dividend": DIVIDEND_NAMES, "fcfe": FCFE_NAMES, "excessReturn": EXCESS_NAMES}
_INPUTS = {"dividend": DividendInputs, "fcfe": FcfeInputs, "excessReturn": ExcessInputs}
_VALUE = {"dividend": value_dividend, "fcfe": value_fcfe, "excessReturn": value_excess}


def equity_inputs_from_body(model_id: str, body: Mapping[str, Any]):
    """camelCase request body -> that model's Inputs; a missing key or null
    keeps the model's number."""
    return _INPUTS[model_id](**{f: body.get(k) for k, f in _NAMES[model_id].items()})


def _default_inputs(model_id: str, m) -> dict:
    if model_id == "dividend":
        inputs = {
            "eps0": m.eps0, "payout": m.payout_high, "growth": m.g_high,
            "highYears": m.n_high, "fadeYears": m.n_transition, "stableGrowth": m.g_stable,
            "stableReturnOnEquity": m.roe_stable, "stablePayout": None,
            "costOfEquity": ke_function(None, m.rf, m.erp)(m.beta),
        }
    else:
        inputs = {"bookValue": m.bvps0, "returnOnEquity": m.roe}
        if model_id == "fcfe":
            inputs["growthStart"] = m.g_start
        else:
            inputs["retention"] = m.retention
        inputs.update({"stableGrowth": m.g_term, "years": m.horizon, "costOfEquity": m.ke})
    inputs.update({"riskFree": m.rf, "equityPremium": m.erp, "beta": m.beta})
    assert set(inputs) == set(_NAMES[model_id])
    return inputs


def equity_lab_defaults(analysis: Optional[Mapping]) -> dict:
    """Every input of each equity model with the model's own number, for the
    page to load. A model the page could not value is listed with
    applicable False and its reason."""
    if not analysis:
        return {"applicable": False, "reason": _NO_LAB}
    models: dict[str, dict] = {}
    price = None
    for model_id in MODEL_IDS:
        page = _page(analysis, model_id)
        if page and price is None:
            price = page.get("currentPrice")
        if not _ready(page):
            models[model_id] = {"applicable": False, "reason": _not_ready_reason(page)}
            continue
        m = _model(model_id, page["engineInputs"])
        models[model_id] = {
            "applicable": True,
            "inputs": _default_inputs(model_id, m),
            "bounds": {k: {"min": lo, "max": hi} for k, (lo, hi) in BOUNDS[model_id].items()},
            "valuePerShare": page.get("intrinsicPerShare"),
            "riskFreeForStableGrowth": m.rf,
        }
    if not any(v["applicable"] for v in models.values()):
        return {"applicable": False, "reason": _NO_MODEL, "models": models,
                "currentPrice": price}
    return {"applicable": True, "models": models, "currentPrice": price}


# ── The page payload re-priced ───────────────────────────────────────────────

def _r(x: Optional[float], nd: int) -> Optional[float]:
    return round(x, nd) if x is not None else None


def _lab_checks(v: dict, page: Mapping) -> dict:
    kw = v["kwargs"]
    return {
        "inputs": v["checks"],
        "costOfEquity": round(v["costOfEquity"], 4),
        "flatCostOfEquity": v["flatCostOfEquity"],
        "riskFreeUsed": v["riskFreeUsed"],
        "equityPremiumUsed": v["equityPremiumUsed"],
        "stableGrowth": kw["g_stable"] if "g_stable" in kw else kw["g_term"],
        "stableGrowthSource": v["stableGrowthSource"],
        "valuePerShare": v.get("valuePerShare"),
        "modelValuePerShare": page.get("intrinsicPerShare"),
    }


def _shape_dividend(page: dict, v: dict) -> dict:
    kw, out = v["kwargs"], v["engine"]
    years = kw["n_high"] + kw["n_transition"]
    checks = _lab_checks(v, page)
    checks.update({
        "costOfEquityStable": round(v["costOfEquityStable"], 4),
        "highYears": kw["n_high"], "fadeYears": kw["n_transition"],
        "stableReturnOnEquity": kw["roe_stable"], "stablePayout": out.get("payoutStable"),
    })
    return {
        **page,
        "costOfEquity": round(v["costOfEquity"], 4),
        "eps0": round(kw["eps0"], 2),
        "dps0": round(kw["eps0"] * kw["payout_high"], 2),
        "payout": round(kw["payout_high"], 4),
        "retention": round(1.0 - kw["payout_high"], 4),
        "growthInitial": round(kw["g_high"] if years else kw["g_stable"], 4),
        "growthTerminal": round(kw["g_stable"], 4),
        "terminalPayout": out.get("payoutStable"),
        "horizonYears": years,
        "rows": out["rows"],
        "pvDividends": out.get("pvDividends"),
        "terminalValue": out.get("terminalValue"),
        "pvTerminal": out.get("pvTerminal"),
        "intrinsicPerShare": v["valuePerShare"],
        "marginOfSafety": v["marginOfSafety"],
        "recommendedStages": out["stageCount"],
        # These describe the model's own selection, not the reader's run.
        "stageVariants": None, "selectorStages": None, "archetype": None,
        "rationale": None, "hModel": None,
        "roeStableSource": ("yours" if v["checks"]["stableReturnOnEquity"]["status"] == "applied"
                            else page.get("roeStableSource")),
        "engineInputs": None,
        "labChecks": checks,
    }


def _shape_fcfe(page: dict, v: dict) -> dict:
    kw, out = v["kwargs"], v["engine"]
    return {
        **page,
        "costOfEquity": round(kw["ke"], 4),
        "bvps0": round(kw["bvps0"], 2),
        "roeUsed": round(kw["roe"], 4),
        "equityReinvestmentRate": round(kw["g_start"] / kw["roe"], 4),
        "growthInitial": round(kw["g_start"], 4),
        "growthTerminal": round(kw["g_term"], 4),
        "growthSource": ("Your number" if v["checks"]["growthStart"]["status"] == "applied"
                         else page.get("growthSource")),
        "horizonYears": out["horizonYears"],
        "rows": out["rows"],
        "pvFcfe": out["pvFcfe"],
        "terminalValue": out["terminalValue"],
        "pvTerminal": out["pvTerminal"],
        "intrinsicPerShare": v["valuePerShare"],
        "marginOfSafety": v["marginOfSafety"],
        "engineInputs": None,
        "labChecks": {**_lab_checks(v, page), "years": kw["horizon"]},
    }


def _shape_excess(page: dict, v: dict) -> dict:
    kw, out = v["kwargs"], v["engine"]
    return {
        **page,
        "costOfEquity": round(kw["ke"], 4),
        "bvps0": round(kw["bvps0"], 2),
        "roeUsed": round(kw["roe"], 4),
        "payout": round(1.0 - v["retention"], 4),
        "retention": round(v["retention"], 4),
        "growthTerminal": round(kw["g_term"], 4),
        "justifiedPB": out["justifiedPB"],
        "fairValueSingleStage": out["fairValueSingleStage"],
        "intrinsicPerShare": v["valuePerShare"],
        "marginOfSafety": v["marginOfSafety"],
        "horizonYears": out["horizonYears"],
        "rows": out["rows"],
        "terminalValue": out["terminalValue"],
        "pvTerminal": out["pvTerminal"],
        # The page's comparison describes the model's run, not the reader's.
        "pbVsRoe": None,
        "engineInputs": None,
        "labChecks": {**_lab_checks(v, page), "years": kw["horizon"],
                      "bookGrowthStart": kw["g_bv"]},
    }


_SHAPE = {"dividend": _shape_dividend, "fcfe": _shape_fcfe, "excessReturn": _shape_excess}


def build_equity_lab(analysis: Optional[Mapping], model_id: str,
                     body: Mapping[str, Any]) -> dict:
    """That model's page payload re-priced on the reader's numbers, or
    {"applicable": False, "reason"} (with the input checks when the lab ran)."""
    if not analysis:
        return {"applicable": False, "reason": _NO_LAB}
    if model_id not in PAYLOAD_KEYS:
        return {"applicable": False, "reason": _NO_MODEL}
    page = _page(analysis, model_id)
    if not _ready(page):
        return {"applicable": False, "reason": _not_ready_reason(page)}
    v = _VALUE[model_id](_model(model_id, page["engineInputs"]),
                         equity_inputs_from_body(model_id, body))
    if not v["applicable"]:
        return {"applicable": False, "reason": _REASONS[v["reasonCode"]],
                "labChecks": _lab_checks(v, page)}
    return _SHAPE[model_id](dict(page), v)
