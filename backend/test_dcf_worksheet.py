"""Practice worksheet (dcf_worksheet.py): statement lines, templates, answer
keys from the site's engines, cell marks, "follows from an earlier error",
reveal, limits.

Network-free and DB-free. Run:  cd backend && python -m pytest test_dcf_worksheet.py -q
"""
import copy
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "data"))

import pytest  # noqa: E402
from pytest import approx  # noqa: E402

import dcf_worksheet as ws  # noqa: E402
import individualanalysis as ia  # noqa: E402
from test_damodaran_models import _mature_dividend_payer, _profitable_fast_grower, _NORMS  # noqa: E402
from test_dcf_lab import _loss_maker  # noqa: E402

# Procter & Gamble, fiscal 2025, from the notes (USD millions).
PG = dict(baseRevenue=84284.0, revenueGrowth=0.03869, years=5, stableGrowth=0.0392,
          marginToday=0.2426, targetMargin=0.2426, taxRate=0.2034, returnOnCapital=0.2091,
          stableReturn=0.1406, costOfCapital=0.073992, stableCostOfCapital=0.0806,
          cash=9556.0, debt=35463.0, minorityInterest=272.0, shares=2454.4)
PG_S2C = {**{k: v for k, v in PG.items() if k != "returnOnCapital"}, "salesToCapital": 1.5,
          "marginToday": -0.05, "targetMargin": 0.20}
DDM = dict(eps0=20.55, payout=0.7008, growth=0.0364, years=5, stableGrowth=0.0365,
           costOfEquity=0.0776, stableCostOfEquity=0.0841, stableReturnOnEquity=0.0919)
ER = dict(bookValuePerShare=130.54, returnOnEquity=0.0999, costOfEquity=0.0776,
          bookGrowth=0.2992 * 0.0999, stableGrowth=0.2992 * 0.0999, years=8)
CASES = (("fcff_growth_return", PG), ("fcff_sales_to_capital", PG_S2C),
         ("dividend", DDM), ("excess_return", ER))


def _key(tid, a):
    out = ws.answer_key(tid, a)
    assert out["applicable"] is True, out
    return out["cells"]


def _propagate(tid, a, overrides):
    """The sheet a learner would build from their own cells: each cell from the
    cells before it (sheet order is the order the formulas run), with the
    given cells typed in by hand."""
    values = dict(_key(tid, a))
    for k in ws.cell_keys(tid, a["years"]):
        if k in overrides:
            values[k] = overrides[k]
            continue
        redo, _ = ws._recompute(tid, k, a, values)
        if redo is not None:
            values[k] = redo
    return values


# ── answer key: the notes' worked example ────────────────────────────────────

def test_pg_answer_key_matches_the_notes():
    cells = _key("fcff_growth_return", PG)
    assert cells["valuePerShare"] == approx(114.95, abs=0.05)
    assert cells["revenue:1"] == approx(87545, abs=1)
    assert cells["discountFactor:1"] == approx(1.073992, abs=1e-6)
    # Year 5 reinvests at stable growth / stable return (the notes' column G).
    assert cells["reinvestmentRate:5"] == approx(0.0392 / 0.1406, abs=1e-4)
    assert cells["reinvestmentRate:1"] == approx(0.03869 / 0.2091, abs=1e-4)


def test_two_flat_rates_are_exact():
    """The forecast years discount at one rate, the terminal value at the other."""
    c = _key("fcff_growth_return", PG)
    assert c["discountFactor:5"] == approx(1.073992 ** 5, rel=1e-6)
    assert c["terminalValue"] == approx(c["firstStableCashFlow"] / (0.0806 - 0.0392), rel=1e-5)
    assert c["pvTerminalValue"] == approx(c["terminalValue"] / c["discountFactor:5"], rel=1e-5)


