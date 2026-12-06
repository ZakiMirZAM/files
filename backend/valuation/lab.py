"""DCF lab: a reader's own inputs run through the production engine.

Pure: no database, no env var, no network. The page's own numbers come in as
LabModel (the exact arguments the chosen valuation ran on). The reader's
numbers come in as LabInputs, where every field is optional and None means
"keep the model's number". Each lab input is either applied or kept, and a
kept input carries the rule that kept it, so the page can say why. This is the
pattern of valuation/story.py with one difference: a lab input sets its engine
argument directly, where a story input is derived from a narrative.

The engine is run_fcff_revenue and nothing here re-implements it. An untouched
lab is the model's own run, so its value equals the page's value to the cent
(test_dcf_lab.py locks that).

Rules a reader's number cannot break (citations stay in code, never in copy):
  * Investment Valuation Ch.12: stable growth never exceeds the risk-free
    rate, and a firm that grows forever must earn enough on new capital to
    fund that growth (g / return below 90% of profit).
  * Investment Valuation Ch.12, "Liquidation Value": a business with a finite
    life ends in a sale of its assets, not in a perpetuity.
  * Narrative and Numbers Ch.9: value = value if the business survives
    x (1 - p) + distress proceeds x p.

The cost of capital is injected as a factory: the caller turns the lab's cost
of capital parts into the engine's wacc_of_beta callable, so this module never
imports the company row or individualanalysis.
"""
from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Callable, Optional

from .engines import run_fcff_revenue
from .story import failure_adjusted

__all__ = [
    "INPUT_NAMES", "WACC_PARTS", "LabModel", "LabInputs",
    "RULE_MISSING", "RULE_STABLE_GROWTH_ABOVE_RF", "RULE_RETURN_TOO_LOW",
    "RULE_MARGIN_AT_100", "RULE_ONE_STAGE", "RULE_NEEDS_SALES_TO_CAPITAL",
    "RULE_NEEDS_RETURN", "RULE_NOT_USED_ON_SALES_TO_CAPITAL",
    "RULE_NOT_USED_ON_EARNINGS", "RULE_FLAT_WACC",
    "RULE_MARGIN_YEARS", "RULE_LIQUIDATION_NEEDS_YEARS", "RULE_NOT_LIQUIDATION",
    "STABLE_REINVESTMENT_MAX", "recombine_wacc", "resolve_lab", "value_lab",
    "lab_sensitivity",
]

# camelCase input name -> LabInputs field, in the order the page lists them.
_NAMES = {
    "baseRevenue": "base_revenue", "revenueGrowth": "revenue_growth",
    "highGrowthYears": "high_years", "fadeYears": "fade_years",
    "stableGrowth": "stable_growth",
    "marginToday": "margin_today", "targetMargin": "target_margin",
    "marginYears": "margin_years", "taxRate": "tax_rate",
    "reinvestment": "reinvestment", "returnOnCapital": "return_on_capital",
    "salesToCapital": "sales_to_capital", "stableReturn": "stable_return",
    "wacc": "wacc", "riskFree": "risk_free", "equityPremium": "equity_premium",
    "beta": "beta", "costOfDebt": "cost_of_debt", "debtWeight": "debt_weight",
    "marginalTax": "marginal_tax",
    "cash": "cash", "debt": "debt", "minorityInterest": "minority_interest",
    "shares": "shares",
    "endValue": "end_value", "liquidationProceeds": "liquidation_proceeds",
    "failureProbability": "failure_probability", "distressProceeds": "distress_proceeds",
}
INPUT_NAMES = tuple(_NAMES)
# The cost of capital parts the factory receives (None = the model's own).
WACC_PARTS = ("wacc", "riskFree", "equityPremium", "costOfDebt", "debtWeight", "marginalTax")

RULE_MISSING = "missingInput"
RULE_STABLE_GROWTH_ABOVE_RF = "stableGrowthAboveRiskFree"
RULE_RETURN_TOO_LOW = "stableReturnTooLowForGrowth"
RULE_MARGIN_AT_100 = "marginAtOrAbove100"
RULE_ONE_STAGE = "oneStageDoesNotUseIt"
RULE_NEEDS_SALES_TO_CAPITAL = "needsSalesToCapital"
RULE_NEEDS_RETURN = "needsPositiveReturn"
RULE_NOT_USED_ON_SALES_TO_CAPITAL = "notUsedOnSalesToCapital"
RULE_NOT_USED_ON_EARNINGS = "notUsedOnEarningsMethod"
RULE_FLAT_WACC = "flatCostOfCapitalSet"
RULE_MARGIN_YEARS = "marginYearsOutsidePeriod"
RULE_LIQUIDATION_NEEDS_YEARS = "liquidationNeedsForecastYears"
RULE_NOT_LIQUIDATION = "endValueIsNotLiquidation"

