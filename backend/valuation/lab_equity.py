"""DCF lab, equity track: a reader's own inputs through the three equity models
the page runs for banks and insurers.

Pure: no database, no env var, no network. Same pattern as valuation/lab.py:

  * a Model dataclass holds the exact arguments the page's run used
    (the payload's "engineInputs");
  * an Inputs dataclass where every field is optional and None keeps the
    model's number;
  * a resolver that applies or keeps each input and names the rule that kept
    it;
  * a value function that calls the existing engine and nothing else:
    run_ddm (dividend model), run_fcfe_regulatory (bank FCFE) and
    run_excess_return (excess return). No arithmetic is re-implemented here.

An untouched lab is the page's own run, so its value equals the page value to
the cent (test_dcf_lab_equity.py locks that).

Rules a reader's number cannot break (citations stay in code, never in copy):
  * Investment Valuation Ch.12: stable growth never exceeds the risk-free rate
    in use; a perpetuity needs a cost of equity above stable growth.
  * Ch.13: a payout or retention ratio lies between 0 and 1; the stable payout
    is 1 - g / stable ROE, so the stable ROE must be positive.
  * One flat cost of equity replaces the CAPM build, so its parts are kept.

When the reader does not set stable growth, it follows the page's own rule
from the inputs in use (dividend and bank FCFE: min(risk-free, growth);
excess return: min(risk-free, max(0, retention x ROE))), so a lower risk-free
rate or a lower growth rate carries through. Untouched, that is the model's
number exactly.

Not built: a return on equity that fades to a target level by the last year
(the "fadeReturnTo" input). run_excess_return takes one ROE for every year; a
fading ROE needs a small extension of that function (a per-year ROE path).
Calling it year by year would be a second engine, so the input is left out.
"""
from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Callable, Optional

from .engines import run_ddm
from .equity_engines import run_excess_return, run_fcfe_regulatory
from .stages import stable_beta, stable_return

__all__ = [
    "DIVIDEND_NAMES", "FCFE_NAMES", "EXCESS_NAMES",
    "DividendModel", "DividendInputs", "FcfeModel", "FcfeInputs",
    "ExcessModel", "ExcessInputs",
    "RULE_MISSING", "RULE_STABLE_GROWTH_ABOVE_RF", "RULE_FLAT_COST_OF_EQUITY",
    "RULE_PAYOUT_RANGE", "RULE_RETENTION_RANGE", "RULE_NEEDS_POSITIVE_ROE",
    "RULE_NEEDS_POSITIVE", "RULE_ONE_STAGE", "RULE_STABLE_PAYOUT_SET",
    "RULE_NEEDS_ONE_YEAR", "RULE_YEARS_BELOW_ZERO",
    "NA_COST_OF_EQUITY_AT_OR_BELOW_GROWTH", "NA_UNSOLVABLE",
    "ke_function", "resolve_dividend", "value_dividend",
    "resolve_fcfe", "value_fcfe", "resolve_excess", "value_excess",
]

RULE_MISSING = "missingInput"
RULE_STABLE_GROWTH_ABOVE_RF = "stableGrowthAboveRiskFree"
RULE_FLAT_COST_OF_EQUITY = "flatCostOfEquitySet"
RULE_PAYOUT_RANGE = "payoutOutsideZeroToOne"
RULE_RETENTION_RANGE = "retentionOutsideZeroToOne"
RULE_NEEDS_POSITIVE_ROE = "needsPositiveReturnOnEquity"
RULE_NEEDS_POSITIVE = "needsPositiveValue"
RULE_ONE_STAGE = "oneStageDoesNotUseIt"
RULE_STABLE_PAYOUT_SET = "stablePayoutSet"
RULE_NEEDS_ONE_YEAR = "needsOneYearOrMore"
RULE_YEARS_BELOW_ZERO = "yearsBelowZero"

NA_COST_OF_EQUITY_AT_OR_BELOW_GROWTH = "costOfEquityAtOrBelowStableGrowth"
NA_UNSOLVABLE = "unsolvable"