@pytest.mark.parametrize("tid,a", CASES)
def test_step_formulas_reproduce_the_engine_key(tid, a):
    """The per-cell formulas used for "follows" give the engine's own numbers, to
    well inside the marking tolerance (the engine rounds its displayed rows)."""
    key = _key(tid, a)
    for k, expected in key.items():
        redo, _ = ws._recompute(tid, k, a, key)
        assert redo is not None, k
        unit = ws._row_of(tid, k)["unit"]
        assert abs(redo - expected) <= ws._tolerance(unit, expected) / 2, (k, redo, expected)


@pytest.mark.parametrize("tid,a", CASES)
def test_key_covers_every_cell_in_sheet_order(tid, a):
    key = _key(tid, a)
    assert list(key) == ws.cell_keys(tid, a["years"])
    assert all(math.isfinite(v) for v in key.values())


def test_dividend_and_excess_return_by_hand():
    c = _key("dividend", DDM)
    eps5 = 20.55 * 1.0364 ** 5
    assert c["earningsPerShare:5"] == approx(eps5, abs=1e-3)
    payout_s = 1 - 0.0365 / 0.0919
    assert c["stablePayout"] == approx(payout_s, abs=1e-4)
    tv = eps5 * 1.0365 * payout_s / (0.0841 - 0.0365)
    pv = sum(20.55 * 1.0364 ** t * 0.7008 / 1.0776 ** t for t in range(1, 6))
    assert c["valuePerShare"] == approx(pv + tv / 1.0776 ** 5, abs=0.02)

    e = _key("excess_return", ER)
    g = ER["bookGrowth"]
    pv = sum((0.0999 - 0.0776) * 130.54 * (1 + g) ** (t - 1) / 1.0776 ** t for t in range(1, 9))
    tv = (0.0999 - 0.0776) * 130.54 * (1 + g) ** 7 * (1 + g) / (0.0776 - g)
    assert e["valuePerShare"] == approx(130.54 + pv + tv / 1.0776 ** 8, abs=0.02)


# ── marking ──────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("tid,a", CASES)
def test_a_correct_sheet_is_all_right(tid, a):
    key = _key(tid, a)
    out = ws.check_cells(tid, a, key)
    assert out["applicable"] is True
    assert (out["right"], out["wrong"], out["empty"]) == (len(key), 0, 0)
    assert out["firstWrong"] is None
    assert all(r == {"status": "right", "expected": None, "follows": False}
               for r in out["results"].values())


def test_one_wrong_early_cell_marks_later_cells_as_follows():
    sheet = _propagate("fcff_growth_return", PG, {"revenue:1": 90000.0})
    out = ws.check_cells("fcff_growth_return", PG, sheet)
    r = out["results"]
    assert r["revenue:1"] == {"status": "wrong", "expected": None, "follows": False}
    assert out["firstWrong"] == "revenue:1"
    for k in ("revenue:2", "revenue:5", "operatingIncome:1", "freeCashFlow:3",
              "presentValue:5", "terminalValue", "valuePerShare"):
        assert r[k]["status"] == "wrong" and r[k]["follows"] is True, k
    # Cells that do not depend on revenue stay right.
    for k in ("growth:1", "margin:3", "reinvestmentRate:2", "discountFactor:4",
              "stableReinvestmentRate"):
        assert r[k]["status"] == "right", k
    assert sum(1 for v in r.values() if v["status"] == "wrong" and not v["follows"]) == 1


def test_a_wrong_cell_from_right_inputs_does_not_follow():
    key = _key("fcff_growth_return", PG)
    sheet = {**key, "operatingIncome:2": key["operatingIncome:2"] * 1.2}
    out = ws.check_cells("fcff_growth_return", PG, sheet)
    assert out["results"]["operatingIncome:2"] == {"status": "wrong", "expected": None, "follows": False}
    assert out["firstWrong"] == "operatingIncome:2" and out["wrong"] == 1


