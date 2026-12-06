"""Stress shocks (dcf_stress.py): recession years, company and industry shocks by
hand, macro levels from a market-data fixture, the yield-curve probability against
its published table, default scenarios and expected value.

Network-free and uses in-memory SQLite only. Run:  cd backend && python -m pytest test_dcf_stress.py -q
"""
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(__file__))

import pytest  # noqa: E402
from pytest import approx  # noqa: E402

import dcf_stress as ds  # noqa: E402
from marketdata.schema import ensure_external_schema  # noqa: E402


def _row(year, rev, op, ni=None, eq=None, date=None, **extra):
    return {"Calendar Year": year, "Date": date or f"{year}-12-31", "Revenue": rev,
            "Operating Income": op, "Net Income": ni, "Total Stockholders Equity": eq, **extra}


ROWS = [
    _row(2010, 100.0, 20.0, 10.0, 100.0),
    _row(2007, 100.0, 20.0, 10.0, 100.0),
    _row(2008, 90.0, 9.0, 3.0, 100.0),
    _row(2009, 81.0, 12.15, 8.1, 90.0),
    _row(2019, 200.0, 40.0, 20.0, 200.0),
    _row(2020, 150.0, 15.0, -5.0, 180.0),
    _row(2021, 210.0, 42.0, 21.0, 200.0),
]


# ── Recession years ─────────────────────────────────────────────────────────

def test_recession_years_default_bands():
    assert ds.recession_years(ROWS) == [2007, 2008, 2009, 2020]


def test_recession_years_use_the_fiscal_period_end():
    rows = [_row(2009, 1, 1, date="2009-06-30"), _row(2010, 1, 1, date="2010-06-30"),
            _row(2020, 1, 1, date="2020-01-31"), _row(2021, 1, 1, date="2021-01-31")]
    # FY to June 2010 starts 1 July 2009, the day after the trough month ends;
    # FY to January 2020 ends the day before the February 2020 peak.
    assert ds.recession_years(rows) == [2009, 2021]


def test_recession_years_take_given_bands():
    bands = [{"start": "2001-03-01", "end": "2001-12-01"}]
    assert ds.recession_years(ROWS, bands) == []
    assert ds.recession_years([_row(2001, 1, 1)], bands) == [2001]


# ── Company shocks ──────────────────────────────────────────────────────────

def test_company_shocks_by_hand():
    out = ds.company_shocks(ROWS, ds.recession_years(ROWS))
    by = {y["year"]: y for y in out["years"]}
    assert by[2008] == {"year": 2008, "revenueChange": -0.1, "operatingMargin": 0.1,
                        "marginChange": -0.1, "roe": 0.03}
    assert by[2009]["revenueChange"] == -0.1 and by[2009]["marginChange"] == 0.05
    assert by[2009]["roe"] == 0.09
    assert by[2020]["revenueChange"] == -0.25 and by[2020]["roe"] == approx(-0.0278, abs=1e-4)
    # 2007 has no prior year on file: no change figures, never a guess.
    assert by[2007]["revenueChange"] is None and by[2007]["marginChange"] is None
    assert by[2007]["operatingMargin"] == 0.2
    w = out["worst"]
    assert w["revenueChange"] == {"value": -0.25, "year": 2020}
    assert w["operatingMargin"] == {"value": 0.1, "year": 2008}
    assert w["roe"]["year"] == 2020
    assert out["available"] is True and out["source"]


def test_company_with_no_row_in_any_recession_year():
    rows = [_row(y, 100.0, 10.0, 5.0, 50.0) for y in range(2012, 2016)]
    years = ds.recession_years(rows)
    assert years == []
    out = ds.company_shocks(rows, years)
    assert out["available"] is False and out["reason"]
    assert all(v["value"] is None for v in out["worst"].values())
    missing = ds.company_shocks(rows, [2008, 2009])
    assert missing["missingYears"] == [2008, 2009] and missing["available"] is False


def test_negative_equity_gives_no_roe():
    out = ds.company_shocks([_row(2007, 100.0, 10.0), _row(2008, 90.0, 9.0, 5.0, -10.0)], [2008])
    assert out["years"][0]["roe"] is None


# ── Industry shocks ─────────────────────────────────────────────────────────

