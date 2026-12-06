"""Pure equity-side arithmetic for financial firms (Damodaran, Investment
Valuation, Ch.21 "Valuing Financial Service Firms").

Two models, each a plain function of explicit numbers so a reader's own inputs
can be run through exactly the arithmetic the site uses:

* ``run_excess_return``: the excess-return (residual income) model.
      excess returnₜ = (ROE − ke) × opening book value per shareₜ
      value = BVPS₀ + Σ PV(excess return) + PV(terminal)
      terminal = last excess return × (1 + g) / (ke − g)
  plus the single-stage justified P/B = (ROE − g)/(ke − g).
* ``run_fcfe_regulatory``: FCFE with reinvestment redefined as the equity a
  bank must keep to grow its capital base.
      EPSₜ = ROE × BVPSₜ₋₁ ; equity keptₜ = gₜ × BVPSₜ₋₁
      FCFEₜ = (ROE − gₜ) × BVPSₜ₋₁ ; terminal = FCFE × (1 + g) / (ke − g)

No database, no environment variable, no row access. Every input is a
parameter. A model that cannot be solved returns None (inputs unusable) or a
None terminal value (ke <= terminal growth), never a made-up number. Each
result carries the display fields (rounded exactly as
``individualanalysis._residual_income`` / ``_fcfe_regulatory_capital`` round
them) and a ``raw`` block of the unrounded values the caller needs for any
further arithmetic (margin of safety).

The callers in individualanalysis keep everything else: reading rows, the
payout and growth choice, the applicability checks and the payload keys.
"""
from __future__ import annotations

from typing import Optional, Sequence

__all__ = ["fade_growth", "run_excess_return", "run_fcfe_regulatory"]


def fade_growth(g_start: float, g_end: float, horizon: int) -> list[float]:
    """Linear glide path from g_start (year 1) to g_end (terminal), one rate per
    explicit year. Same arithmetic as ``individualanalysis._fade_growth``."""
    if horizon <= 1:
        return [g_end]
    step = (g_end - g_start) / (horizon - 1)
    return [g_start + step * i for i in range(horizon)]


def _r(x: Optional[float], nd: int) -> Optional[float]:
    return round(x, nd) if x is not None else None


def run_excess_return(
    *,
    bvps0: Optional[float],
    roe: Optional[float],
    ke: Optional[float],
    g_term: float,
    bv_growth_path: Optional[Sequence[float]] = None,
    g_bv: Optional[float] = None,
    horizon: Optional[int] = None,
    fade: bool = True,
) -> Optional[dict]:
    """Excess-return (residual income) value per share.

    Book-value growth path: pass ``bv_growth_path`` (one rate per year), or
    pass ``g_bv`` + ``horizon`` and it is built here (``fade=True`` glides
    linearly from g_bv to g_term, ``fade=False`` holds g_bv flat). ``horizon``
    defaults to the path length. Returns None when book value is not positive,
    ROE or ke is missing, the horizon is below one year or no path can be
    built."""
    if bvps0 is None or bvps0 <= 0 or roe is None or ke is None:
        return None
    if bv_growth_path is None:
        if g_bv is None or horizon is None:
            return None
        bv_growth_path = fade_growth(g_bv, g_term, horizon) if fade else [g_bv] * horizon
    path = list(bv_growth_path)
    if horizon is None:
        horizon = len(path)
    if horizon < 1 or len(path) < horizon:
        return None

    # Single-stage justified P/B = (ROE − g)/(Ke − g)  (Gordon-equivalent).
    justified_pb = ((roe - g_term) / (ke - g_term)) if (ke > g_term) else None
    fair_value_single = (justified_pb * bvps0) if justified_pb is not None else None

    rows_proj: list[dict] = []
    bv = bvps0
    pv_ri = 0.0
    last_ri = 0.0
    for t in range(1, horizon + 1):
        ri = (roe - ke) * bv          # excess return per share on opening book
        pv = ri / (1.0 + ke) ** t
        pv_ri += pv
        rows_proj.append({
            "year": t,
            "bvpsBegin": round(bv, 2),
            "roe": round(roe, 4),
            "equityCharge": round(ke * bv, 2),
            "residualIncome": round(ri, 2),
            "pv": round(pv, 2),
        })
        last_ri = ri
        bv = bv * (1.0 + path[t - 1])

    terminal_value = None
    pv_terminal = 0.0
    if ke > g_term:
        terminal_ri = last_ri * (1.0 + g_term)
        terminal_value = terminal_ri / (ke - g_term)
        pv_terminal = terminal_value / (1.0 + ke) ** horizon

    intrinsic = bvps0 + pv_ri + pv_terminal
    return {
        "horizonYears": horizon,
        "rows": rows_proj,
        "pvExcess": round(pv_ri, 2),
        "terminalValue": _r(terminal_value, 2),
        "pvTerminal": round(pv_terminal, 2),
        "intrinsicPerShare": round(intrinsic, 2),
        "justifiedPB": _r(justified_pb, 2),
        "fairValueSingleStage": _r(fair_value_single, 2),
        "raw": {
            "pvExcess": pv_ri,
            "terminalValue": terminal_value,
            "pvTerminal": pv_terminal,
            "intrinsic": intrinsic,
            "justifiedPB": justified_pb,
            "fairValueSingleStage": fair_value_single,
        },
    }