def test_a_wrong_cell_that_also_breaks_the_formula_does_not_follow():
    sheet = _propagate("fcff_growth_return", PG, {"revenue:1": 90000.0})
    sheet["operatingIncome:1"] = 1.0   # wrong input AND wrong arithmetic
    out = ws.check_cells("fcff_growth_return", PG, sheet)
    assert out["results"]["operatingIncome:1"]["follows"] is False
    assert out["firstWrong"] == "revenue:1"


@pytest.mark.parametrize("tid,a,cell,bad", (
    ("fcff_sales_to_capital", PG_S2C, "revenue:2", 100000.0),
    ("dividend", DDM, "earningsPerShare:1", 25.0),
    ("excess_return", ER, "bookValue:2", 150.0),
))
def test_follows_on_every_method(tid, a, cell, bad):
    sheet = _propagate(tid, a, {cell: bad})
    out = ws.check_cells(tid, a, sheet)
    assert out["firstWrong"] == cell
    assert out["results"]["valuePerShare"]["follows"] is True


def test_empty_and_partial_sheets():
    key = _key("fcff_growth_return", PG)
    out = ws.check_cells("fcff_growth_return", PG, {"revenue:1": key["revenue:1"], "margin:1": None})
    assert out["right"] == 1 and out["wrong"] == 0 and out["empty"] == len(key) - 1
    assert out["results"]["margin:1"]["status"] == "empty"
    assert ws.check_cells("fcff_growth_return", PG, {})["empty"] == len(key)


def test_tolerance_edges():
    key = _key("fcff_growth_return", PG)
    rev = key["revenue:1"]

    def mark(cell, v):
        return ws.check_cells("fcff_growth_return", PG, {cell: v})["results"][cell]["status"]

    assert mark("revenue:1", rev * 1.0049) == "right"
    assert mark("revenue:1", rev * 0.9951) == "right"
    assert mark("revenue:1", rev * 1.0051) == "wrong"
    # A percent cell: the 0.05-point floor beats 0.5% of a small rate.
    g = key["growth:1"]
    assert mark("growth:1", g + 0.00049) == "right"
    assert mark("growth:1", g + 0.00051) == "wrong"
    # A per-share cell: 0.5% of a large value, a two-cent floor on a small one.
    v = key["valuePerShare"]
    assert mark("valuePerShare", v * 1.004) == "right"
    assert mark("valuePerShare", v * 1.006) == "wrong"
    er = ws.answer_key("excess_return", ER)["cells"]["presentValue:1"]
    assert er * ws.REL_TOLERANCE < 0.02   # a small cell, where the floor decides

    def er_mark(x):
        return ws.check_cells("excess_return", ER, {"presentValue:1": x})["results"]["presentValue:1"]["status"]

    assert er_mark(er + 0.019) == "right" and er_mark(er - 0.019) == "right"
    assert er_mark(er + 0.021) == "wrong"
    # A typed percent (3.87 instead of 0.0387) is wrong, not rescaled.
    assert mark("growth:1", 3.869) == "wrong"


def test_check_never_returns_the_expected_value():
    sheet = _propagate("dividend", DDM, {"earningsPerShare:1": 25.0})
    out = ws.check_cells("dividend", DDM, sheet)
    assert all(r["expected"] is None for r in out["results"].values())


def test_reveal_one_cell():
    key = _key("fcff_growth_return", PG)
    out = ws.reveal_cell("fcff_growth_return", PG, "revenue:1")
    assert out["applicable"] is True and out["expected"] == key["revenue:1"]
    assert "x (1 + growth)" in out["formulaHint"]
    assert ws.reveal_cell("fcff_growth_return", PG, "valuePerShare")["expected"] == approx(114.95, abs=0.05)
    assert ws.reveal_cell("fcff_growth_return", PG, "revenue:6")["applicable"] is False
    assert ws.reveal_cell("fcff_growth_return", PG, 3)["applicable"] is False
    assert ws.reveal_cell("fcff_growth_return", {**PG, "years": 99}, "revenue:1")["applicable"] is False