def _fin_conn():
    c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE tickers (ticker TEXT, industry TEXT)")
    c.execute('CREATE TABLE financials (Ticker TEXT, "Calendar Year" INTEGER, "Revenue" REAL, '
              '"Operating Income" REAL, "Net Income" REAL, "Total Stockholders Equity" REAL, '
              '"Market Cap" REAL)')
    c.executemany("INSERT INTO tickers VALUES (?, ?)",
                  [("A", "Widgets"), ("B", "Widgets"), ("C", "Widgets"), ("D", "Other")])
    c.executemany("INSERT INTO financials VALUES (?, ?, ?, ?, ?, ?, ?)", [
        ("A", 2007, 100.0, 10.0, 5.0, 100.0, 1.0), ("A", 2008, 90.0, 9.0, 9.0, 100.0, 1.0),
        ("B", 2007, 200.0, 40.0, 5.0, 100.0, 1.0), ("B", 2008, 160.0, 16.0, 8.0, 80.0, 1.0),
        ("C", 2007, 50.0, 5.0, 5.0, 100.0, 1.0), ("C", 2008, 55.0, 2.75, -1.0, 50.0, 1.0),
        ("D", 2007, 10.0, 1.0, 1.0, 10.0, 1.0), ("D", 2008, 1.0, -5.0, -9.0, 10.0, 1.0),
    ])
    return c


def test_industry_shocks_by_hand():
    # A: -10%, 10%, 0, 9%;  B: -20%, 10%, -10 pts, 10%;  C: +10%, 5%, -5 pts, -2%.
    out = ds.industry_shocks(_fin_conn(), "Widgets", [2008, 2009])
    y08, y09 = out["years"]
    assert y08["revenueChange"] == -0.1 and y08["operatingMargin"] == 0.1
    assert y08["marginChange"] == -0.05 and y08["roe"] == 0.09
    assert y08["companies"] == 3 and y08["counts"]["roe"] == 3
    assert y09["companies"] == 0 and y09["revenueChange"] is None
    assert out["worst"]["revenueChange"] == {"value": -0.1, "year": 2008}
    assert out["available"] is True


def test_industry_shocks_missing_data():
    assert ds.industry_shocks(_fin_conn(), None, [2008])["available"] is False
    assert ds.industry_shocks(_fin_conn(), "Other", [2008])["available"] is False  # one company
    broken = ds.industry_shocks(sqlite3.connect(":memory:"), "Widgets", [2008])
    assert broken["available"] is False and broken["reason"]


# ── Market series ───────────────────────────────────────────────────────────

def _mkt_conn(with_3mo=False):
    c = sqlite3.connect(":memory:")
    ensure_external_schema(c)
    rows = [("DGS10", "2008-06-02", 4.0), ("DGS10", "2008-10-01", 3.5),
            ("DGS10", "2025-11-03", 4.0), ("DGS10", "2026-11-02", 4.9),
            ("BAA10Y", "2008-12-01", 6.0), ("BAA10Y", "2026-11-02", 1.6),
            ("BAMLH0A0HYM2", "2023-09-12", 4.0), ("BAMLH0A0HYM2", "2026-11-02", 3.0),
            ("ERP_IMPLIED", "2019-12-01", 0.045), ("ERP_IMPLIED", "2020-12-01", 0.05),
            ("ERP_IMPLIED", "2026-06-01", 0.038)]
    if with_3mo:
        rows.append(("DGS3MO", "2026-11-02", 3.9))
    c.executemany("INSERT INTO macro_series (series_id, date, value) VALUES (?, ?, ?)", rows)
    return c


def test_macro_shocks_levels_and_peaks():
    m = ds.macro_shocks(_mkt_conn())
    t = m["tenYearTreasury"]
    assert t["today"] == {"value": 0.049, "date": "2026-11-02"}
    assert t["recessionPeak"]["value"] == 0.04 and t["change"] == approx(-0.009)
    assert t["largestYearRise"]["value"] == approx(0.009)
    assert m["baaSpread"]["change"] == approx(0.044)
    hy = m["highYieldSpread"]
    assert hy["today"]["value"] == 0.03 and hy["recessionPeak"] is None and hy["reason"]
    erp = m["impliedEquityPremium"]
    assert erp["recessionPeak"]["value"] == 0.05 and erp["change"] == approx(0.012)


def test_macro_shocks_with_no_database():
    m = ds.macro_shocks(sqlite3.connect(":memory:"))
    for v in m.values():
        assert v["today"] is None and v["reason"]


# ── Indicators ──────────────────────────────────────────────────────────────

@pytest.mark.parametrize("spread, pct", [(3.0, 0.8), (1.0, 12.2), (0.0, 29.7),
                                         (-1.0, 54.0), (-2.0, 76.8)])