# The engine's own last line of defence (run_fcff_revenue): a stable period
# cannot reinvest 90% or more of profit forever.
STABLE_REINVESTMENT_MAX = 0.90


@dataclass(frozen=True)
class LabModel:
    """The model's own numbers: the exact arguments its chosen run used."""
    base_revenue: float
    margin_cur: float
    margin_tgt: float
    tax: float
    g_high: float
    g_stable: float
    n_high: int
    n_transition: int
    beta: Optional[float]
    roic_high: Optional[float]
    roic_stable: Optional[float]
    reinvest_method: str            # "earnings" | "salesToCapital"
    sales_to_capital: Optional[float]
    equity_adjust: float            # cash - debt - minority interest, exact
    cash: float
    debt: float
    minority: float
    shares: float
    rf: float                       # the risk-free rate the model used (the cap on stable growth)


@dataclass(frozen=True)
class LabInputs:
    """Every field optional; None keeps the model's number."""
    base_revenue: Optional[float] = None
    revenue_growth: Optional[float] = None
    high_years: Optional[int] = None
    fade_years: Optional[int] = None
    stable_growth: Optional[float] = None
    margin_today: Optional[float] = None
    target_margin: Optional[float] = None
    margin_years: Optional[int] = None
    tax_rate: Optional[float] = None
    reinvestment: Optional[str] = None      # "earnings" | "salesToCapital"
    return_on_capital: Optional[float] = None
    sales_to_capital: Optional[float] = None
    stable_return: Optional[float] = None
    wacc: Optional[float] = None            # one flat rate for every year
    risk_free: Optional[float] = None
    equity_premium: Optional[float] = None
    beta: Optional[float] = None
    cost_of_debt: Optional[float] = None    # pre-tax
    debt_weight: Optional[float] = None
    marginal_tax: Optional[float] = None
    cash: Optional[float] = None
    debt: Optional[float] = None
    minority_interest: Optional[float] = None
    shares: Optional[float] = None
    end_value: Optional[str] = None         # "perpetuity" | "liquidation"
    liquidation_proceeds: Optional[float] = None
    failure_probability: Optional[float] = None
    distress_proceeds: Optional[float] = None


assert {f.name for f in fields(LabInputs)} == set(_NAMES.values())


def recombine_wacc(cost_of_equity: float, cost_of_debt: Optional[float],
                   marginal_tax: float, debt_weight: float) -> float:
    """WACC from its parts: (1 - wD) x ke + wD x kd x (1 - marginal tax).

    The same formula as individualanalysis.compute_wacc, used only when a
    reader replaces the cost of debt, the debt weight or the marginal tax rate.
    A firm with no debt, or no cost of debt, pays its cost of equity."""
    if cost_of_debt is None or debt_weight <= 0:
        return cost_of_equity
    w = min(max(debt_weight, 0.0), 1.0)
    return (1.0 - w) * cost_of_equity + w * cost_of_debt * (1.0 - marginal_tax)


def _check(rule: Optional[str]) -> dict:
    return {"status": "applied" if rule is None else "kept", "rule": rule}