# ── limits ───────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("change", (
    {"years": 0}, {"years": 16}, {"years": 5.5}, {"years": True},
    {"revenueGrowth": float("inf")}, {"revenueGrowth": float("nan")}, {"revenueGrowth": "0.03"},
    {"revenueGrowth": True}, {"taxRate": 0.9}, {"shares": 0.0}, {"extra": 1.0},
    {"returnOnCapital": None},
))
def test_invalid_assumptions_are_refused(change):
    a = {**PG, **change}
    for fn in (lambda: ws.answer_key("fcff_growth_return", a),
               lambda: ws.check_cells("fcff_growth_return", a, {}),
               lambda: ws.reveal_cell("fcff_growth_return", a, "revenue:1")):
        out = fn()
        assert out["applicable"] is False and out["reason"]


def test_missing_assumption_and_wrong_template():
    a = {k: v for k, v in PG.items() if k != "cash"}
    assert "Cash is missing" in ws.answer_key("fcff_growth_return", a)["reason"]
    assert ws.answer_key("dcf", PG)["applicable"] is False
    # Sales to capital is not an assumption of the growth-and-return sheet.
    assert ws.answer_key("fcff_growth_return", {**PG, "salesToCapital": 2.0})["applicable"] is False


def test_years_one_and_fifteen_work():
    for n in (1, 15):
        c = _key("fcff_growth_return", {**PG, "years": n})
        assert len([k for k in c if k.startswith("revenue:")]) == n
        assert c[f"reinvestmentRate:{n}"] == approx(0.0392 / 0.1406, abs=1e-4)
    # One forecast year: the margin is the target margin.
    one = _key("fcff_sales_to_capital", {**PG_S2C, "years": 1})
    assert one["margin:1"] == approx(0.20, abs=1e-4)


def test_unsolvable_assumptions_say_why():
    out = ws.answer_key("fcff_growth_return", {**PG, "stableCostOfCapital": 0.0392})
    assert out["applicable"] is False and "above stable growth" in out["reason"]
    out = ws.answer_key("fcff_growth_return", {**PG, "stableReturn": 0.0392 / 0.95})
    assert out["applicable"] is False and "90%" in out["reason"]
    out = ws.answer_key("fcff_growth_return", {**PG, "marginToday": -0.1, "targetMargin": -0.1})
    assert out["applicable"] is False and "sales-to-capital" in out["reason"]
    assert ws.answer_key("dividend", {**DDM, "stableCostOfEquity": 0.03})["applicable"] is False
    assert ws.answer_key("excess_return", {**ER, "costOfEquity": 0.02})["applicable"] is False


def test_cell_limits():
    key = _key("fcff_growth_return", PG)
    assert "not part of this sheet" in ws.check_cells("fcff_growth_return", PG, {"revenue:6": 1.0})["reason"]
    assert ws.check_cells("fcff_growth_return", PG, {"revenue:1": float("inf")})["applicable"] is False
    assert ws.check_cells("fcff_growth_return", PG, {"revenue:1": True})["applicable"] is False
    assert ws.check_cells("fcff_growth_return", PG, {"revenue:1": "87545"})["applicable"] is False
    assert ws.check_cells("fcff_growth_return", PG, [1, 2])["applicable"] is False
    many = {f"x{i}": 1.0 for i in range(ws.MAX_CELLS + 1)}
    assert "at most" in ws.check_cells("fcff_growth_return", PG, many)["reason"]
    # The largest sheet fits the cell limit.
    biggest = max(len(ws.cell_keys(t, ws.MAX_YEARS)) for t in ws.TEMPLATE_IDS)
    assert biggest <= ws.MAX_CELLS
    assert ws.check_cells("fcff_growth_return", PG, key)["applicable"] is True


# ── statement lines ──────────────────────────────────────────────────────────