def test_probability_formula_against_the_published_table(spread, pct):
    assert ds.recession_probability(spread) * 100 == approx(pct, abs=0.1)


def test_indicators_without_the_3_month_series():
    out = ds.indicators(_mkt_conn(), None)
    p = out["recessionProbability"]
    assert p["value"] is None and "DGS3MO" in p["reason"]
    assert out["company"]["reasons"]["all"]
    assert out["equityPremiumHistory"] == {"min": 0.038, "median": 0.045, "max": 0.05, "count": 3}


def test_indicators_with_the_3_month_series_and_company_figures():
    latest = {"Calendar Year": 2025, "Operating Cash Flow": 500.0, "Interest Expense": 50.0,
              "Total Debt": 1000.0}
    out = ds.indicators(_mkt_conn(with_3mo=True), latest)
    p = out["recessionProbability"]
    assert p["month"] == "2026-11" and p["spread"] == approx(1.0)
    assert p["value"] == approx(0.122, abs=0.001)
    c = out["company"]
    assert (c["cashFromOperations"], c["interestExpense"], c["totalDebt"]) == (500.0, 50.0, 1000.0)
    assert c["cashToInterest"] == 10.0 and c["debtToCash"] == 2.0 and c["fiscalYear"] == 2025


def test_zero_interest_against_debt_is_missing():
    c = ds.indicators(None, {"Calendar Year": 2025, "Operating Cash Flow": 5.0,
                             "Interest Expense": 0.0, "Total Debt": 10.0})["company"]
    assert c["interestExpense"] is None and c["cashToInterest"] is None
    assert c["reasons"]["interestExpense"]


# ── Scenarios ───────────────────────────────────────────────────────────────

IDS = ["base", "company_recession", "industry_recession", "higher_rates", "credit_squeeze",
       "shorter_advantage", "custom"]


def test_default_scenarios_use_the_measured_numbers():
    company = ds.company_shocks(ROWS, ds.recession_years(ROWS))
    industry = ds.industry_shocks(_fin_conn(), "Widgets", [2008, 2009])
    sc = {s["id"]: s for s in ds.default_scenarios(company, industry, ds.macro_shocks(_mkt_conn()),
                                                   company_margin=0.25)}
    assert list(sc) == IDS
    for s in sc.values():
        assert set(s["shocks"]) == set(ds.SHOCK_KEYS)
        assert all("—" not in t for t in s["sources"].values())
    assert all(v is None for v in sc["base"]["shocks"].values())
    cr = sc["company_recession"]["shocks"]
    assert cr["revenueChange"] == -0.25 and cr["marginToday"] == 0.1
    assert cr["marginRecoveryYears"] == 3 and cr["roeLevel"] == approx(-0.0278, abs=1e-4)
    assert cr["failureProbabilityStep"] == 1
    assert "2020" in sc["company_recession"]["sources"]["revenueChange"]
    ir = sc["industry_recession"]["shocks"]
    # The company's 25% margin moved by the industry's median -5 point change.
    assert ir["revenueChange"] == -0.1 and ir["marginToday"] == 0.2 and ir["roeLevel"] is None
    assert ir["marginRecoveryYears"] == 3
    # Recession-high yield is below today's, so the largest one-year rise is used.
    assert sc["higher_rates"]["shocks"]["riskFreeChange"] == approx(0.009)
    assert "twelve-month" in sc["higher_rates"]["sources"]["riskFreeChange"]
    cs = sc["credit_squeeze"]["shocks"]
    assert cs["defaultSpreadChange"] == approx(0.044) and cs["equityPremiumChange"] == approx(0.012)
    assert sc["shorter_advantage"]["shocks"]["growthYearsFactor"] == 0.5
    assert sc["custom"]["available"] is True


def test_industry_margin_needs_the_company_margin():
    industry = ds.industry_shocks(_fin_conn(), "Widgets", [2008])
    row = {s["id"]: s for s in ds.default_scenarios(None, industry, None)}["industry_recession"]
    assert row["available"] is True and row["shocks"]["marginToday"] is None
    assert row["shocks"]["revenueChange"] == -0.1 and row["sources"]["marginToday"]


def test_default_scenarios_with_missing_data():
    rows = [_row(y, 100.0, 10.0) for y in range(2012, 2016)]
    company = ds.company_shocks(rows, ds.recession_years(rows))
    sc = {s["id"]: s for s in ds.default_scenarios(company, None, ds.macro_shocks(None))}
    assert list(sc) == IDS
    for sid in ("company_recession", "industry_recession", "higher_rates", "credit_squeeze"):
        assert sc[sid]["available"] is False and sc[sid]["reason"]
        assert all(v is None for v in sc[sid]["shocks"].values())
    assert sc["base"]["available"] and sc["shorter_advantage"]["available"]


