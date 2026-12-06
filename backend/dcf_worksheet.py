"""Practice worksheet: a guided grid where a learner builds a valuation by hand.

The page shows the company's raw statement lines, then a template with fixed
rows (one template per valuation method). The learner types a number or a
formula in each cell; the browser evaluates the formula (sheetFormula.ts) and
sends NUMBERS. This module marks each cell right or wrong.

The answer key is computed by the site's own pure engines from the learner's
OWN assumption cells, so the check is on the method, not on the assumptions:

  * fcff_growth_return     valuation.engines.run_fcff_revenue (earnings method)
  * fcff_sales_to_capital  valuation.engines.run_fcff_revenue (sales to capital)
  * dividend               valuation.engines.run_ddm (two stages)
  * excess_return          valuation.equity_engines.run_excess_return (flat book growth)

No second valuation engine. The small per-cell step formulas in _STEPS are
used only to say whether a wrong cell FOLLOWS from an earlier wrong cell (the
learner's arithmetic was right on a wrong input); they never produce the
expected value, and a test proves they reproduce the engine's key exactly.

Two flat rates. A learner's sheet uses one cost of capital for the forecast
years and one for the stable period. The engine asks for the rate as a
function of beta: the forecast years call it with the forecast-years beta and
the stable period with stable_beta(beta, from_high_growth=True), which is 1.0.
Passing beta_high=None makes the forecast years call wacc_of_beta(None) and
the stable period wacc_of_beta(1.0), so ``lambda b: high if b is None else
stable`` expresses the two flat rates exactly (no transition years are used,
so no beta in between is ever asked for).

Pure apart from the statement helpers it borrows from individualanalysis; no
database, no network. Never mutates the payload it is given.
"""
from __future__ import annotations

import math
from typing import Any, Callable, Mapping, Optional, Sequence

import individualanalysis as ia
from valuation.engines import run_ddm, run_fcff_revenue
from valuation.equity_engines import run_excess_return
from valuation.stages import stable_return as _stable_return

__all__ = [
    "TEMPLATE_IDS", "TEMPLATES", "MIN_YEARS", "MAX_YEARS", "MAX_CELLS",
    "REL_TOLERANCE", "ABS_FLOORS", "STABLE_REINVESTMENT_MAX",
    "statement_lines", "cell_keys", "answer_key", "check_cells", "reveal_cell",
    "worksheet_payload",
]

MIN_YEARS, MAX_YEARS = 1, 15
MAX_STATEMENT_YEARS = 30
MAX_CELLS = 400
# A cell is right when it is within max(0.5% of the expected value, a floor
# for its unit). Percent cells are decimals (3.87% is 0.0387). The per-share
# floor is two cents because the equity engines show their rows rounded to the
# cent, and a learner who rounds to the cent along the way must still pass.
REL_TOLERANCE = 0.005
ABS_FLOORS: dict[str, float] = {
    "money": 0.5, "percent": 0.0005, "perShare": 0.02, "factor": 0.0005,
    "ratio": 0.005, "count": 0.5, "years": 0.0,
}
# The engine's own last line of defence: a stable period cannot put back 90%
# or more of its profit forever (run_fcff_revenue, valuation/lab.py).
STABLE_REINVESTMENT_MAX = 0.90

M = "−"   # the minus sign shown to the reader


# ── statement lines ──────────────────────────────────────────────────────────

# (key, label, columns tried in order). The first column that has a number for
# that year is used, the same order the site's own helpers read them.
_STATEMENT_SECTIONS: tuple[tuple[str, str, tuple[tuple[str, str, tuple[str, ...]], ...]], ...] = (
    ("income", "Income statement", (
        ("revenue", "Revenue", ("Revenue",)),
        ("operatingIncome", "Operating income", ("Operating Income",)),
        ("interestExpense", "Interest expense", ("Interest Expense",)),
        ("incomeBeforeTax", "Income before tax", ("Income Before Tax",)),
        ("incomeTaxExpense", "Income tax expense", ("Income Tax Expense",)),
        ("netIncome", "Net income", ("Net Income",)),
        ("researchAndDevelopment", "Research and development", ("Research And Development Expenses",)),
    )),
    ("balance", "Balance sheet", (
        ("cashAndEquivalents", "Cash and cash equivalents", ("Cash And Cash Equivalents",)),
        ("cashAndShortTermInvestments", "Cash and short-term investments",
         ("Cash And Short Term Investments",)),
        ("totalDebt", "Total debt", ("Total Debt",)),
        ("totalEquity", "Total stockholders equity", ("Total Stockholders Equity",)),
        ("minorityInterest", "Minority interest", ("Minority Interest",)),
    )),
    ("cashFlow", "Cash flow", (
        ("depreciationAndAmortization", "Depreciation and amortization",
         ("Depreciation and Amortization Cashflow", "Depreciation And Amortization")),
        ("capitalExpenditure", "Capital expenditure (cash spent is negative)", ("Capital Expenditure",)),
        ("changeInWorkingCapital", "Change in working capital (cash freed is positive)",
         ("Change In Working Capital",)),
        ("dividendsPaid", "Dividends paid (cash paid is negative)", ("Dividends Paid",)),
        ("shareRepurchases", "Share repurchases (cash paid is negative)", ("Common Stock Repurchased",)),
    )),
    ("perShare", "Shares and market", (
        ("dilutedShares", "Diluted shares", ("Weighted Average Shs Out Dil",)),
        ("bookValuePerShare", "Book value per share", ("Book Value Per Share",)),
        ("marketCap", "Market capitalization", ("Market Cap",)),
    )),
)

