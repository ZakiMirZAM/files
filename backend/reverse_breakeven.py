"""Breakeven reverse DCF: what each driver must be for the value to equal the price.

The forward model asks what the company is worth on its numbers. This asks, one
driver at a time and holding the others at the model's numbers, what revenue
growth, target margin, return on capital after growth ends, or sales to capital
today's price needs; then prices two grids of pairs, so a reader can see which
combinations clear the price.

Method (citations stay in code, never in user-facing copy):
  * Narrative and Numbers Ch.10, Table 10.2: the breakeven grid of value per
    share across revenue growth and target margin, read against the price.
  * Investment Valuation Ch.12: growth adds value only while the return on new
    capital beats its cost, so when the stable return is below the cost of
    capital no growth reaches a price above the value, and the return itself is
    the driver the price is betting on.

Every trial runs the story engine path (valuation.story.resolve_story on an
all-null story, which is the model's 3-stage variant, then
engines.run_fcff_revenue) with the page's own cost of capital. Pure apart from
build_reverse_breakeven reading the forecast, the latest row and the story
context; never mutates any of them.
"""
from __future__ import annotations

import statistics
from typing import Callable, Optional

from story_dcf import _finite, _not_applicable, model_inputs, wacc_of_beta_for
from valuation.engines import run_fcff_revenue
from valuation.story import StoryInputs, _revenue_after_path, resolve_story, stable_growth

_NO_PRICE = "No current price is available, so there is nothing for the valuation to solve against."
_UNSOLVABLE = ("The model's own numbers do not produce a solvable valuation, so there is no "
               "breakeven to find.")

_SCAN_POINTS = 41        # grid points per range before bisecting each sign change
_BISECT_STEPS = 60

GROWTH_RANGE = (-0.10, 0.60)
MARGIN_RANGE = (0.0, 0.80)
ROIC_HIGH = 1.00
S2C_RANGE = (0.2, 20.0)


Kwargs = dict
Valuer = Callable[[Kwargs], Optional[float]]
Runner = Callable[[Kwargs], Optional[dict]]


# ── Setting one driver on the engine kwargs (always a new dict) ────────────

def with_growth(kw: Kwargs, g: float, rf: float) -> Kwargs:
    """Years 1-5 growth; stable growth follows it, as the forward model does."""
    return {**kw, "g_high": g, "g_stable": stable_growth(g, rf)}


def with_margin(kw: Kwargs, m: float) -> Kwargs:
    return {**kw, "margin_tgt": m}


def with_stable_roic(kw: Kwargs, r: float) -> Kwargs:
    return {**kw, "roic_stable": r}


def with_sales_to_capital(kw: Kwargs, s: float) -> Kwargs:
    # A sales-to-capital number switches the reinvestment bridge, exactly as a
    # story input does in resolve_story.
    return {**kw, "reinvest_method": "salesToCapital", "sales_to_capital": s}


def effective_stable_roic(kw: Kwargs) -> Optional[float]:
    """The terminal return the engine actually uses: roic_stable, else the
    high-growth return it fades to (engines.run_fcff_revenue)."""
    return kw.get("roic_stable") or kw.get("roic_high")


def engine_runner(wacc_of_beta: Callable) -> Runner:
    """The full engine output for a set of kwargs (None when it cannot solve)."""
    return lambda kw: run_fcff_revenue(wacc_of_beta=wacc_of_beta, **kw)


def valuer_of(run: Runner) -> Valuer:
    def value(kw: Kwargs) -> Optional[float]:
        out = run(kw)
        return None if out is None else out["intrinsicPerShare"]
    return value


def engine_valuer(wacc_of_beta: Callable) -> Valuer:
    return valuer_of(engine_runner(wacc_of_beta))


# ── Solver ───────────────────────────────────────────────────────────────────