# ── Expected value ──────────────────────────────────────────────────────────

def test_expected_value_by_hand():
    out = ds.expected_value([100.0, 80.0, 50.0], [0.5, 0.3, 0.2])
    assert out == {"applicable": True, "value": 84.0, "probabilitySum": 1.0}
    # A scenario with no value counts only when its probability is 0.
    assert ds.expected_value([100.0, None], [1.0, 0.0])["value"] == 100.0
    assert ds.expected_value([100.0, 80.0], [0.5, 0.5005])["applicable"] is True


@pytest.mark.parametrize("values, probs", [
    ([100.0, 80.0], [0.5, 0.4]),          # sums to 90%
    ([100.0, 80.0], [1.2, -0.2]),         # outside 0 to 1
    ([100.0, None], [0.8, 0.2]),          # a weighted scenario with no value
    ([100.0, 80.0], [0.5, None]),         # a missing probability
    ([100.0], [0.5, 0.5]),                # lengths differ
    ([], []),
])
def test_expected_value_refusals(values, probs):
    out = ds.expected_value(values, probs)
    assert out["applicable"] is False and out["reason"]


# ── Stress table (apply_shocks, story_as_lab, stress_table, build_stress) ───
# The table re-prices the page's own forecast through the DCF lab, so these
# tests use the lab's fixtures (test_dcf_lab.py) and its hand arithmetic.

import copy  # noqa: E402

import dcf_lab as dl  # noqa: E402
import individualanalysis as ia  # noqa: E402
from story_dcf import build_story_forecast  # noqa: E402
from valuation.lab import LabInputs  # noqa: E402
from valuation.story import StoryInputs, TEN_YEAR_DEFAULT_RATE  # noqa: E402
from test_dcf_lab import _by_hand, _latest, _loss_maker, _model  # noqa: E402
from test_damodaran_models import _mature_dividend_payer, _profitable_fast_grower  # noqa: E402
from test_equity_engines import _bank  # noqa: E402

LAB_FIXTURES = (_mature_dividend_payer, _profitable_fast_grower, _loss_maker)
# A plain two-stage case at one flat cost of capital, so a shock can be checked
# against the hand loop of test_dcf_lab.py.
FLAT = dict(high_years=6, fade_years=0, revenue_growth=0.08, stable_growth=0.03,
            margin_today=0.15, target_margin=0.20, tax_rate=0.25, return_on_capital=0.18,
            stable_return=0.12, wacc=0.085)


def _setup(make=_mature_dividend_payer):
    rows = make()
    f, latest = _model(rows), _latest(rows)
    return rows, f, latest, dl.lab_defaults(f, latest)["inputs"]


def _value(f, latest, lab):
    return dl.build_lab_forecast(f, latest, lab)["intrinsicPerShare"]


def _scenarios(**custom):
    sc = ds.default_scenarios(None, None, None)
    sc[-1]["shocks"].update(custom)
    return sc


def _cells(table, sid):
    return next(r for r in table["scenarios"] if r["id"] == sid)["cells"]


# base row = each method's page value, to the cent

@pytest.mark.parametrize("make", LAB_FIXTURES)
def test_base_row_equals_each_methods_page_value(make):
    rows, f, latest, _ = _setup(make)
    lab, story = LabInputs(target_margin=0.25, high_years=8), StoryInputs(target_margin=0.22)
    t = ds.stress_table(f, latest, {}, scenarios=_scenarios(), lab=lab, story=story)
    base = _cells(t, "base")
    assert base["model"]["value"] == f["intrinsicPerShare"]
    assert base["yourNumbers"]["value"] == dl.build_lab_forecast(f, latest, lab)["intrinsicPerShare"]
    assert base["story"]["value"] == build_story_forecast(f, latest, story)["intrinsicPerShare"]
    assert base["eva"]["value"] == f["eva"]["intrinsicPerShare"]
    rev = f.get("reverseDcf") or {}
    assert base["priceGrowth"]["value"] == rev.get("impliedGrowth")
    assert base["priceGrowth"]["unit"] == "rate"
    assert all(c["changeFromBase"] in (0.0, None) for c in base.values())
    assert [m["id"] for m in t["methods"]] == ["model", "yourNumbers", "story", "eva", "priceGrowth"]