_KE_PARTS = ("riskFree", "equityPremium", "beta")

# camelCase input name -> Inputs field, in the order the page lists them.
DIVIDEND_NAMES = {
    "eps0": "eps0", "payout": "payout", "growth": "growth",
    "highYears": "high_years", "fadeYears": "fade_years",
    "stableGrowth": "stable_growth", "stableReturnOnEquity": "stable_return_on_equity",
    "stablePayout": "stable_payout",
    "costOfEquity": "cost_of_equity", "riskFree": "risk_free",
    "equityPremium": "equity_premium", "beta": "beta",
}
FCFE_NAMES = {
    "bookValue": "book_value", "returnOnEquity": "return_on_equity",
    "growthStart": "growth_start", "stableGrowth": "stable_growth", "years": "years",
    "costOfEquity": "cost_of_equity", "riskFree": "risk_free",
    "equityPremium": "equity_premium", "beta": "beta",
}
EXCESS_NAMES = {
    "bookValue": "book_value", "returnOnEquity": "return_on_equity",
    "retention": "retention", "stableGrowth": "stable_growth", "years": "years",
    "costOfEquity": "cost_of_equity", "riskFree": "risk_free",
    "equityPremium": "equity_premium", "beta": "beta",
}


# ── Models (the page's exact arguments) and inputs (the reader's numbers) ────

@dataclass(frozen=True)
class DividendModel:
    eps0: float
    payout_high: float
    g_high: float
    g_stable: float
    beta: Optional[float]
    rf: float
    erp: float
    roe_used: float
    roe_stable: float
    n_high: int
    n_transition: int
    price: Optional[float]


@dataclass(frozen=True)
class DividendInputs:
    eps0: Optional[float] = None
    payout: Optional[float] = None
    growth: Optional[float] = None
    high_years: Optional[int] = None
    fade_years: Optional[int] = None
    stable_growth: Optional[float] = None
    stable_return_on_equity: Optional[float] = None
    stable_payout: Optional[float] = None
    cost_of_equity: Optional[float] = None      # one flat rate for every year
    risk_free: Optional[float] = None
    equity_premium: Optional[float] = None
    beta: Optional[float] = None


@dataclass(frozen=True)
class FcfeModel:
    bvps0: float
    roe: float
    ke: float
    g_start: float
    g_term: float
    horizon: int
    beta: Optional[float]
    rf: float
    erp: float
    price: Optional[float]


@dataclass(frozen=True)
class FcfeInputs:
    book_value: Optional[float] = None
    return_on_equity: Optional[float] = None
    growth_start: Optional[float] = None
    stable_growth: Optional[float] = None
    years: Optional[int] = None
    cost_of_equity: Optional[float] = None
    risk_free: Optional[float] = None
    equity_premium: Optional[float] = None
    beta: Optional[float] = None


@dataclass(frozen=True)
class ExcessModel:
    bvps0: float
    roe: float
    ke: float
    retention: float
    g_bv: float
    g_term: float
    horizon: int
    fade: bool
    beta: Optional[float]
    rf: float
    erp: float
    price: Optional[float]


@dataclass(frozen=True)
class ExcessInputs:
    book_value: Optional[float] = None
    return_on_equity: Optional[float] = None
    retention: Optional[float] = None
    stable_growth: Optional[float] = None
    years: Optional[int] = None
    cost_of_equity: Optional[float] = None
    risk_free: Optional[float] = None
    equity_premium: Optional[float] = None
    beta: Optional[float] = None


assert {f.name for f in fields(DividendInputs)} == set(DIVIDEND_NAMES.values())
assert {f.name for f in fields(FcfeInputs)} == set(FCFE_NAMES.values())
assert {f.name for f in fields(ExcessInputs)} == set(EXCESS_NAMES.values())


# ── Shared pieces ────────────────────────────────────────────────────────────