def solve_breakeven(value_at: Callable[[float], Optional[float]], price: float,
                    lo: float, hi: float, near: Optional[float] = None) -> dict:
    """The driver value in [lo, hi] at which value_at equals the price.

    value_at need not be monotonic (growth destroys value when the return is below
    the cost of capital), so the range is scanned, every sign change is bisected,
    and the root nearest `near` (the model's number) is reported. With no crossing,
    "above_range" means the price is above every value the range produces and
    "below_range" that it is below every one; status is None when nothing in the
    range could be valued at all. Unsolved, bestValue is the scanned value nearest
    the price (the highest when above_range, the lowest when below_range) and
    bestAt the driver value that gives it; both are None otherwise."""
    points = []
    for i in range(_SCAN_POINTS):
        x = lo + (hi - lo) * i / (_SCAN_POINTS - 1)
        v = value_at(x)
        if v is not None:
            points.append((x, v - price))
    base = {"implied": None, "low": round(lo, 4), "high": round(hi, 4),
            "bestValue": None, "bestAt": None}
    if not points:
        return {**base, "status": None}

    roots = [x for x, f in points if f == 0.0]
    for (xa, fa), (xb, fb) in zip(points, points[1:]):
        if fa * fb >= 0:
            continue
        a, f_a, b = xa, fa, xb
        for _ in range(_BISECT_STEPS):
            mid = (a + b) / 2.0
            v = value_at(mid)
            if v is None:
                break
            if (v - price > 0) == (f_a > 0):
                a, f_a = mid, v - price
            else:
                b = mid
        roots.append((a + b) / 2.0)
    if roots:
        anchor = near if near is not None else (lo + hi) / 2.0
        return {**base, "implied": round(min(roots, key=lambda r: abs(r - anchor)), 4),
                "status": "solved"}
    above = all(f < 0 for _, f in points)
    best_x, best_f = (max if above else min)(points, key=lambda p: p[1])
    return {**base, "status": "above_range" if above else "below_range",
            "bestValue": round(best_f + price, 2), "bestAt": round(best_x, 4)}


def _driver_specs(kw: Kwargs, rf: float) -> dict:
    """Driver -> (set it on the kwargs, search low, search high, model's number)."""
    return {
        "revenueGrowth": (lambda x: with_growth(kw, x, rf), *GROWTH_RANGE, kw["g_high"]),
        "targetMargin": (lambda x: with_margin(kw, x), *MARGIN_RANGE, kw["margin_tgt"]),
        "stableRoic": (lambda x: with_stable_roic(kw, x), kw["g_stable"] + 0.001, ROIC_HIGH,
                       effective_stable_roic(kw)),
        "salesToCapital": (lambda x: with_sales_to_capital(kw, x), *S2C_RANGE,
                           kw.get("sales_to_capital")),
    }


def solve_drivers(kw: Kwargs, value: Valuer, price: float, rf: float) -> dict:
    """Implied value of each of the four drivers, the others at the model's numbers."""
    out = {}
    for name, (set_driver, lo, hi, model) in _driver_specs(kw, rf).items():
        out[name] = {"model": model,
                     **solve_breakeven(lambda x, _s=set_driver: value(_s(x)), price, lo, hi, model)}
    return out


# ── Grids ────────────────────────────────────────────────────────────────────

_GRID_POINTS = 7
_PAST_IMPLIED = 0.25     # the axis runs this share of its span beyond the implied number
_MIN_SPAN = 0.02         # so a model already at its breakeven still gets a readable axis