def test_methods_that_do_not_apply_are_left_out():
    _, f, latest, _ = _setup()
    t = ds.stress_table(f, latest, {}, scenarios=_scenarios())
    assert [m["id"] for m in t["methods"]] == ["model", "eva", "priceGrowth"]
    out = ds.stress_table({"applicable": False, "notApplicableReason": "Banks use equity models."},
                          latest, {}, scenarios=_scenarios())
    assert out == {"applicable": False, "reason": "Banks use equity models."}


def _equity_analysis():
    rows = _bank()
    kw = dict(beta=1.1, rf=0.042, erp=0.046, price=24.0)
    return rows, {"dividendDiscount": ia._dividend_discount_model(rows, **kw),
                  "fcfeRegulatory": ia._fcfe_regulatory_capital(rows, **kw),
                  "residualIncome": ia._residual_income(rows, **kw)}


EQUITY = (("dividend", "dividendDiscount", "dividend"), ("bankFcfe", "fcfeRegulatory", "fcfe"),
          ("excessReturn", "residualIncome", "excessReturn"))


def test_equity_base_row_equals_each_page_value_and_shocks_move_it():
    rows, analysis = _equity_analysis()
    before = copy.deepcopy(analysis)
    sc = _scenarios(riskFreeChange=0.01, roeLevel=0.04)
    t = ds.stress_table({"applicable": False, "notApplicableReason": "Lenders use equity models."},
                        _latest(rows), analysis, scenarios=sc)
    ids = [m["id"] for m in t["methods"]]
    base, custom = _cells(t, "base"), _cells(t, "custom")
    for mid, key, _ in EQUITY:
        if (analysis[key] or {}).get("applicable") is not True:
            assert mid not in ids
            continue
        assert base[mid]["value"] == analysis[key]["intrinsicPerShare"]
        assert custom[mid]["value"] < base[mid]["value"], mid
    assert ids and analysis == before
    # Shocks the equity models do not read leave the value where it was.
    t2 = ds.stress_table({"applicable": False}, _latest(rows), analysis,
                         scenarios=_scenarios(revenueChange=-0.3))
    for mid in ids:
        c = _cells(t2, "custom")[mid]
        assert c["value"] == _cells(t2, "base")[mid]["value"] and c["note"] == ds._EQUITY_NO_SHOCK


def test_equity_body_by_hand():
    inputs = {"riskFree": 0.04, "equityPremium": 0.05, "stableGrowth": 0.03}
    assert ds.equity_body("fcfe", inputs, {"revenueChange": -0.1}) == {}
    assert ds.equity_body("fcfe", inputs, {"riskFreeChange": 0.01, "roeLevel": 0.06}) == {
        "riskFree": 0.05, "returnOnEquity": 0.06, "stableGrowth": 0.03}
    notes = []
    assert ds.equity_body("dividend", inputs, {"roeLevel": 0.06}, notes) == {} and notes
    notes = []
    assert ds.equity_body("excessReturn", inputs, {"roeLevel": -0.02}, notes) == {} and notes
    low = ds.equity_body("excessReturn", inputs, {"riskFreeChange": -0.02})
    assert low["riskFree"] == approx(0.02) and low["stableGrowth"] == approx(0.02)


# each shock by hand

def test_no_shocks_return_the_base_unchanged():
    _, _, _, d = _setup()
    base = LabInputs(**FLAT)
    assert ds.apply_shocks(base, {}, defaults=d) is base
    assert ds.apply_shocks(base, {k: None for k in ds.SHOCK_KEYS}, defaults=d) is base


def test_revenue_shock_matches_hand_arithmetic():
    _, f, latest, d = _setup()
    e = f["engineInputs"]
    lab = ds.apply_shocks(LabInputs(**FLAT), {"revenueChange": -0.10}, defaults=d)
    assert lab.base_revenue == approx(e["baseRevenue"] * 0.9)
    want = _by_hand({**e, "baseRevenue": e["baseRevenue"] * 0.9}, n=6, g=0.08, g_s=0.03, m0=0.15,
                    mt=0.20, tax=0.25, roic=0.18, ronic=0.12, w=0.085)
    assert _value(f, latest, lab) == approx(want, abs=0.01)
    assert _value(f, latest, lab) < _value(f, latest, LabInputs(**FLAT))