def run_fcfe_regulatory(
    *,
    bvps0: Optional[float],
    roe: Optional[float],
    ke: Optional[float],
    g_term: float,
    growth_path: Optional[Sequence[float]] = None,
    g_start: Optional[float] = None,
    horizon: Optional[int] = None,
) -> Optional[dict]:
    """FCFE per share with regulatory-capital reinvestment.

    Growth path: pass ``growth_path`` (one rate per year), or ``g_start`` +
    ``horizon`` to fade linearly from g_start to g_term. The terminal value is
    discounted ``horizon`` years (default: the path length). Returns None when
    book value or ROE is not positive, ke is missing, the horizon is below one
    year or no path can be built."""
    if bvps0 is None or bvps0 <= 0 or roe is None or roe <= 0 or ke is None:
        return None
    if growth_path is None:
        if g_start is None or horizon is None:
            return None
        growth_path = fade_growth(g_start, g_term, horizon)
    path = list(growth_path)
    if horizon is None:
        horizon = len(path)
    if horizon < 1 or not path:
        return None

    rows_proj: list[dict] = []
    bv = bvps0
    pv_fcfe = 0.0
    last_fcfe = 0.0
    for t, g in enumerate(path, start=1):
        eps = roe * bv                       # clean-surplus EPS on opening book
        reinvest = g * bv                    # equity retained to grow the capital base
        fcfe = eps - reinvest                # = (ROE − g) × BVPS, the potential dividend
        pv = fcfe / (1.0 + ke) ** t
        pv_fcfe += pv
        last_fcfe = fcfe
        rows_proj.append({
            "year": t,
            "growth": round(g, 4),
            "bvpsBegin": round(bv, 2),
            "eps": round(eps, 2),
            "equityReinvested": round(reinvest, 2),
            "fcfe": round(fcfe, 2),
            "pv": round(pv, 2),
        })
        bv = bv + reinvest

    terminal_value = pv_terminal = None
    if ke > g_term:
        terminal_fcfe = last_fcfe * (1.0 + g_term)
        terminal_value = terminal_fcfe / (ke - g_term)
        pv_terminal = terminal_value / (1.0 + ke) ** horizon

    intrinsic = pv_fcfe + (pv_terminal or 0.0)
    return {
        "horizonYears": horizon,
        "rows": rows_proj,
        "pvFcfe": round(pv_fcfe, 2),
        "terminalValue": _r(terminal_value, 2),
        "pvTerminal": _r(pv_terminal, 2),
        "intrinsicPerShare": round(intrinsic, 2),
        "raw": {
            "pvFcfe": pv_fcfe,
            "terminalValue": terminal_value,
            "pvTerminal": pv_terminal,
            "intrinsic": intrinsic,
        },
    }