def ke_function(flat: Optional[float], rf: float, erp: float) -> Callable[[Optional[float]], float]:
    """Cost of equity as a function of beta: the flat rate, or CAPM
    rf + beta x premium with no beta meaning the market's own (beta 1), the
    same arithmetic as financial_db.capm_discount_rate(market_fallback=True)."""
    if flat is not None:
        return lambda b: flat
    return lambda b: rf + (1.0 if b is None else float(b)) * erp


def _check(rule: Optional[str]) -> dict:
    return {"status": "applied" if rule is None else "kept", "rule": rule}


class _Rules:
    """Input-by-input bookkeeping shared by the three resolvers."""

    def __init__(self, names: dict, lab) -> None:
        self.names, self.lab = names, lab
        self.rules: dict[str, Optional[str]] = {n: RULE_MISSING for n in names}

    def given(self, name: str):
        return getattr(self.lab, self.names[name])

    def applied(self, name: str) -> bool:
        return self.rules[name] is None

    def take(self, name: str, fallback, *, ok: Callable[[float], bool] = lambda v: True,
             rule: Optional[str] = None):
        """The reader's value when given and allowed, else the model's."""
        value = self.given(name)
        if value is None:
            return fallback
        if not ok(value):
            self.rules[name] = rule
            return fallback
        self.rules[name] = None
        return value

    def checks(self) -> dict:
        return {n: _check(self.rules[n]) for n in self.names}

    def cost_of_equity_parts(self, beta: Optional[float], rf: float, erp: float):
        """(flat, rf, erp, beta, parts_changed). A flat cost of equity keeps
        its parts; the risk-free rate in use is then the model's."""
        flat = self.given("costOfEquity")
        if flat is not None:
            self.rules["costOfEquity"] = None
        changed = False
        values = {"riskFree": rf, "equityPremium": erp, "beta": beta}
        for name in _KE_PARTS:
            v = self.given(name)
            if v is None:
                continue
            if flat is not None:
                self.rules[name] = RULE_FLAT_COST_OF_EQUITY
            else:
                self.rules[name], values[name], changed = None, v, True
        return flat, values["riskFree"], values["equityPremium"], values["beta"], changed

    def stable_growth(self, model_value: float, rf_used: float, derived: Callable[[], float],
                      drivers: tuple[str, ...]) -> tuple[float, str]:
        """The reader's stable growth when at or below the risk-free rate in
        use; else the page's rule on the inputs in use when one of its drivers
        changed; else the model's number."""
        v = self.given("stableGrowth")
        if v is not None:
            if v > rf_used + 1e-9:
                self.rules["stableGrowth"] = RULE_STABLE_GROWTH_ABOVE_RF
            else:
                self.rules["stableGrowth"] = None
                return v, "yours"
        if any(self.applied(d) for d in drivers):
            return derived(), "pageRule"
        return model_value, "model"


def _not_applicable(code: str, resolved: dict) -> dict:
    return {"applicable": False, "reasonCode": code, **resolved}


# ── Dividend model ───────────────────────────────────────────────────────────