def resolve_lab(model: LabModel, lab: LabInputs) -> dict:
    """Decide, input by input, whether the reader's number or the model's is
    used, and build the engine kwargs. The order matters: the stage lengths
    decide which inputs the engine reads, the risk-free rate caps stable
    growth, and stable growth sets the floor for the stable return."""
    rules: dict[str, Optional[str]] = {name: RULE_MISSING for name in INPUT_NAMES}

    def given(name: str):
        return getattr(lab, _NAMES[name])

    def take(name: str, fallback):
        """Apply a plain input: the reader's value when given, else the model's."""
        value = given(name)
        if value is None:
            return fallback
        rules[name] = None
        return value

    # 1. Stage lengths. Zero explicit years is the stable perpetuity off
    #    today's margin: it reads no high-growth rate, no target margin and no
    #    sales to capital.
    n_high = int(take("highGrowthYears", model.n_high))
    n_transition = int(take("fadeYears", model.n_transition))
    total = n_high + n_transition
    one_stage = total == 0

    base_revenue = take("baseRevenue", model.base_revenue)
    tax = take("taxRate", model.tax)
    shares = take("shares", model.shares)

    def unless_one_stage(name: str, fallback):
        value = given(name)
        if value is None:
            return fallback
        if one_stage:
            rules[name] = RULE_ONE_STAGE
            return fallback
        rules[name] = None
        return value

    g_high = unless_one_stage("revenueGrowth", model.g_high)

    # 2. Margins. A margin at or above 100% is not a margin.
    def margin(name: str, fallback, *, needs_years: bool):
        value = given(name)
        if value is None:
            return fallback
        if value >= 1:
            rules[name] = RULE_MARGIN_AT_100
            return fallback
        if needs_years and one_stage:
            rules[name] = RULE_ONE_STAGE
            return fallback
        rules[name] = None
        return value

    margin_cur = margin("marginToday", model.margin_cur, needs_years=False)
    margin_tgt = margin("targetMargin", model.margin_tgt, needs_years=True)
    margin_years = given("marginYears")
    if margin_years is not None:
        if one_stage:
            rules["marginYears"], margin_years = RULE_ONE_STAGE, None
        elif not 1 <= margin_years <= total:
            rules["marginYears"], margin_years = RULE_MARGIN_YEARS, None
        else:
            rules["marginYears"] = None

    # 3. Cost of capital parts. One flat rate replaces the build, so the parts
    #    are then kept. The risk-free rate in use also caps stable growth.
    flat = given("wacc")
    parts: dict[str, Optional[float]] = dict.fromkeys(WACC_PARTS)
    if flat is not None:
        rules["wacc"] = None
        parts["wacc"] = flat
    for name in WACC_PARTS[1:]:
        value = given(name)
        if value is None:
            continue
        if flat is not None:
            rules[name] = RULE_FLAT_WACC
        else:
            rules[name] = None
            parts[name] = value
    beta = model.beta
    if given("beta") is not None:
        if flat is not None:
            rules["beta"] = RULE_FLAT_WACC
        else:
            rules["beta"], beta = None, given("beta")
    rf_used = parts["riskFree"] if parts["riskFree"] is not None else model.rf

    # 4. Stable growth never exceeds the risk-free rate in use.
    g_stable = model.g_stable
    if given("stableGrowth") is not None:
        if given("stableGrowth") > rf_used + 1e-9:
            rules["stableGrowth"] = RULE_STABLE_GROWTH_ABOVE_RF
        else:
            rules["stableGrowth"], g_stable = None, given("stableGrowth")

    # 5. Reinvestment. Sales to capital given without a method switches the
    #    method, as a story does. The earnings method needs a positive return.
    method, s2c, roic_high = model.reinvest_method, model.sales_to_capital, model.roic_high
    wanted = given("reinvestment")
    new_s2c, new_roic = given("salesToCapital"), given("returnOnCapital")
    if wanted is not None:
        target = wanted
    elif new_s2c is not None and not one_stage:
        target = "salesToCapital"
    else:
        target = method
    if target == "salesToCapital":
        candidate = new_s2c if new_s2c is not None else s2c
        if candidate is None or candidate <= 0:
            # No ratio to run on: the model's method stays.
            if wanted is not None:
                rules["reinvestment"] = RULE_NEEDS_SALES_TO_CAPITAL
        else:
            method = "salesToCapital"
            if wanted is not None:
                rules["reinvestment"] = None
            if new_s2c is None:
                s2c = candidate
            elif one_stage:
                rules["salesToCapital"] = RULE_ONE_STAGE
            else:
                rules["salesToCapital"], s2c = None, new_s2c
    else:
        candidate = new_roic if (new_roic is not None and new_roic > 0) else roic_high
        if candidate is None or candidate <= 0:
            if wanted is not None:
                rules["reinvestment"] = RULE_NEEDS_RETURN
        else:
            method = "earnings"
            if wanted is not None:
                rules["reinvestment"] = None
        if new_s2c is not None:
            rules["salesToCapital"] = RULE_ONE_STAGE if one_stage else RULE_NOT_USED_ON_EARNINGS
    if new_roic is not None:
        if new_roic <= 0:
            rules["returnOnCapital"] = RULE_NEEDS_RETURN
        elif method == "salesToCapital":
            rules["returnOnCapital"] = RULE_NOT_USED_ON_SALES_TO_CAPITAL
        else:
            rules["returnOnCapital"], roic_high = None, new_roic

    # 6. The stable return must fund stable growth with less than 90% of profit.
    roic_stable = model.roic_stable
    wanted_return = given("stableReturn")
    if wanted_return is not None:
        too_low = wanted_return <= 0 or (
            g_stable > 0 and g_stable / wanted_return >= STABLE_REINVESTMENT_MAX)
        if too_low:
            rules["stableReturn"] = RULE_RETURN_TOO_LOW
        else:
            rules["stableReturn"], roic_stable = None, wanted_return

    # 7. The bridge from the business to the shares.
    cash = take("cash", model.cash)
    debt = take("debt", model.debt)
    minority = take("minorityInterest", model.minority)
    equity_adjust = (model.equity_adjust + (cash - model.cash)
                     - (debt - model.debt) - (minority - model.minority))

    # 8. End value. Liquidation needs at least one forecast year to end in.
    end_value = "perpetuity"
    if given("endValue") is not None:
        if given("endValue") == "liquidation" and one_stage:
            rules["endValue"] = RULE_LIQUIDATION_NEEDS_YEARS
        else:
            rules["endValue"], end_value = None, given("endValue")
    proceeds = given("liquidationProceeds")
    if proceeds is not None:
        rules["liquidationProceeds"] = None if end_value == "liquidation" else RULE_NOT_LIQUIDATION
    liquidation = proceeds if (proceeds is not None and end_value == "liquidation") else 0.0

    # 9. Failure defaults to no failure.
    probability = take("failureProbability", 0.0)
    distress = take("distressProceeds", 0.0)

    kwargs = {
        "base_revenue": base_revenue, "margin_cur": margin_cur, "margin_tgt": margin_tgt,
        "tax": tax, "g_high": g_high, "g_stable": g_stable,
        "n_high": n_high, "n_transition": n_transition,
        "beta_high": beta, "roic_high": roic_high, "roic_stable": roic_stable,
        "reinvest_method": method, "sales_to_capital": s2c,
        "equity_adjust": equity_adjust, "shares": shares,
        "margin_years": margin_years,
    }
    return {
        "kwargs": kwargs,
        "checks": {name: _check(rules[name]) for name in INPUT_NAMES},
        "waccParts": parts,
        "riskFreeUsed": rf_used,
        "bridge": {"cash": cash, "debt": debt, "minorityInterest": minority},
        "endValue": end_value,
        "liquidationProceeds": liquidation,
        "failureProbability": probability,
        "distressProceeds": distress,
    }