def grid_axis(name: str, kw: Kwargs, value: Valuer, rf: float, solved: dict,
              probe: Optional[Valuer] = None) -> tuple[list, int]:
    """Seven ascending points from the model's number towards the price: past the
    implied number when the driver solves, else out to the search limit on the
    side where value moves towards the price. `probe` values each limit (default:
    the other drivers at the model's numbers; a grid probes with its other axis
    at its far end, since growth only pays where returns are high enough).
    Returns (axis, index of the model's number)."""
    probe = probe or value
    set_driver, lo, hi, model = _driver_specs(kw, rf)[name]
    start = model if model is not None else lo
    if solved["status"] == "solved":
        end = solved["implied"]
        end += (end - start) * _PAST_IMPLIED if end != start else _MIN_SPAN
        end = min(max(end, lo), hi)
    else:
        v_lo, v_hi = probe(set_driver(lo)), probe(set_driver(hi))
        if v_lo is None or v_hi is None:
            end = hi if v_lo is None else lo
        elif solved["status"] == "below_range":
            end = lo if v_lo < v_hi else hi       # the price needs less value
        else:
            end = hi if v_hi >= v_lo else lo      # the price needs more value
    if abs(end - start) < _MIN_SPAN:
        end = start + (_MIN_SPAN if end >= start else -_MIN_SPAN)
    step = (end - start) / (_GRID_POINTS - 1)
    axis = [start + step * i for i in range(_GRID_POINTS)]
    # The model's own number stays exact, so its cell equals the model's value.
    return (axis, 0) if step > 0 else (axis[::-1], _GRID_POINTS - 1)


def breakeven_grid(kw: Kwargs, value: Valuer, price: float, rf: float,
                   col_driver: str, drivers: dict) -> dict:
    """Value per share across revenue growth (rows) and one other driver (cols),
    each axis running from the model's number towards the price; each cell
    flagged against the price."""
    set_col = with_margin if col_driver == "targetMargin" else with_stable_roic
    cols, col_model = grid_axis(col_driver, kw, value, rf, drivers[col_driver])
    col_far = cols[-1] if col_model == 0 else cols[0]
    rows, row_model = grid_axis("revenueGrowth", kw, value, rf, drivers["revenueGrowth"],
                                probe=lambda k: value(set_col(k, col_far)))
    cells = []
    for g in rows:
        row_kw = with_growth(kw, g, rf)
        line = []
        for j, c in enumerate(cols):
            # A stable return must beat stable growth (Investment Valuation Ch.12),
            # except the model's own return: its column shows what the model values.
            ok = not (col_driver == "stableRoic" and c <= row_kw["g_stable"] and j != col_model)
            v = value(set_col(row_kw, c)) if ok else None
            line.append({"value": v, "atOrAbovePrice": v is not None and v >= price})
        cells.append(line)
    return {"rowDriver": "revenueGrowth", "colDriver": col_driver,
            "rowAxis": rows, "colAxis": cols,
            "rowModelIndex": row_model, "colModelIndex": col_model,
            "cells": cells,
            "reachesPrice": any(c["atOrAbovePrice"] for line in cells for c in line)}


# ── The valuation behind a number ───────────────────────────────────────────

_ROW_FIELDS = ("year", "revenue", "operatingMargin", "ebitAfterTax", "reinvestment",
               "fcff", "discountFactor", "pvFcff")


def valuation_breakdown(out: Optional[dict], kw: Kwargs, bridge: dict,
                        price: float) -> Optional[dict]:
    """The engine run laid out as the reader checks it: the ten projection rows,
    the terminal value with its inputs, and the bridge from enterprise value to
    value per share. Presentation only: every figure is the engine's own or a
    product of two of them. None when the engine did not solve or has no
    explicit years."""
    if out is None or not out["rows"]:
        return None
    rows = out["rows"]
    g, wacc = kw["g_stable"], out["waccStable"]
    ebit11 = rows[-1]["ebitAfterTax"] * (1.0 + g)
    rr = out["reinvestmentStable"]
    if rr is None and ebit11:
        # The engine's no-return convention reinvests via sales to capital instead.
        rr = 1.0 - out["fcffTerminal"] / ebit11
    value = out["intrinsicPerShare"]
    return {
        "rows": [{k: r[k] for k in _ROW_FIELDS} for r in rows],
        "stableGrowth": round(g, 4),
        "stableReturn": effective_stable_roic(kw) or rows[-1]["roic"],
        "costOfCapital": wacc,
        "terminal": {
            "ebitAfterTaxNext": round(ebit11, 2),
            "reinvestmentRate": None if rr is None else round(rr, 4),
            "fcffNext": out["fcffTerminal"],
            "waccMinusGrowth": round(wacc - g, 4),
            "value": out["terminalValue"],
        },
        "pvTerminal": out["pvTerminal"],
        "pvExplicit": out["pvExplicit"],
        "enterpriseValue": out["firmValue"],
        **bridge,
        "equityValue": out["equityValue"],
        "dilutedShares": kw["shares"],
        "valuePerShare": value,
        "gapToPrice": round(value - price, 2),
    }