def test_margin_shock_matches_hand_arithmetic_and_recovery_costs_less():
    _, f, latest, d = _setup()
    e = f["engineInputs"]
    recover = ds.apply_shocks(LabInputs(**FLAT), {"marginToday": 0.05, "marginRecoveryYears": 3},
                              defaults=d)
    assert recover.margin_today == 0.05 and recover.margin_years == 3
    want = _by_hand(e, n=6, g=0.08, g_s=0.03, m0=0.05, mt=0.20, tax=0.25, roic=0.18, ronic=0.12,
                    w=0.085, margin_years=3)
    v_recover = _value(f, latest, recover)
    assert v_recover == approx(want, abs=0.01)
    stays = ds.apply_shocks(LabInputs(**{**FLAT, "target_margin": 0.05}), {"marginToday": 0.05},
                            defaults=d)
    assert v_recover > _value(f, latest, stays)
    assert v_recover < _value(f, latest, LabInputs(**FLAT))


def test_margin_recovery_is_clamped_and_needs_forecast_years():
    _, _, _, d = _setup()
    notes = []
    lab = ds.apply_shocks(LabInputs(**FLAT), {"marginToday": 0.05, "marginRecoveryYears": 9},
                          defaults=d, notes=notes)
    assert lab.margin_years == 6 and notes
    notes = []
    one = LabInputs(high_years=0, fade_years=0)
    assert ds.apply_shocks(one, {"marginToday": 0.05, "marginRecoveryYears": 3},
                           defaults=d, notes=notes) is one
    assert "no forecast years" in notes[0]


def test_higher_risk_free_rate_lowers_the_value():
    _, f, latest, d = _setup()
    lab = ds.apply_shocks(LabInputs(), {"riskFreeChange": 0.01}, defaults=d)
    assert lab.risk_free == approx(d["riskFree"] + 0.01)
    assert _value(f, latest, lab) < f["intrinsicPerShare"]
    # The site's cost of capital at the new rate: compute_wacc with rf + 0.01.
    e = f["engineInputs"]
    run = dl.build_lab_forecast(f, latest, lab)
    want, _ = ia.compute_wacc(latest, e["beta"], d["riskFree"] + 0.01, e["equityPremium"], e["tax"],
                              lease_debt=e["leaseDebt"] or 0.0)
    assert run["labChecks"]["costOfCapital"]["wacc"] == round(want, 4)
    erp = ds.apply_shocks(LabInputs(), {"equityPremiumChange": 0.02}, defaults=d)
    assert erp.equity_premium == approx(d["equityPremium"] + 0.02)
    assert _value(f, latest, erp) < f["intrinsicPerShare"]


def test_flat_cost_of_capital_takes_the_stated_formula():
    _, _, _, d = _setup()
    base = LabInputs(**FLAT, debt_weight=0.3, beta=1.2, marginal_tax=0.25)
    lab = ds.apply_shocks(base, {"riskFreeChange": 0.01, "equityPremiumChange": 0.02,
                                 "defaultSpreadChange": 0.015}, defaults=d)
    assert lab.wacc == approx(0.085 + 0.01 + 0.7 * 1.2 * 0.02 + 0.3 * 0.015 * 0.75, abs=1e-12)
    assert lab.risk_free is None and lab.cost_of_debt is None


def test_spread_shock_raises_the_cost_of_debt():
    _, f, latest, d = _setup()
    base = LabInputs(debt_weight=0.4)
    lab = ds.apply_shocks(base, {"defaultSpreadChange": 0.02, "riskFreeChange": 0.01}, defaults=d)
    assert lab.cost_of_debt == approx(d["costOfDebt"] + 0.03)
    assert _value(f, latest, lab) < _value(f, latest, base)


def test_a_lower_risk_free_rate_pulls_stable_growth_down():
    _, _, _, d = _setup()
    notes = []
    lab = ds.apply_shocks(LabInputs(stable_growth=0.03, risk_free=0.04), {"riskFreeChange": -0.03},
                          defaults=d, notes=notes)
    assert lab.risk_free == approx(0.01) and lab.stable_growth == approx(0.01) and notes


def test_halving_the_growth_years_equals_the_lab_with_half_the_years():
    _, f, latest, d = _setup(_profitable_fast_grower)
    e = f["engineInputs"]
    lab = ds.apply_shocks(LabInputs(), {"growthYearsFactor": 0.5}, defaults=d)
    half = (int(e["nHigh"] * 0.5 + 0.5), int(e["nTransition"] * 0.5 + 0.5))
    assert (lab.high_years, lab.fade_years) == half
    want = _value(f, latest, LabInputs(high_years=half[0], fade_years=half[1]))
    t = ds.stress_table(f, latest, {}, scenarios=ds.default_scenarios(None, None, None))
    assert _cells(t, "shorter_advantage")["model"]["value"] == want
    assert want != f["intrinsicPerShare"]