def test_statement_lines_ascending_last_ten_years_and_missing_columns():
    rows = _mature_dividend_payer()
    shuffled = rows[:]
    random.Random(1).shuffle(shuffled)
    out = ws.statement_lines(shuffled, years=10)
    expected_years = sorted(int(r["Calendar Year"]) for r in rows)[-10:]
    assert out["years"] == expected_years
    assert [s["title"] for s in out["sections"]] == [
        "Income statement", "Balance sheet", "Cash flow", "Shares and market",
        "From the statements to the inputs"]
    lines = {ln["key"]: ln for s in out["sections"] for ln in s["lines"]}
    for k in ("revenue", "operatingIncome", "interestExpense", "incomeBeforeTax", "incomeTaxExpense",
              "netIncome", "researchAndDevelopment", "depreciationAndAmortization",
              "capitalExpenditure", "changeInWorkingCapital", "cashAndShortTermInvestments",
              "totalDebt", "totalEquity", "minorityInterest", "dilutedShares", "dividendsPaid",
              "shareRepurchases", "bookValuePerShare", "marketCap", "effectiveTaxRate",
              "afterTaxOperatingIncome", "investedCapital", "returnOnCapital", "salesToCapital"):
        assert len(lines[k]["values"]) == len(expected_years), k
    # The fixture has no interest expense or minority interest column: all None, no error.
    assert lines["interestExpense"]["values"] == [None] * len(expected_years)
    assert lines["minorityInterest"]["values"] == [None] * len(expected_years)
    by_year = {int(r["Calendar Year"]): r for r in rows}
    assert lines["revenue"]["values"] == [float(by_year[y]["Revenue"]) for y in expected_years]
    assert all(ln["formula"] and "\u2014" not in ln["formula"] for ln in out["sections"][-1]["lines"])


def test_derived_lines_use_the_site_helpers():
    rows = sorted(_profitable_fast_grower(), key=lambda r: int(r["Calendar Year"]))
    out = ws.statement_lines(rows, years=3)
    d = {ln["key"]: ln["values"] for ln in out["sections"][-1]["lines"]}
    i = len(rows) - 1
    assert d["afterTaxOperatingIncome"][-1] == approx(ia._nopat_for_row(rows[i]))
    assert d["effectiveTaxRate"][-1] == approx(ia._effective_tax_rate(rows[i]))
    assert d["investedCapital"][-1] == approx(ia._valuation_capital(rows[i]))
    assert d["returnOnCapital"][-1] == approx(ia._valuation_roic(rows, i, None))
    assert d["returnOnCapital"][-1] == approx(d["afterTaxOperatingIncome"][-1] / d["investedCapital"][-1])
    s2c = ia.sales_to_capital(rows[i])
    assert d["salesToCapital"][-1] == (approx(s2c) if s2c is not None else None)
    assert ws.statement_lines([], years=10) == {"years": [], "sections": ws.statement_lines([])["sections"]}


# ── the page payload ─────────────────────────────────────────────────────────

def _analysis(rows):
    f = ia.compute_forecast(rows, beta=1.0, rf=0.04, erp=0.05, price=20.0, industry_norms=_NORMS)
    return f, {"forecast": f,
               "dividendDiscount": ia._dividend_discount_model(rows, beta=1.0, rf=0.04, erp=0.05, price=20.0),
               "residualIncome": ia._residual_income(rows, beta=1.0, rf=0.04, erp=0.05, price=20.0)}