def driver_run_value(name: str, kw: Kwargs, value: Valuer, rf: float,
                     solved: dict) -> Optional[float]:
    """The driver value the breakdown runs at: the implied one when it solved,
    else whichever end of the search range comes nearest the price."""
    if solved["status"] == "solved":
        return solved["implied"]
    if solved["status"] is None:
        return None
    set_driver, lo, hi, _ = _driver_specs(kw, rf)[name]
    ends = [(x, value(set_driver(x))) for x in (lo, hi)]
    ends = [(x, v) for x, v in ends if v is not None]
    if not ends:
        return None
    pick = max if solved["status"] == "above_range" else min
    return pick(ends, key=lambda e: e[1])[0]


def driver_valuations(kw: Kwargs, run: Runner, price: float, rf: float, drivers: dict,
                      bridge: dict) -> dict:
    """Driver -> {"at": the driver value used, "valuation": its breakdown}."""
    value = valuer_of(run)
    specs = _driver_specs(kw, rf)
    out = {}
    for name, solved in drivers.items():
        x = driver_run_value(name, kw, value, rf, solved)
        if x is None:
            out[name] = {"at": None, "valuation": None}
            continue
        run_kw = specs[name][0](x)
        out[name] = {"at": x, "valuation": valuation_breakdown(run(run_kw), run_kw, bridge, price)}
    return out


# ── Years of excess growth the price needs ─────────────────────────────────

_YEARS_SOURCE = ("Each point holds every other driver at the model's numbers, sets the return on "
                 "new capital after the growth years equal to the cost of capital, and values the "
                 "company with that many years of growth.")


_SOLVED = "The value reaches the price after this many years of growth with excess returns."


def _growth_year_return(kw: Kwargs) -> Optional[float]:
    """The return new capital earns in the growth years: the high-growth return on
    the earnings bridge; sales to capital x target margin x (1 - tax) on the
    sales-to-capital bridge (revenue added per unit of capital, times the profit
    each unit of revenue keeps)."""
    if kw.get("reinvest_method") == "salesToCapital":
        s2c, margin, tax = kw.get("sales_to_capital"), kw.get("margin_tgt"), kw.get("tax")
        if None in (s2c, margin, tax):
            return None
        return s2c * margin * (1.0 - tax)
    return kw.get("roic_high")