def test_failure_step_moves_one_rating_class_only_when_failure_is_carried():
    _, _, _, d = _setup()
    bbb, bb = TEN_YEAR_DEFAULT_RATE["BBB"], TEN_YEAR_DEFAULT_RATE["BB"]
    lab = ds.apply_shocks(LabInputs(failure_probability=bbb), {"failureProbabilityStep": 1}, defaults=d)
    assert lab.failure_probability == bb
    between = ds.apply_shocks(LabInputs(failure_probability=0.05), {"failureProbabilityStep": 1},
                              defaults=d)
    assert between.failure_probability == bb
    notes = []
    none = LabInputs()
    assert ds.apply_shocks(none, {"failureProbabilityStep": 1}, defaults=d, notes=notes) is none
    assert notes
    notes = []
    worst = LabInputs(failure_probability=0.6)
    assert ds.apply_shocks(worst, {"failureProbabilityStep": 1}, defaults=d, notes=notes) is worst
    assert notes


def test_every_shock_stays_inside_the_lab_bounds():
    _, _, _, d = _setup()
    notes = []
    lab = ds.apply_shocks(LabInputs(**FLAT), {"marginToday": -9.0, "growthYearsFactor": 9.0},
                          defaults=d, notes=notes)
    assert lab.margin_today == dl.BOUNDS["marginToday"][0]
    assert lab.high_years == dl.BOUNDS["highGrowthYears"][1]
    assert len(notes) >= 2
    flat = ds.apply_shocks(LabInputs(wacc=0.45), {"riskFreeChange": 0.2}, defaults=d)
    assert flat.wacc == dl.BOUNDS["wacc"][1]


# story through the lab

@pytest.mark.parametrize("make", (_mature_dividend_payer, _profitable_fast_grower))
@pytest.mark.parametrize("story", (
    StoryInputs(), StoryInputs(target_margin=0.25, sales_to_capital=2.0),
    StoryInputs(failure_probability=0.1, distress_proceeds=50.0, stages=2),
    StoryInputs(stages=1, target_margin=0.2), StoryInputs(growth_years=8, fade_years=3)))
def test_story_as_lab_prices_the_story(make, story):
    _, f, latest, _ = _setup(make)
    sf = build_story_forecast(f, latest, story)
    lf = dl.build_lab_forecast(f, latest, ds.story_as_lab(sf))
    assert lf["intrinsicPerShare"] == approx(sf["intrinsicPerShare"], abs=0.02)


def test_story_with_no_stable_return_runs_on_the_story_model():
    # The loss maker is on sales to capital: its story drops the model's stable
    # return, which a lab input cannot do, so the table clears it on the model.
    _, f, latest, _ = _setup(_loss_maker)
    sf = build_story_forecast(f, latest, StoryInputs())
    assert sf["assumptions"]["stableRoic"] is None
    v = ds._run_lab(f, latest, ds.story_as_lab(sf), ds.story_model(f, sf))
    assert v["valuePerShare"] == sf["intrinsicPerShare"]


# scenarios, probabilities, payload

def test_unavailable_and_empty_scenarios_have_no_values():
    _, f, latest, _ = _setup()
    t = ds.stress_table(f, latest, {}, scenarios=ds.default_scenarios(None, None, None))
    comp = _cells(t, "company_recession")
    assert all(c["value"] is None and c["note"] for c in comp.values())
    custom = _cells(t, "custom")
    assert all(c["value"] is None and c["note"] == ds._NO_SHOCK for c in custom.values())


def test_scenario_cells_carry_value_and_change():
    _, f, latest, _ = _setup()
    t = ds.stress_table(f, latest, {}, scenarios=_scenarios(revenueChange=-0.1))
    c = _cells(t, "custom")
    assert c["model"]["value"] < f["intrinsicPerShare"]
    assert c["model"]["changeFromBase"] == round(c["model"]["value"] - f["intrinsicPerShare"], 2)
    assert c["eva"]["value"] < f["eva"]["intrinsicPerShare"]
    # Less revenue today, so the price needs more growth.
    assert c["priceGrowth"]["value"] > f["reverseDcf"]["impliedGrowth"]