_DERIVED_FORMULAS = {
    "effectiveTaxRate": ("Effective tax rate",
                         f"income tax expense / income before tax; 21% when that ratio is missing, "
                         f"below 0 or above 60%", "percent"),
    "afterTaxOperatingIncome": ("After-tax operating income",
                                f"operating income x (1 {M} effective tax rate)", "money"),
    "investedCapital": ("Invested capital",
                        f"total stockholders equity + total debt {M} cash and short-term investments "
                        f"(cash and cash equivalents when that line is missing); equity + debt when "
                        f"the cash is larger", "money"),
    "returnOnCapital": ("Return on capital",
                        "after-tax operating income / invested capital (research spending is not "
                        "counted as capital here)", "percent"),
    "salesToCapital": ("Sales to capital",
                       f"revenue / (total stockholders equity + total debt {M} cash and cash "
                       f"equivalents); left empty when it falls outside 0.2 to 20", "ratio"),
}


def _finite(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _num(x: Any) -> Optional[float]:
    return float(x) if _finite(x) else None


def _year(row: Any) -> int:
    return int(row["Calendar Year"])


def statement_lines(rows: Sequence[Any], years: int = 10) -> dict:
    """The raw statement lines a DCF needs for the last ``years`` fiscal years,
    ascending, plus the derived inputs (the answer key for the first part of
    the worksheet) computed with the site's own helpers. A column that is
    absent gives a line of None values, never an error."""
    years = max(1, min(int(years), MAX_STATEMENT_YEARS))
    ordered = sorted(rows, key=_year)
    start = max(0, len(ordered) - years)
    window = list(range(start, len(ordered)))
    out_years = [_year(ordered[i]) for i in window]

    def line_values(columns: tuple[str, ...]) -> list[Optional[float]]:
        vals: list[Optional[float]] = []
        for i in window:
            v = None
            for col in columns:
                v = _num(ia._row_val(ordered[i], col))
                if v is not None:
                    break
            vals.append(v)
        return vals

    sections = []
    for skey, title, lines in _STATEMENT_SECTIONS:
        sections.append({
            "key": skey, "title": title,
            "lines": [{"key": k, "label": label, "source": list(cols), "values": line_values(cols)}
                      for k, label, cols in lines],
        })

    def safe(fn: Callable[[int], Optional[float]]) -> list[Optional[float]]:
        vals = []
        for i in window:
            try:
                vals.append(_num(fn(i)))
            except Exception:  # noqa: BLE001 - a missing input is an empty cell, never an error
                vals.append(None)
        return vals

    def tax(i: int) -> Optional[float]:
        r = ordered[i]
        # The helper falls back to 21% for any year; a year with neither line
        # has no rate of its own to show.
        if ia._row_val(r, "Income Before Tax") is None and ia._row_val(r, "Income Tax Expense") is None:
            return None
        return ia._effective_tax_rate(r)

    derived_fns: dict[str, Callable[[int], Optional[float]]] = {
        "effectiveTaxRate": tax,
        "afterTaxOperatingIncome": lambda i: ia._nopat_for_row(ordered[i]),
        "investedCapital": lambda i: ia._valuation_capital(ordered[i]),
        "returnOnCapital": lambda i: ia._valuation_roic(ordered, i, None),
        "salesToCapital": lambda i: ia.sales_to_capital(ordered[i]),
    }
    sections.append({
        "key": "derived", "title": "From the statements to the inputs",
        "lines": [{"key": k, "label": label, "unit": unit, "formula": formula,
                   "values": safe(derived_fns[k])}
                  for k, (label, formula, unit) in _DERIVED_FORMULAS.items()],
    })
    return {"years": out_years, "sections": sections}


# ── templates ────────────────────────────────────────────────────────────────

def _a(key, label, unit, lo, hi, integer=False):
    return {"key": key, "label": label, "unit": unit, "min": lo, "max": hi, "integer": integer}


def _r(key, label, unit, hint, kind="perYear"):
    return {"key": key, "label": label, "kind": kind, "unit": unit, "formulaHint": hint}


_YEARS = _a("years", "Number of forecast years", "years", MIN_YEARS, MAX_YEARS, True)
_STABLE_G = _a("stableGrowth", "Stable growth after the last forecast year", "percent", -0.10, 0.10)


def _fcff_assumptions(reinvest: dict) -> list[dict]:
    return [
        _a("baseRevenue", "Revenue in the base year", "money", 1.0, 1e16),
        _a("revenueGrowth", "Revenue growth in each forecast year", "percent", -0.5, 2.0),
        _YEARS, _STABLE_G,
        _a("marginToday", "Operating margin today", "percent", -5.0, 0.99),
        _a("targetMargin", "Operating margin in the last forecast year", "percent", -1.0, 0.99),
        _a("taxRate", "Tax rate on operating income", "percent", 0.0, 0.60),
        reinvest,
        _a("stableReturn", "Return on new capital in the stable period", "percent", 0.001, 5.0),
        _a("costOfCapital", "Cost of capital in the forecast years", "percent", 0.01, 0.50),
        _a("stableCostOfCapital", "Cost of capital in the stable period", "percent", 0.01, 0.50),
        _a("cash", "Cash", "money", 0.0, 1e16),
        _a("debt", "Debt", "money", 0.0, 1e16),
        _a("minorityInterest", "Minority interest", "money", 0.0, 1e16),
        _a("shares", "Diluted shares", "count", 1.0, 1e14),
    ]


_FCFF_HEAD = [
    _r("growth", "Revenue growth", "percent", "the revenue growth assumption"),
    _r("revenue", "Revenue", "money",
       "revenue of the year before x (1 + growth); year 1 starts from the base-year revenue"),
    _r("margin", "Operating margin", "percent",
       f"margin today + (target margin {M} margin today) x (year {M} 1) / (years {M} 1); "
       f"with one forecast year it is the target margin"),
    _r("operatingIncome", "Operating income", "money", "revenue x operating margin"),
    _r("afterTaxOperatingIncome", "After-tax operating income", "money",
       f"operating income x (1 {M} tax rate)"),
]
_FCFF_TAIL = [
    _r("freeCashFlow", "Free cash flow to the firm", "money",
       f"after-tax operating income {M} reinvestment"),
    _r("discountFactor", "Discount factor", "factor",
       "discount factor of the year before x (1 + cost of capital in the forecast years); "
       "the base year is 1"),
    _r("presentValue", "Present value", "money", "free cash flow / discount factor"),
    _r("sumPresentValues", "Sum of present values", "money",
       "sum of the present values of the forecast years", "single"),
    _r("stableReinvestmentRate", "Stable reinvestment rate", "percent",
       "stable growth / return on new capital in the stable period", "single"),
    _r("firstStableCashFlow", "Free cash flow in the first stable year", "money",
       f"after-tax operating income of the last year x (1 + stable growth) x "
       f"(1 {M} stable reinvestment rate)", "single"),
    _r("terminalValue", "Terminal value", "money",
       f"free cash flow in the first stable year / (stable cost of capital {M} stable growth)",
       "single"),
    _r("pvTerminalValue", "Present value of the terminal value", "money",
       "terminal value / discount factor of the last forecast year", "single"),
    _r("businessValue", "Value of the business", "money",
       "sum of present values + present value of the terminal value", "single"),
    _r("equityValue", "Value of equity", "money",
       f"value of the business + cash {M} debt {M} minority interest", "single"),
    _r("valuePerShare", "Value per share", "perShare", "value of equity / diluted shares", "single"),
]

TEMPLATES: tuple[dict, ...] = (
    {
        "id": "fcff_growth_return",
        "name": "Free cash flow to the firm: growth and return on capital",
        "method": "fcff",
        "whenToUse": ("A profitable company, where each year's reinvestment is the growth it "
                      "must fund next year divided by the return it earns on new capital."),
        "years": 5,
        "assumptions": _fcff_assumptions(
            _a("returnOnCapital", "Return on capital in the forecast years", "percent", 0.001, 5.0)),
        "rows": _FCFF_HEAD + [
            _r("reinvestmentRate", "Reinvestment rate", "percent",
               "next year's growth / return on capital; in the last year, stable growth / "
               "return on new capital in the stable period"),
            _r("reinvestment", "Reinvestment", "money",
               "after-tax operating income x reinvestment rate"),
        ] + _FCFF_TAIL,
    },
    {
        "id": "fcff_sales_to_capital",
        "name": "Free cash flow to the firm: sales to capital",
        "method": "fcff",
        "whenToUse": ("A young or loss-making company, where reinvestment follows the revenue "
                      "it adds because its profit says nothing yet."),
        "years": 5,
        "assumptions": _fcff_assumptions(
            _a("salesToCapital", "Sales to capital (revenue added for each unit of new capital)",
               "ratio", 0.01, 100.0)),
        "rows": _FCFF_HEAD + [
            _r("reinvestment", "Reinvestment", "money",
               f"(revenue {M} revenue of the year before) / sales to capital, never below 0"),
            _r("reinvestmentRate", "Reinvestment rate", "percent",
               "reinvestment / after-tax operating income"),
        ] + _FCFF_TAIL,
    },
    {
        "id": "dividend",
        "name": "Dividend discount model, two stages",
        "method": "dividend",
        "whenToUse": ("A mature payer or a bank, where the cash owners receive (dividends plus "
                      "buybacks) is the cash flow that is valued."),
        "years": 5,
        "assumptions": [
            _a("eps0", "Earnings per share in the base year", "perShare", 0.0001, 1e6),
            _a("payout", "Payout in the forecast years (dividends and buybacks / earnings)",
               "percent", 0.0, 1.0),
            _a("growth", "Growth of earnings per share in the forecast years", "percent", -0.5, 2.0),
            _YEARS, _STABLE_G,
            _a("costOfEquity", "Cost of equity in the forecast years", "percent", 0.01, 0.50),
            _a("stableCostOfEquity", "Cost of equity in the stable period", "percent", 0.01, 0.50),
            _a("stableReturnOnEquity", "Return on equity in the stable period", "percent", 0.001, 5.0),
        ],
        "rows": [
            _r("earningsPerShare", "Earnings per share", "perShare",
               "earnings per share of the year before x (1 + growth); year 1 starts from the "
               "base-year earnings per share"),
            _r("dividendPerShare", "Dividend per share", "perShare", "earnings per share x payout"),
            _r("discountFactor", "Discount factor", "factor",
               "discount factor of the year before x (1 + cost of equity in the forecast years); "
               "the base year is 1"),
            _r("presentValue", "Present value", "perShare", "dividend per share / discount factor"),
            _r("sumPresentValues", "Sum of present values", "perShare",
               "sum of the present values of the forecast years", "single"),
            _r("stablePayout", "Stable payout", "percent",
               f"1 {M} stable growth / return on equity in the stable period, kept between 0 and 1",
               "single"),
            _r("firstStableDividend", "Dividend in the first stable year", "perShare",
               "earnings per share of the last year x (1 + stable growth) x stable payout", "single"),
            _r("terminalValue", "Terminal value", "perShare",
               f"dividend in the first stable year / (stable cost of equity {M} stable growth)",
               "single"),
            _r("pvTerminalValue", "Present value of the terminal value", "perShare",
               "terminal value / discount factor of the last forecast year", "single"),
            _r("valuePerShare", "Value per share", "perShare",
               "sum of present values + present value of the terminal value", "single"),
        ],
    },
    {
        "id": "excess_return",
        "name": "Excess-return model",
        "method": "excessReturn",
        "whenToUse": ("A bank or insurer, where book equity is close to the value of the assets "
                      "and value above book comes only from returns above the cost of equity."),
        "years": 8,
        "assumptions": [
            _a("bookValuePerShare", "Book value per share at the start", "perShare", 0.0001, 1e7),
            _a("returnOnEquity", "Return on equity", "percent", -1.0, 5.0),
            _a("costOfEquity", "Cost of equity", "percent", 0.01, 0.50),
            _a("bookGrowth", "Growth of book value per share in the forecast years", "percent",
               -0.5, 2.0),
            _STABLE_G, _YEARS,
        ],
        "rows": [
            _r("bookValue", "Book value at the start of the year", "perShare",
               "year 1: book value per share at the start; then book value of the year before x "
               "(1 + growth of book value)"),
            _r("equityCharge", "Equity charge", "perShare", "cost of equity x book value at the start"),
            _r("excessReturn", "Excess return", "perShare",
               f"(return on equity {M} cost of equity) x book value at the start"),
            _r("presentValue", "Present value", "perShare",
               "excess return / (1 + cost of equity) ^ year"),
            _r("sumPresentValues", "Sum of present values", "perShare",
               "sum of the present values of the forecast years", "single"),
            _r("terminalValue", "Terminal value", "perShare",
               f"excess return of the last year x (1 + stable growth) / (cost of equity {M} "
               f"stable growth)", "single"),
            _r("pvTerminalValue", "Present value of the terminal value", "perShare",
               "terminal value / (1 + cost of equity) ^ number of forecast years", "single"),
            _r("valuePerShare", "Value per share", "perShare",
               "book value per share at the start + sum of present values + present value of "
               "the terminal value", "single"),
        ],
    },
)
TEMPLATE_IDS = tuple(t["id"] for t in TEMPLATES)
_BY_ID = {t["id"]: t for t in TEMPLATES}


def cell_keys(template_id: str, years: int) -> list[str]:
    """Every cell of a template in sheet order: "<rowKey>:<year>" for a year row
    (year 1 is the first forecast year) and "<rowKey>" for a single cell."""
    keys: list[str] = []
    for row in _BY_ID[template_id]["rows"]:
        if row["kind"] == "perYear":
            keys.extend(f"{row['key']}:{t}" for t in range(1, years + 1))
        else:
            keys.append(row["key"])
    return keys


def _row_of(template_id: str, cell: str) -> Optional[dict]:
    name = cell.split(":", 1)[0]
    return next((r for r in _BY_ID[template_id]["rows"] if r["key"] == name), None)


# ── validation ───────────────────────────────────────────────────────────────

def _not(reason: str) -> dict:
    return {"applicable": False, "reason": reason}


def _validate(template_id: Any, assumptions: Any) -> tuple[Optional[dict], Optional[str]]:
    """(clean assumptions, None) or (None, plain reason)."""
    if not isinstance(template_id, str) or template_id not in _BY_ID:
        return None, "There is no worksheet with that name."
    if not isinstance(assumptions, Mapping):
        return None, "The assumptions must be a set of named numbers."
    specs = _BY_ID[template_id]["assumptions"]
    wanted = {s["key"] for s in specs}
    extra = sorted(k for k in assumptions if k not in wanted)
    if extra:
        return None, f"These are not assumptions of this sheet: {', '.join(map(str, extra))}."
    clean: dict[str, float] = {}
    for s in specs:
        v = assumptions.get(s["key"])
        if v is None:
            return None, f"{s['label']} is missing."
        if not _finite(v):
            return None, f"{s['label']} must be a number."
        if s["integer"]:
            if float(v) != int(v):
                return None, f"{s['label']} must be a whole number."
            v = int(v)
        if not s["min"] <= v <= s["max"]:
            return None, f"{s['label']} must be between {s['min']:g} and {s['max']:g}."
        clean[s["key"]] = v
    return clean, None


def _two_rates(high: float, stable: float) -> Callable[[Optional[float]], float]:
    """The engine's cost-of-capital callable for two flat rates (see the module
    docstring): beta None is the forecast years, anything else the stable period."""
    return lambda b: high if b is None else stable


# ── answer keys (the engines) ────────────────────────────────────────────────

def _key_fcff(template_id: str, a: dict) -> tuple[Optional[dict], Optional[str]]:
    gs, ks = a["stableGrowth"], a["stableCostOfCapital"]
    if ks <= gs:
        return None, ("The stable cost of capital must be above stable growth, or the terminal "
                      "value has no finite answer.")
    if gs > 0 and gs / a["stableReturn"] >= STABLE_REINVESTMENT_MAX:
        return None, ("The return on new capital in the stable period is too low for stable "
                      "growth: the stable period would put back 90% or more of its profit.")
    s2c = template_id == "fcff_sales_to_capital"
    out = run_fcff_revenue(
        base_revenue=a["baseRevenue"], margin_cur=a["marginToday"], margin_tgt=a["targetMargin"],
        tax=a["taxRate"], g_high=a["revenueGrowth"], g_stable=gs,
        n_high=a["years"], n_transition=0,
        wacc_of_beta=_two_rates(a["costOfCapital"], ks), beta_high=None,
        roic_high=None if s2c else a["returnOnCapital"], roic_stable=a["stableReturn"],
        reinvest_method="salesToCapital" if s2c else "earnings",
        sales_to_capital=a["salesToCapital"] if s2c else None,
        equity_adjust=a["cash"] - a["debt"] - a["minorityInterest"], shares=a["shares"])
    if out is None:
        if not s2c:
            return None, ("These numbers give an after-tax operating income at or below zero in a "
                          "forecast year, so reinvestment as a share of profit has no meaning. "
                          "The sales-to-capital sheet fits this case.")
        return None, "These numbers do not give a solvable valuation."
    cells: dict[str, Optional[float]] = {}
    for r in out["rows"]:
        t = r["year"]
        cells.update({
            # The engine shows growth rounded to 4 places; with no fade years it
            # is the assumption itself, so the key holds the exact rate.
            f"growth:{t}": a["revenueGrowth"], f"revenue:{t}": r["revenue"],
            f"margin:{t}": r["operatingMargin"], f"operatingIncome:{t}": r["ebit"],
            f"afterTaxOperatingIncome:{t}": r["ebitAfterTax"],
            f"reinvestmentRate:{t}": r["reinvestmentRate"], f"reinvestment:{t}": r["reinvestment"],
            f"freeCashFlow:{t}": r["fcff"], f"discountFactor:{t}": r["discountFactor"],
            f"presentValue:{t}": r["pvFcff"],
        })
    cells.update({
        "sumPresentValues": out["pvExplicit"],
        "stableReinvestmentRate": out["reinvestmentStable"],
        "firstStableCashFlow": out["fcffTerminal"],
        "terminalValue": out["terminalValue"], "pvTerminalValue": out["pvTerminal"],
        "businessValue": out["firmValue"], "equityValue": out["equityValue"],
        "valuePerShare": out["intrinsicPerShare"],
    })
    return cells, None


def _key_dividend(a: dict) -> tuple[Optional[dict], Optional[str]]:
    gs, ks = a["stableGrowth"], a["stableCostOfEquity"]
    if ks <= gs:
        return None, ("The stable cost of equity must be above stable growth, or the terminal "
                      "value has no finite answer.")
    out = run_ddm(eps0=a["eps0"], payout_high=a["payout"], g_high=a["growth"], g_stable=gs,
                  ke_of_beta=_two_rates(a["costOfEquity"], ks), beta_high=None,
                  roe_stable=a["stableReturnOnEquity"], n_high=a["years"], n_transition=0)
    if out is None:
        return None, "These numbers do not give a solvable valuation."
    cells: dict[str, Optional[float]] = {}
    for r in out["rows"]:
        t = r["year"]
        cells.update({f"earningsPerShare:{t}": r["eps"], f"dividendPerShare:{t}": r["dps"],
                      f"discountFactor:{t}": r["discountFactor"], f"presentValue:{t}": r["pv"]})
    tv = out["terminalValue"]
    cells.update({
        "sumPresentValues": out["pvDividends"], "stablePayout": out["payoutStable"],
        # The engine's terminal value is this dividend / (ke - g); undone exactly.
        "firstStableDividend": tv * (ks - gs),
        "terminalValue": tv, "pvTerminalValue": out["pvTerminal"],
        "valuePerShare": out["intrinsicPerShare"],
    })
    return cells, None


def _key_excess(a: dict) -> tuple[Optional[dict], Optional[str]]:
    gs, ke = a["stableGrowth"], a["costOfEquity"]
    if ke <= gs:
        return None, ("The cost of equity must be above stable growth, or the terminal value has "
                      "no finite answer.")
    out = run_excess_return(bvps0=a["bookValuePerShare"], roe=a["returnOnEquity"], ke=ke,
                            g_term=gs, g_bv=a["bookGrowth"], horizon=a["years"], fade=False)
    if out is None or out["raw"]["terminalValue"] is None:
        return None, "These numbers do not give a solvable valuation."
    cells: dict[str, Optional[float]] = {}
    for r in out["rows"]:
        t = r["year"]
        cells.update({f"bookValue:{t}": r["bvpsBegin"], f"equityCharge:{t}": r["equityCharge"],
                      f"excessReturn:{t}": r["residualIncome"], f"presentValue:{t}": r["pv"]})
    raw = out["raw"]
    cells.update({"sumPresentValues": raw["pvExcess"], "terminalValue": raw["terminalValue"],
                  "pvTerminalValue": raw["pvTerminal"], "valuePerShare": raw["intrinsic"]})
    return cells, None


def _compute_key(template_id: str, a: dict) -> tuple[Optional[dict], Optional[str]]:
    if template_id == "dividend":
        cells, reason = _key_dividend(a)
    elif template_id == "excess_return":
        cells, reason = _key_excess(a)
    else:
        cells, reason = _key_fcff(template_id, a)
    if cells is None:
        return None, reason
    # A cell the engine leaves empty (a reinvestment rate on zero profit) is not marked.
    ordered = {k: float(cells[k]) for k in cell_keys(template_id, a["years"])
               if _finite(cells.get(k))}
    return ordered, None


def answer_key(template_id: str, assumptions: Mapping[str, Any]) -> dict:
    """{"applicable": True, "cells": {cellKey: expected number}} computed by the
    site's engines from the learner's own assumptions, or
    {"applicable": False, "reason"}."""
    a, reason = _validate(template_id, assumptions)
    if a is None:
        return _not(reason)
    cells, reason = _compute_key(template_id, a)
    if cells is None:
        return _not(reason)
    return {"applicable": True, "cells": cells}


# ── one step of each row, for "this follows from an earlier error" ───────────
#
# step(row, t, get, a, n) gives the value a cell should hold from the cells it
# is built from. get(row, t) reads the learner's own cell (or the key's value
# when the learner left it empty). These never produce the expected value.

class _Undefined(Exception):
    pass


def _div(x: float, y: float) -> float:
    if y == 0:
        raise _Undefined
    return x / y


def _fcff_step(row: str, t: Optional[int], get, a: dict, n: int) -> float:
    g = lambda r, y=None: get(r, y)  # noqa: E731
    prev_rev = (lambda: a["baseRevenue"] if t == 1 else g("revenue", t - 1))
    prev_df = (lambda: 1.0 if t == 1 else g("discountFactor", t - 1))
    if row == "growth":
        return a["revenueGrowth"]
    if row == "revenue":
        return prev_rev() * (1.0 + g("growth", t))
    if row == "margin":
        frac = min(1.0, (t - 1) / (n - 1)) if n > 1 else 1.0
        return a["marginToday"] + (a["targetMargin"] - a["marginToday"]) * frac
    if row == "operatingIncome":
        return g("revenue", t) * g("margin", t)
    if row == "afterTaxOperatingIncome":
        return g("operatingIncome", t) * (1.0 - a["taxRate"])
    if row == "reinvestmentRate":
        if "salesToCapital" in a:
            return _div(g("reinvestment", t), g("afterTaxOperatingIncome", t))
        if t == n:
            return _div(a["stableGrowth"], a["stableReturn"])
        return _div(g("growth", t + 1), a["returnOnCapital"])
    if row == "reinvestment":
        if "salesToCapital" in a:
            return max(0.0, _div(g("revenue", t) - prev_rev(), a["salesToCapital"]))
        return g("afterTaxOperatingIncome", t) * g("reinvestmentRate", t)
    if row == "freeCashFlow":
        return g("afterTaxOperatingIncome", t) - g("reinvestment", t)
    if row == "discountFactor":
        return prev_df() * (1.0 + a["costOfCapital"])
    if row == "presentValue":
        return _div(g("freeCashFlow", t), g("discountFactor", t))
    if row == "sumPresentValues":
        return sum(g("presentValue", y) for y in range(1, n + 1))
    if row == "stableReinvestmentRate":
        return _div(a["stableGrowth"], a["stableReturn"])
    if row == "firstStableCashFlow":
        return (g("afterTaxOperatingIncome", n) * (1.0 + a["stableGrowth"])
                * (1.0 - g("stableReinvestmentRate")))
    if row == "terminalValue":
        return _div(g("firstStableCashFlow"), a["stableCostOfCapital"] - a["stableGrowth"])
    if row == "pvTerminalValue":
        return _div(g("terminalValue"), g("discountFactor", n))
    if row == "businessValue":
        return g("sumPresentValues") + g("pvTerminalValue")
    if row == "equityValue":
        return g("businessValue") + a["cash"] - a["debt"] - a["minorityInterest"]
    if row == "valuePerShare":
        return _div(g("equityValue"), a["shares"])
    raise _Undefined


def _dividend_step(row: str, t: Optional[int], get, a: dict, n: int) -> float:
    if row == "earningsPerShare":
        prev = a["eps0"] if t == 1 else get("earningsPerShare", t - 1)
        return prev * (1.0 + a["growth"])
    if row == "dividendPerShare":
        return get("earningsPerShare", t) * a["payout"]
    if row == "discountFactor":
        prev = 1.0 if t == 1 else get("discountFactor", t - 1)
        return prev * (1.0 + a["costOfEquity"])
    if row == "presentValue":
        return _div(get("dividendPerShare", t), get("discountFactor", t))
    if row == "sumPresentValues":
        return sum(get("presentValue", y) for y in range(1, n + 1))
    if row == "stablePayout":
        return min(max(1.0 - _div(a["stableGrowth"], a["stableReturnOnEquity"]), 0.0), 1.0)
    if row == "firstStableDividend":
        return get("earningsPerShare", n) * (1.0 + a["stableGrowth"]) * get("stablePayout")
    if row == "terminalValue":
        return _div(get("firstStableDividend"), a["stableCostOfEquity"] - a["stableGrowth"])
    if row == "pvTerminalValue":
        return _div(get("terminalValue"), get("discountFactor", n))
    if row == "valuePerShare":
        return get("sumPresentValues") + get("pvTerminalValue")
    raise _Undefined


def _excess_step(row: str, t: Optional[int], get, a: dict, n: int) -> float:
    ke = a["costOfEquity"]
    if row == "bookValue":
        return a["bookValuePerShare"] if t == 1 else get("bookValue", t - 1) * (1.0 + a["bookGrowth"])
    if row == "equityCharge":
        return ke * get("bookValue", t)
    if row == "excessReturn":
        return (a["returnOnEquity"] - ke) * get("bookValue", t)
    if row == "presentValue":
        return get("excessReturn", t) / (1.0 + ke) ** t
    if row == "sumPresentValues":
        return sum(get("presentValue", y) for y in range(1, n + 1))
    if row == "terminalValue":
        return _div(get("excessReturn", n) * (1.0 + a["stableGrowth"]), ke - a["stableGrowth"])
    if row == "pvTerminalValue":
        return get("terminalValue") / (1.0 + ke) ** n
    if row == "valuePerShare":
        return a["bookValuePerShare"] + get("sumPresentValues") + get("pvTerminalValue")
    raise _Undefined


_STEPS = {"fcff_growth_return": _fcff_step, "fcff_sales_to_capital": _fcff_step,
          "dividend": _dividend_step, "excess_return": _excess_step}


def _recompute(template_id: str, cell: str, a: dict, values: Mapping[str, float]
               ) -> tuple[Optional[float], set[str]]:
    """The cell's value from the given cell values, and the cells it read."""
    row, _, year = cell.partition(":")
    t = int(year) if year else None
    used: set[str] = set()

    def get(r: str, y: Optional[int] = None) -> float:
        k = r if y is None else f"{r}:{y}"
        used.add(k)
        if k not in values:
            raise _Undefined
        return values[k]

    try:
        v = _STEPS[template_id](row, t, get, a, a["years"])
    except (_Undefined, OverflowError, ZeroDivisionError):
        return None, used
    return (v if _finite(v) else None), used


# ── marking ──────────────────────────────────────────────────────────────────

def _tolerance(unit: str, expected: float) -> float:
    return max(REL_TOLERANCE * abs(expected), ABS_FLOORS.get(unit, 0.0))


def _close(value: float, expected: float, unit: str) -> bool:
    return abs(value - expected) <= _tolerance(unit, expected) + 1e-12


def check_cells(template_id: str, assumptions: Mapping[str, Any],
                cells: Mapping[str, Any]) -> dict:
    """Mark every cell of the sheet: right, wrong or empty. A wrong cell that
    equals what its formula gives from the learner's own earlier cells, when
    one of those is wrong, carries "follows": True. The expected values are
    never returned here (see reveal_cell)."""
    a, reason = _validate(template_id, assumptions)
    if a is None:
        return _not(reason)
    if not isinstance(cells, Mapping):
        return _not("The cells must be a set of named numbers.")
    if len(cells) > MAX_CELLS:
        return _not(f"A sheet has at most {MAX_CELLS} cells.")
    known = set(cell_keys(template_id, a["years"]))
    unknown = sorted(str(k) for k in cells if k not in known)
    if unknown:
        return _not(f"These cells are not part of this sheet: {', '.join(unknown[:5])}.")
    for k, v in cells.items():
        if v is not None and not _finite(v):
            return _not(f"Cell {k} must be a number.")
    key, reason = _compute_key(template_id, a)
    if key is None:
        return _not(reason)

    submitted = {k: float(v) for k, v in cells.items() if v is not None}
    status: dict[str, str] = {}
    for k, expected in key.items():
        if k not in submitted:
            status[k] = "empty"
        else:
            status[k] = "right" if _close(submitted[k], expected,
                                          _row_of(template_id, k)["unit"]) else "wrong"
    # The learner's own sheet: their number where they typed one, else the key's.
    learner = {**key, **submitted}
    results: dict[str, dict] = {}
    first_wrong = None
    for k in key:
        follows = False
        if status[k] == "wrong":
            redo, used = _recompute(template_id, k, a, learner)
            follows = (redo is not None
                       and any(status.get(u) == "wrong" for u in used)
                       and _close(submitted[k], redo, _row_of(template_id, k)["unit"]))
            if not follows and first_wrong is None:
                first_wrong = k
        results[k] = {"status": status[k], "expected": None, "follows": follows}
    counts = {s: sum(1 for v in status.values() if v == s) for s in ("right", "wrong", "empty")}
    return {"applicable": True, "results": results, **counts, "firstWrong": first_wrong}


def reveal_cell(template_id: str, assumptions: Mapping[str, Any], cell: Any) -> dict:
    """One cell's expected value and its formula in words (the page's "show the
    answer" button)."""
    key = answer_key(template_id, assumptions)
    if not key["applicable"]:
        return key
    if not isinstance(cell, str) or cell not in key["cells"]:
        return _not("That cell is not part of this sheet.")
    return {"applicable": True, "cell": cell, "expected": key["cells"][cell],
            "formulaHint": _row_of(template_id, cell)["formulaHint"]}


# ── the page payload ─────────────────────────────────────────────────────────

_NO_FCFF = ("No firm valuation is available for this company, so the free cash flow sheets "
            "have no numbers to start from.")
_NO_ROIC = ("This company has no positive return on capital, so reinvestment cannot be set as "
            "growth / return on capital. The sales-to-capital sheet fits it.")
_NO_DIVIDEND = ("The dividend model needs positive earnings per share and a payout (dividends "
                "or buybacks), so it does not fit this company.")
_NO_BOOK = "The excess-return model needs a positive book value per share and a return on equity."


def _fcff_defaults(forecast: Optional[dict], rows: list) -> tuple[Optional[dict], Optional[str]]:
    if not forecast or forecast.get("applicable") is False \
            or not isinstance(forecast.get("engineInputs"), dict):
        # The module's own plain text: the model's reasons use jargon and dashes.
        return None, _NO_FCFF
    e = forecast["engineInputs"]
    latest = rows[-1] if rows else None
    high = stable = None
    try:
        import dcf_lab  # noqa: PLC0415 - the site's own cost of capital, as the lab builds it
        wacc_of_beta = dcf_lab.wacc_factory_for(forecast, latest)({})
        high, stable = wacc_of_beta(e.get("beta")), wacc_of_beta(1.0)
    except Exception:  # noqa: BLE001 - a missing rate leaves the field for the learner
        rows0 = forecast.get("rows") or []
        high = rows0[0].get("wacc") if rows0 else None
    s2c = e.get("salesToCapital")
    if s2c is None and latest is not None:
        s2c = ia.sales_to_capital(latest)
    return {
        "baseRevenue": e.get("baseRevenue"), "revenueGrowth": e.get("gHigh"),
        "stableGrowth": e.get("gStable"), "marginToday": e.get("marginCurrent"),
        "targetMargin": e.get("marginTarget"), "taxRate": e.get("tax"),
        "returnOnCapital": e.get("roicHigh"), "salesToCapital": s2c,
        "stableReturn": e.get("roicStable"),
        "costOfCapital": high, "stableCostOfCapital": stable,
        # The same bridge the model used (dcf_lab.lab_model): a missing line is 0 there.
        "cash": forecast.get("cash") or 0.0, "debt": forecast.get("grossDebt") or 0.0,
        "minorityInterest": forecast.get("minorityInterest") or 0.0,
        "shares": e.get("shares"),
    }, None


def _dividend_defaults(dd: Optional[dict]) -> tuple[Optional[dict], Optional[str]]:
    if not dd or not dd.get("applicable") or not _finite(dd.get("eps0")) \
            or not _finite(dd.get("payout")) or dd["payout"] <= 0:
        return None, _NO_DIVIDEND
    variants = dd.get("stageVariants") or {}
    ke_s = next((v.get("costOfEquityStable") for k, v in sorted(variants.items())
                 if v.get("costOfEquityStable") is not None), None)
    roe_s = None
    if _finite(dd.get("roeUsed")) and _finite(ke_s):
        roe_s = _stable_return(dd["roeUsed"], None, ke_s)[0]
    return {"eps0": dd["eps0"], "payout": dd["payout"], "growth": dd.get("growthInitial"),
            "stableGrowth": dd.get("growthTerminal"), "costOfEquity": dd.get("costOfEquity"),
            "stableCostOfEquity": ke_s, "stableReturnOnEquity": roe_s}, None


def _excess_defaults(ri: Optional[dict]) -> tuple[Optional[dict], Optional[str]]:
    if not ri or not ri.get("applicable"):
        return None, _NO_BOOK
    roe, ret = ri.get("roeUsed"), ri.get("retention")
    years = ri.get("horizonYears")
    return {"bookValuePerShare": ri.get("bvps0"), "returnOnEquity": roe,
            "costOfEquity": ri.get("costOfEquity"),
            "bookGrowth": (ret * roe) if (_finite(ret) and _finite(roe)) else None,
            "stableGrowth": ri.get("growthTerminal"),
            "years": max(MIN_YEARS, min(int(years), MAX_YEARS)) if _finite(years) else None}, None


def _template_view(t: dict, defaults: Optional[dict], reason: Optional[str]) -> dict:
    defaults = dict(defaults or {})
    defaults.setdefault("years", t["years"])
    if defaults.get("years") is None:
        defaults["years"] = t["years"]
    applicable = reason is None
    if applicable:
        if t["id"] == "fcff_growth_return" and not (_finite(defaults.get("returnOnCapital"))
                                                     and defaults["returnOnCapital"] > 0):
            applicable, reason = False, _NO_ROIC
        else:
            given = {s["key"]: defaults.get(s["key"]) for s in t["assumptions"]}
            key = answer_key(t["id"], given)
            if not key["applicable"]:
                applicable, reason = False, key["reason"]
    view = {
        "id": t["id"], "name": t["name"], "method": t["method"], "whenToUse": t["whenToUse"],
        "years": defaults["years"] if _finite(defaults.get("years")) else t["years"],
        "yearsRange": {"min": MIN_YEARS, "max": MAX_YEARS},
        "assumptions": [{**s, "default": (_num(defaults.get(s["key"]))
                                          if not s["integer"] else defaults.get(s["key"]))}
                        for s in t["assumptions"]],
        "rows": [dict(r) for r in t["rows"]],
        "applicable": applicable,
    }
    if not applicable:
        view["reason"] = reason
    return view


def worksheet_payload(forecast: Optional[dict], analysis: Optional[dict], rows: Sequence[Any]) -> dict:
    """Everything the worksheet page loads: the statement lines and the four
    templates with defaults from the model. A template that does not fit the
    company is still listed, with "applicable": False and a plain reason."""
    ordered = sorted(rows or [], key=_year)
    analysis = analysis or {}
    fcff, fcff_reason = _fcff_defaults(forecast, ordered)
    dividend, dividend_reason = _dividend_defaults(analysis.get("dividendDiscount"))
    excess, excess_reason = _excess_defaults(analysis.get("residualIncome"))
    sources = {"fcff_growth_return": (fcff, fcff_reason),
               "fcff_sales_to_capital": (fcff, fcff_reason),
               "dividend": (dividend, dividend_reason),
               "excess_return": (excess, excess_reason)}
    return {
        "applicable": True,
        "statements": statement_lines(ordered),
        "tolerance": {"relative": REL_TOLERANCE, "floors": dict(ABS_FLOORS)},
        "maxCells": MAX_CELLS,
        "templates": [_template_view(t, *sources[t["id"]]) for t in TEMPLATES],
    }