def implied_growth_years(kw: Kwargs, run: Runner, target: float, *, wacc_stable: float,
                         max_years: int = 30) -> dict:
    """How many years of growth with excess returns the target (the price) needs.

    Every driver in kw is held. The return on new capital after the growth years
    is set equal to the stable cost of capital (roic_stable = wacc_stable), so the
    end value assumes no further value creation; then n_high runs 0, 1, ...,
    max_years (kw's n_transition is kept, default 0) and each n is valued with
    run. The first crossing of the target is read by straight-line interpolation
    between whole years.

    Consistency at n = 0: with n_transition = 0 the engine values a 1-stage
    perpetuity, whose stable beta keeps the firm's own beta clamped to 0.8-1.2
    (stages.stable_beta), while every run with explicit years arrives at a stable
    beta of 1.0. To keep the cost of capital the same along the whole curve, the
    n = 0 point runs with beta_high = 1.0 (beta is used for nothing else there).
    The perpetuity values today's margin; with explicit years the engine fades
    the margin to the target by the last year, which the curve keeps as the
    engine does it. Pass wacc_stable = the engine's stable cost of capital at
    beta 1.0 (run(...)["waccStable"]), or the end return is not exactly at cost.

    Returns {"status", "reason", "impliedYears", "target", "costOfCapital",
    "growthYearReturn", "nTransition", "maxYears", "curve", "source"}; curve is
    [{"years": n, "valuePerShare": v or None}]. Status: "solved" (impliedYears to
    one decimal), "above_range" (the value at 0 years already exceeds the target),
    "no_excess_return" (the growth-year return is at or below the cost of capital,
    or value does not rise with years), "below_range" (still short at max_years),
    "no_target" (no positive target), "no_value" (no year could be valued).
    above_range is checked before no_excess_return: a price met with no growth
    years is a fact whatever the return. kw is never mutated."""
    n_tr = int(kw.get("n_transition") or 0)
    ret = _growth_year_return(kw)
    base = {**kw, "roic_stable": wacc_stable, "n_transition": n_tr}
    curve = []
    for n in range(max_years + 1):
        k = {**base, "n_high": n}
        if n + n_tr == 0:
            k["beta_high"] = 1.0
        out = run(k)
        curve.append({"years": n, "valuePerShare": None if out is None else out["intrinsicPerShare"]})

    result = {"status": None, "reason": None, "impliedYears": None,
              "target": target, "costOfCapital": wacc_stable, "growthYearReturn": ret,
              "nTransition": n_tr, "maxYears": max_years, "curve": curve, "source": _YEARS_SOURCE}

    def done(status: str, reason: str, years: Optional[float] = None) -> dict:
        return {**result, "status": status, "reason": reason, "impliedYears": years}

    if not _finite(target) or target <= 0:
        return done("no_target", "No positive price is given, so there is no target to reach.")
    pts = [(c["years"], c["valuePerShare"]) for c in curve if _finite(c["valuePerShare"])]
    if not pts:
        return done("no_value", "No number of growth years gives a value with these inputs.")
    v0 = curve[0]["valuePerShare"]
    if _finite(v0) and v0 > target:
        return done("above_range", "The value with no years of excess growth is already above "
                                   "the price.")
    if ret is not None and ret <= wacc_stable:
        return done("no_excess_return", "The return on capital in the growth years is at or below "
                                        "the cost of capital, so more years of growth add no value.")
    if pts[0][1] == target:
        return done("solved", _SOLVED,
                    round(float(pts[0][0]), 1))
    for (na, va), (nb, vb) in zip(pts, pts[1:]):
        if nb == na + 1 and va < target <= vb:
            years = na + (target - va) / (vb - va)
            return done("solved", _SOLVED,
                        round(years, 1))
    if pts[-1][1] <= pts[0][1]:
        return done("no_excess_return", "Value does not rise as the growth years are added, so "
                                        "no number of years reaches the price.")
    return done("below_range", f"Even {max_years} years of growth leave the value below the price.")


# ── The block ────────────────────────────────────────────────────────────────

def _five_year_median_growth(history: list) -> Optional[float]:
    vals = [h["revenueGrowth"] for h in history if _finite(h.get("revenueGrowth"))][-5:]
    return statistics.median(vals) if len(vals) == 5 else None


def _peer(ranges: dict, key: str, stat: str) -> Optional[float]:
    return (ranges.get(key) or {}).get(stat)


def reverse_breakeven(kw: Kwargs, value: Valuer, price: float, rf: float) -> Optional[dict]:
    """Pure core: drivers, grids and the implied year-10 revenue, or None when the
    model's own numbers do not value."""
    base = value(kw)
    if base is None:
        return None
    drivers = solve_drivers(kw, value, price, rf)
    g = drivers["revenueGrowth"]
    return {
        "valueAtModel": base,
        "stableGrowth": round(kw["g_stable"], 4),
        "drivers": drivers,
        "grids": {"growthMargin": breakeven_grid(kw, value, price, rf, "targetMargin", drivers),
                  "growthRoic": breakeven_grid(kw, value, price, rf, "stableRoic", drivers)},
        # The revenue path is the one the engine runs (3 stages: 5 high + 5 fading).
        "impliedRevenueYear10": (_revenue_after_path(kw["base_revenue"], g["implied"], rf, 3)
                                 if g["status"] == "solved" else None),
    }