def test_no_usable_price_gives_no_growth_with_a_note():
    _, f, latest, _ = _setup()
    g = copy.deepcopy(f)
    g["priceComparison"] = {"applicable": False, "reason": "The price is in another currency."}
    t = ds.stress_table(g, latest, {}, scenarios=_scenarios(revenueChange=-0.1))
    for sid in ("base", "custom"):
        cell = _cells(t, sid)["priceGrowth"]
        assert cell["value"] is None and cell["note"]


def test_probabilities_give_the_expected_value_by_hand():
    _, f, latest, _ = _setup()
    t = ds.stress_table(f, latest, {}, scenarios=_scenarios(revenueChange=-0.1),
                        probabilities={"base": 0.6, "custom": 0.4, "shorter_advantage": 0.0})
    base, custom = _cells(t, "base")["model"]["value"], _cells(t, "custom")["model"]["value"]
    assert t["expected"]["model"]["value"] == round(0.6 * base + 0.4 * custom, 2)
    assert t["probabilitySum"] == 1.0
    assert t["expected"]["priceGrowth"]["applicable"] is False


@pytest.mark.parametrize("probs", ({"base": 0.6, "custom": 0.3}, {"base": 0.5, "nowhere": 0.5},
                                   {"base": 0.5, "company_recession": 0.5}))
def test_probabilities_that_do_not_work_are_refused(probs):
    _, f, latest, _ = _setup()
    t = ds.stress_table(f, latest, {}, scenarios=_scenarios(revenueChange=-0.1), probabilities=probs)
    assert t["expected"]["model"]["applicable"] is False and t["expected"]["model"]["reason"]
    assert ds.stress_table(f, latest, {}, scenarios=_scenarios())["expected"] is None


def test_build_stress_without_connections_and_with_reader_edits():
    rows, f, latest, _ = _setup()
    analysis = {"forecast": f, "industry": "Widgets"}
    before_f, before_a, before_rows = copy.deepcopy(f), copy.deepcopy(analysis), copy.deepcopy(rows)
    body = {"lab": {"targetMargin": 0.25}, "story": {"targetMargin": 0.22},
            "shocks": {"custom": {"revenueChange": -0.2}, "base": {"revenueChange": -0.5},
                       "company_recession": {"marginToday": 0.05}},
            "probabilities": {"base": 0.5, "custom": 0.5}}
    out = ds.build_stress(f, latest, analysis, rows, None, None, body=body)
    assert out["applicable"] is True and out["note"] == ds.STRESS_NOTE
    assert out["shockSources"]["industry"]["available"] is False
    assert out["indicators"]["recessionProbability"]["reason"]
    t = out["table"]
    assert _cells(t, "base")["model"]["value"] == f["intrinsicPerShare"]       # base takes no edits
    custom = next(r for r in t["scenarios"] if r["id"] == "custom")
    assert custom["sources"]["revenueChange"] == "Your number."
    assert custom["cells"]["model"]["value"] < f["intrinsicPerShare"]
    comp = next(r for r in t["scenarios"] if r["id"] == "company_recession")
    assert comp["available"] is True and comp["cells"]["model"]["value"] is not None
    assert t["expected"]["model"]["applicable"] is True
    assert {m["id"] for m in t["methods"]} >= {"model", "yourNumbers", "story"}
    assert f == before_f and analysis == before_a and rows == before_rows


def test_build_stress_reads_the_financials_connection():
    rows, f, latest, _ = _setup()
    conn = sqlite3.connect(":memory:")
    conn.execute('CREATE TABLE financials (Ticker TEXT, "Calendar Year" TEXT, "Revenue" REAL, '
                 '"Operating Income" REAL, "Net Income" REAL, "Total Stockholders Equity" REAL, '
                 '"Market Cap" REAL)')
    conn.execute("CREATE TABLE tickers (ticker TEXT, industry TEXT)")
    out = ds.build_stress(f, latest, {"industry": "Widgets"}, rows, None, conn, body={})
    assert out["shockSources"]["industry"]["available"] is False
    assert out["shockSources"]["industry"]["industry"] == "Widgets"
    assert out["recessionYears"] == ds.recession_years(rows)
    assert out["table"]["applicable"] is True


def test_stress_table_never_mutates_the_forecast():
    _, f, latest, _ = _setup()
    before = copy.deepcopy(f)
    ds.stress_table(f, latest, {}, scenarios=_scenarios(revenueChange=-0.1, riskFreeChange=0.01),
                    lab=LabInputs(high_years=12), story=StoryInputs(target_margin=0.3),
                    probabilities={"base": 1.0})
    assert f == before