def resolve_dividend(model: DividendModel, lab: DividendInputs) -> dict:
    r = _Rules(DIVIDEND_NAMES, lab)
    eps0 = r.take("eps0", model.eps0, ok=lambda v: v > 0, rule=RULE_NEEDS_POSITIVE)
    payout = r.take("payout", model.payout_high, ok=lambda v: 0.0 <= v <= 1.0,
                    rule=RULE_PAYOUT_RANGE)
    n_high = int(r.take("highYears", model.n_high, ok=lambda v: v >= 0, rule=RULE_YEARS_BELOW_ZERO))
    n_transition = int(r.take("fadeYears", model.n_transition, ok=lambda v: v >= 0,
                              rule=RULE_YEARS_BELOW_ZERO))
    one_stage = n_high + n_transition == 0
    g_high = r.take("growth", model.g_high, ok=lambda v: not one_stage, rule=RULE_ONE_STAGE)

    flat, rf, erp, beta, parts_changed = r.cost_of_equity_parts(model.beta, model.rf, model.erp)
    ke_of_beta = ke_function(flat, rf, erp)
    ke_changed = flat is not None or parts_changed

    g_stable, g_source = r.stable_growth(
        model.g_stable, rf, lambda: min(rf, g_high), ("growth", "riskFree"))

    # Stable payout: the reader's own, or 1 - g / stable ROE from the stable ROE.
    payout_stable = r.take("stablePayout", None, ok=lambda v: 0.0 <= v <= 1.0,
                           rule=RULE_PAYOUT_RANGE)
    if payout_stable is not None and lab.stable_return_on_equity is not None:
        r.rules["stableReturnOnEquity"] = RULE_STABLE_PAYOUT_SET
        roe_stable = model.roe_stable
    else:
        # Untouched, the model's number. A new cost of equity moves it by the
        # page's own rule: halfway between the ROE and the stable cost of equity.
        fallback = (stable_return(model.roe_used, None,
                                  ke_of_beta(stable_beta(beta, from_high_growth=True)))[0]
                    if ke_changed else model.roe_stable)
        roe_stable = r.take("stableReturnOnEquity", fallback, ok=lambda v: v > 0,
                            rule=RULE_NEEDS_POSITIVE_ROE)

    kwargs = {
        "eps0": eps0, "payout_high": payout, "g_high": g_high, "g_stable": g_stable,
        "beta_high": beta, "roe_stable": roe_stable,
        "n_high": n_high, "n_transition": n_transition, "payout_stable": payout_stable,
    }
    ke_stable = ke_of_beta(stable_beta(beta, from_high_growth=not one_stage))
    return {
        "kwargs": kwargs, "checks": r.checks(), "keOfBeta": ke_of_beta,
        "costOfEquity": ke_of_beta(beta), "costOfEquityStable": ke_stable,
        "flatCostOfEquity": flat is not None,
        "riskFreeUsed": rf, "equityPremiumUsed": erp,
        "stableGrowthSource": g_source,
    }


def _mos_rounded(value: float, price: Optional[float]) -> Optional[float]:
    """engines._mos: on the rounded value, positive price only."""
    if price is None or price <= 0:
        return None
    return round((value - price) / price, 4)


def _mos_raw(intrinsic: float, price: Optional[float]) -> Optional[float]:
    """individualanalysis: on the unrounded value, any price but None or 0."""
    if price in (None, 0):
        return None
    return round((intrinsic - price) / price, 4)


def value_dividend(model: DividendModel, lab: DividendInputs) -> dict:
    """The resolved dividend model through run_ddm. {"applicable": False,
    "reasonCode"} when the stable cost of equity does not clear stable growth
    or the engine cannot solve it, never a fabricated value."""
    res = resolve_dividend(model, lab)
    kw = res["kwargs"]
    if res["costOfEquityStable"] <= kw["g_stable"]:
        return _not_applicable(NA_COST_OF_EQUITY_AT_OR_BELOW_GROWTH, res)
    out = run_ddm(ke_of_beta=res["keOfBeta"], **kw)
    if out is None:
        return _not_applicable(NA_UNSOLVABLE, res)
    value = round(out["intrinsicPerShare"], 2)
    return {"applicable": True, **res, "engine": out, "valuePerShare": value,
            "marginOfSafety": _mos_rounded(value, model.price)}


# ── Bank FCFE ────────────────────────────────────────────────────────────────

def _resolve_book_side(r: _Rules, model) -> dict:
    bvps0 = r.take("bookValue", model.bvps0, ok=lambda v: v > 0, rule=RULE_NEEDS_POSITIVE)
    roe = r.take("returnOnEquity", model.roe, ok=lambda v: v > 0, rule=RULE_NEEDS_POSITIVE_ROE)
    horizon = int(r.take("years", model.horizon, ok=lambda v: v >= 1, rule=RULE_NEEDS_ONE_YEAR))
    flat, rf, erp, beta, parts_changed = r.cost_of_equity_parts(model.beta, model.rf, model.erp)
    if flat is not None:
        ke = flat
    elif parts_changed:
        ke = ke_function(None, rf, erp)(beta)
    else:
        ke = model.ke          # the page's own rate, exactly
    return {"bvps0": bvps0, "roe": roe, "horizon": horizon, "ke": ke, "rf": rf, "erp": erp,
            "beta": beta, "flat": flat is not None}