# Driver -> (story-context history field, firm basis, industry range key).
_FIRM = {"revenueGrowth": (None, "fiveYearMedian", "revenueGrowth"),
         "targetMargin": (None, "fiveYearMedian", "operatingMargin"),
         "stableRoic": ("roic", "latest", "roic"),
         "salesToCapital": ("salesToCapital", "latest", "salesToCapital")}


def build_reverse_breakeven(forecast: dict | None, latest, ctx: dict | None) -> dict:
    """The route's block: the core priced on the page's forecast, plus the firm's
    and its peers' figures beside each driver. {"applicable": False, "reason"}
    when there is no valuation or no comparable price."""
    if not forecast or forecast.get("applicable") is False:
        return _not_applicable(forecast)
    comparison = forecast.get("priceComparison") or {}
    if comparison.get("applicable") is False:
        return {"applicable": False, "reason": comparison.get("reason") or _NO_PRICE}
    price = forecast.get("currentPrice")
    if not _finite(price) or price <= 0:
        return {"applicable": False, "reason": _NO_PRICE}

    model = model_inputs(forecast)
    kw = resolve_story(model, StoryInputs())["kwargs"]
    run = engine_runner(wacc_of_beta_for(forecast, latest))
    core = reverse_breakeven(kw, valuer_of(run), price, model.rf)
    if core is None:
        return {"applicable": False, "reason": _UNSOLVABLE}
    # Same figures model_inputs folds into equity_adjust, so the bridge sums.
    bridge = {k: forecast.get(k) or 0.0 for k in ("cash", "grossDebt", "minorityInterest")}
    runs = driver_valuations(kw, run, price, model.rf, core["drivers"], bridge)

    ctx = ctx if ctx and ctx.get("applicable") is not False else {}
    history = ctx.get("history") or []
    latest_h = history[-1] if history else {}
    industry = ctx.get("industry") or {}
    ranges = industry.get("ranges") or {}
    firm_five_year = {"revenueGrowth": _five_year_median_growth(history),
                      "targetMargin": ctx.get("fiveYearMedianMargin")}
    drivers = []
    for name, solved in core["drivers"].items():
        field, basis, range_key = _FIRM[name]
        drivers.append({
            "driver": name, **solved,
            "valuationAt": runs[name]["at"],
            "valuation": runs[name]["valuation"],
            "firm": firm_five_year[name] if field is None else latest_h.get(field),
            "firmBasis": basis,
            "peerMedian": _peer(ranges, range_key, "median"),
            "peerTopDecile": _peer(ranges, range_key, "p90"),
        })

    wacc = forecast["assumptions"].get("wacc")
    revenue10 = core["impliedRevenueYear10"]
    peer_total = industry.get("totalRevenue")
    roic = core["drivers"]["stableRoic"]
    return {
        "applicable": True,
        "priceUsed": price,
        "valueAtModel": core["valueAtModel"],
        "modelValuation": valuation_breakdown(run(kw), kw, bridge, price),
        "wacc": wacc,
        "stableGrowth": core["stableGrowth"],
        "drivers": drivers,
        "grids": core["grids"],
        "plausibility": {
            "impliedRevenueYear10": revenue10,
            "peerTotalRevenue": peer_total,
            # Both in the company's reporting currency (story_dcf.market_position).
            "impliedShareOfPeerRevenue": (revenue10 / peer_total
                                          if revenue10 is not None and _finite(peer_total)
                                          and peer_total > 0 else None),
            "impliedStableRoic": roic["implied"] if roic["status"] == "solved" else None,
            "currentRoic": latest_h.get("roic"),
            "wacc": wacc,
        },
    }