def _finish(engine: dict, resolved: dict) -> dict:
    """The engine's output with the lab's end value and failure adjustment."""
    kw = resolved["kwargs"]
    firm, equity = engine["firmValue"], engine["equityValue"]
    terminal, pv_terminal = engine["terminalValue"], engine["pvTerminal"]
    value = engine["intrinsicPerShare"]
    if resolved["endValue"] == "liquidation":
        # The business is sold in the last forecast year: the proceeds replace
        # the perpetuity and are discounted with that year's cumulated factor.
        terminal = resolved["liquidationProceeds"]
        pv_terminal = terminal / engine["rows"][-1]["discountFactor"]
        firm = engine["pvExplicit"] + pv_terminal
        equity = firm + (kw["equity_adjust"] or 0.0)
        value = round(equity / kw["shares"], 2)
    distress_per_share = resolved["distressProceeds"] / kw["shares"]
    return {
        "terminalValue": round(terminal, 2), "pvTerminal": round(pv_terminal, 2),
        "firmValue": round(firm, 2), "equityValue": round(equity, 2),
        "valueIfItWorksPerShare": value,
        "distressPerShare": distress_per_share,
        "valuePerShare": round(
            failure_adjusted(value, resolved["failureProbability"], distress_per_share), 2),
        "terminalShare": (round(pv_terminal / firm, 4) if firm > 0 else None),
    }


def value_lab(model: LabModel, lab: LabInputs,
              wacc_factory: Callable[[dict], Callable[[Optional[float]], Optional[float]]],
              ) -> Optional[dict]:
    """Run the resolved lab through run_fcff_revenue. ``wacc_factory`` turns
    the resolved cost of capital parts into the engine's wacc_of_beta. None
    when the engine cannot solve it, never a fabricated value."""
    resolved = resolve_lab(model, lab)
    wacc_of_beta = wacc_factory(resolved["waccParts"])
    engine = run_fcff_revenue(wacc_of_beta=wacc_of_beta, **resolved["kwargs"])
    if engine is None:
        return None
    return {**resolved, "engine": engine, "waccOfBeta": wacc_of_beta, **_finish(engine, resolved)}


def lab_sensitivity(resolved: dict, *, wacc: float) -> Optional[dict]:
    """Value per share across the cost of capital (rows) and high growth
    (columns), on the axes the model's own grid uses. Stable growth stays where
    the lab put it. None for a stable perpetuity, which has no high growth."""
    kw = resolved["kwargs"]
    if kw["n_high"] + kw["n_transition"] == 0:
        return None
    wacc_axis = [round(wacc + d, 4) for d in (-0.015, -0.0075, 0.0, 0.0075, 0.015)]
    growth_axis = [round(kw["g_high"] + d, 4) for d in (-0.03, -0.015, 0.0, 0.015, 0.03)]
    matrix: list[list[Optional[float]]] = []
    for w in wacc_axis:
        cells: list[Optional[float]] = []
        for g in growth_axis:
            out = run_fcff_revenue(**{**kw, "g_high": g}, wacc_of_beta=lambda b, _w=w: _w)
            cells.append(None if out is None else _finish(out, resolved)["valuePerShare"])
        matrix.append(cells)
    return {"waccAxis": wacc_axis, "growthAxis": growth_axis, "matrix": matrix}