@pytest.mark.parametrize("make,expected", (
    (_mature_dividend_payer, {"fcff_growth_return": True, "fcff_sales_to_capital": True,
                              "dividend": True, "excess_return": True}),
    (_profitable_fast_grower, {"fcff_growth_return": True, "fcff_sales_to_capital": True,
                               "dividend": False, "excess_return": True}),
    (_loss_maker, {"fcff_growth_return": False, "fcff_sales_to_capital": True,
                   "dividend": False}),
))
def test_payload_defaults_give_an_applicable_key(make, expected):
    rows = make()
    f, analysis = _analysis(rows)
    before = copy.deepcopy(analysis)
    out = ws.worksheet_payload(f, analysis, rows)
    assert analysis == before   # the cached payload is never changed
    assert out["applicable"] is True and out["statements"]["years"]
    views = {t["id"]: t for t in out["templates"]}
    assert list(views) == list(ws.TEMPLATE_IDS)
    for tid, ok in expected.items():
        v = views[tid]
        assert v["applicable"] is ok, (tid, v.get("reason"))
        if ok:
            a = {s["key"]: s["default"] for s in v["assumptions"]}
            assert ws.answer_key(tid, a)["applicable"] is True, tid
            assert a["years"] == v["years"] and isinstance(a["years"], int)
        else:
            assert v["reason"] and "\u2014" not in v["reason"]


def test_payload_fcff_defaults_are_the_model_numbers():
    rows = _mature_dividend_payer()
    f, analysis = _analysis(rows)
    view = next(t for t in ws.worksheet_payload(f, analysis, rows)["templates"]
                if t["id"] == "fcff_growth_return")
    a = {s["key"]: s["default"] for s in view["assumptions"]}
    e = f["engineInputs"]
    assert a["baseRevenue"] == e["baseRevenue"] and a["revenueGrowth"] == e["gHigh"]
    assert a["returnOnCapital"] == e["roicHigh"] and a["stableReturn"] == e["roicStable"]
    assert a["costOfCapital"] == approx(f["rows"][0]["wacc"], abs=1e-4)
    # The model's own two-stage run on these inputs, with the model's own rates, is
    # the template's answer when the sheet uses the model's stage length.
    key = ws.answer_key("fcff_growth_return", {**a, "years": e["nHigh"]})["cells"]
    assert key["valuePerShare"] == f["intrinsicPerShare"]


def test_payload_for_a_bank_lists_fcff_templates_as_not_applicable():
    rows = _mature_dividend_payer()
    _, analysis = _analysis(rows)
    bank = {"applicable": False, "notApplicableReason": "A bank's debt is part of its operations."}
    views = {t["id"]: t for t in ws.worksheet_payload(bank, analysis, rows)["templates"]}
    for tid in ("fcff_growth_return", "fcff_sales_to_capital"):
        assert views[tid]["applicable"] is False
        assert views[tid]["reason"] == ws._NO_FCFF
    assert views["dividend"]["applicable"] is True
    none = {t["id"]: t for t in ws.worksheet_payload(None, None, [])["templates"]}
    assert all(v["applicable"] is False and v["reason"] for v in none.values())


# ── reader-facing text ───────────────────────────────────────────────────────

_AUTHORS = ("damodaran", "mckinsey", "mauboussin", "greenwald", "koller", "graham", "buffett")


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _strings(v)


def test_reader_facing_text_has_no_em_dash_and_no_author_names():
    rows = _mature_dividend_payer()
    f, analysis = _analysis(rows)
    texts = list(_strings(ws.TEMPLATES)) + list(_strings(ws.statement_lines(rows)))
    texts += [ws._NO_FCFF, ws._NO_ROIC, ws._NO_DIVIDEND, ws._NO_BOOK]
    texts += [ws.answer_key("fcff_growth_return", {**PG, **c})["reason"] for c in (
        {"stableCostOfCapital": 0.0392}, {"stableReturn": 0.0392 / 0.95},
        {"marginToday": -0.1, "targetMargin": -0.1}, {"years": 0}, {"extra": 1})]
    for t in ws.worksheet_payload(f, analysis, rows)["templates"]:
        texts += list(_strings({k: v for k, v in t.items() if k not in ("assumptions", "rows")}))
    for s in texts:
        assert "\u2014" not in s, s
        assert not any(name in s.lower() for name in _AUTHORS), s
        assert " - " not in s, s   # a shown minus is U+2212, never a hyphen