def resolve_fcfe(model: FcfeModel, lab: FcfeInputs) -> dict:
    r = _Rules(FCFE_NAMES, lab)
    b = _resolve_book_side(r, model)
    g_start = r.take("growthStart", model.g_start)
    g_term, g_source = r.stable_growth(
        model.g_term, b["rf"], lambda: min(b["rf"], g_start), ("growthStart", "riskFree"))
    kwargs = {"bvps0": b["bvps0"], "roe": b["roe"], "ke": b["ke"], "g_term": g_term,
              "g_start": g_start, "horizon": b["horizon"]}
    return {"kwargs": kwargs, "checks": r.checks(), "costOfEquity": b["ke"],
            "flatCostOfEquity": b["flat"], "riskFreeUsed": b["rf"],
            "equityPremiumUsed": b["erp"], "beta": b["beta"], "stableGrowthSource": g_source}


def value_fcfe(model: FcfeModel, lab: FcfeInputs) -> dict:
    res = resolve_fcfe(model, lab)
    kw = res["kwargs"]
    if kw["ke"] <= kw["g_term"]:
        return _not_applicable(NA_COST_OF_EQUITY_AT_OR_BELOW_GROWTH, res)
    out = run_fcfe_regulatory(**kw)
    if out is None:
        return _not_applicable(NA_UNSOLVABLE, res)
    return {"applicable": True, **res, "engine": out,
            "valuePerShare": out["intrinsicPerShare"],
            "marginOfSafety": _mos_raw(out["raw"]["intrinsic"], model.price)}


# ── Excess return ────────────────────────────────────────────────────────────

def resolve_excess(model: ExcessModel, lab: ExcessInputs) -> dict:
    r = _Rules(EXCESS_NAMES, lab)
    b = _resolve_book_side(r, model)
    retention = r.take("retention", model.retention, ok=lambda v: 0.0 <= v <= 1.0,
                       rule=RULE_RETENTION_RANGE)
    # Book value grows by retention x ROE (the page's rule); untouched, the
    # model's own product.
    moved = r.applied("returnOnEquity") or r.applied("retention")
    g_bv = retention * b["roe"] if moved else model.g_bv
    g_term, g_source = r.stable_growth(
        model.g_term, b["rf"], lambda: min(b["rf"], max(0.0, g_bv)),
        ("returnOnEquity", "retention", "riskFree"))
    kwargs = {"bvps0": b["bvps0"], "roe": b["roe"], "ke": b["ke"], "g_term": g_term,
              "g_bv": g_bv, "horizon": b["horizon"], "fade": model.fade}
    return {"kwargs": kwargs, "checks": r.checks(), "costOfEquity": b["ke"],
            "flatCostOfEquity": b["flat"], "riskFreeUsed": b["rf"],
            "equityPremiumUsed": b["erp"], "beta": b["beta"], "retention": retention,
            "stableGrowthSource": g_source}


def value_excess(model: ExcessModel, lab: ExcessInputs) -> dict:
    res = resolve_excess(model, lab)
    kw = res["kwargs"]
    if kw["ke"] <= kw["g_term"]:
        return _not_applicable(NA_COST_OF_EQUITY_AT_OR_BELOW_GROWTH, res)
    out = run_excess_return(**kw)
    if out is None:
        return _not_applicable(NA_UNSOLVABLE, res)
    return {"applicable": True, **res, "engine": out,
            "valuePerShare": out["intrinsicPerShare"],
            "marginOfSafety": _mos_raw(out["raw"]["intrinsic"], model.price)}
