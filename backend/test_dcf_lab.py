"""DCF lab (valuation/lab.py, dcf_lab.py) and the /api/individual/{ticker}/dcf-lab routes.

The lab re-prices the page's forecast on a reader's own inputs: the same
engine, the same cost of capital function, a new dict every time. What these
tests lock:

  * an untouched lab is the model's own run, to the cent, on every stage shape;
  * each input, when given, is applied; each valuation rule keeps the model's
    number and names the rule;
  * the cost of capital the lab builds equals compute_wacc when no part is
    replaced, and the stated formula when one is;
  * a 14-year growth period, a shorter margin path, a liquidation end value
    and the failure adjustment match arithmetic written out here by hand;
  * the engine's new optional argument changes nothing when it is not given.

Network-free and DB-free: the route tests stub _story_base.

Run:  cd backend && python -m pytest test_dcf_lab.py -q
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "data"))

import copy  # noqa: E402

import pytest  # noqa: E402
from pytest import approx  # noqa: E402

import individualanalysis as ia  # noqa: E402
import dcf_lab as dl  # noqa: E402
from valuation import lab as L  # noqa: E402
from valuation.engines import STAGE_SHAPES, run_fcff_revenue  # noqa: E402
from valuation.lab import LabInputs  # noqa: E402
from test_damodaran_models import _mature_dividend_payer, _profitable_fast_grower, _NORMS, _row  # noqa: E402
import api  # noqa: E402,F401  (imported at collection, as test_story_dcf.py does)


def _model(rows):
    return ia.compute_forecast(rows, beta=1.0, rf=0.04, erp=0.05, price=20.0, industry_norms=_NORMS)


def _latest(rows):
    return sorted(rows, key=lambda r: int(r["Calendar Year"]))[-1]


def _loss_maker():
    """Growing revenue, negative operating margin: the sales-to-capital path."""
    rows, rev = [], 200.0
    for y in range(2019, 2026):
        rows.append(_row(y, rev, -0.20 * rev, equity=600.0, debt=100.0, cash=300.0,
                         **{"Weighted Average Shs Out Dil": 100.0}))
        rev *= 1.40
    return rows


FIXTURES = (_mature_dividend_payer, _profitable_fast_grower, _loss_maker)


def _lab(rows, **inputs):
    f = _model(rows)
    return f, dl.build_lab_forecast(f, _latest(rows), LabInputs(**inputs))


# ── an untouched lab is the model ────────────────────────────────────────────

@pytest.mark.parametrize("make", FIXTURES)
def test_untouched_lab_equals_the_page_value_to_the_cent(make):
    rows = make()
    f, lf = _lab(rows)
    assert f["applicable"] is True and lf.get("applicable") is not False
    assert lf["intrinsicPerShare"] == f["intrinsicPerShare"]
    assert lf["firmValue"] == f["firmValue"] and lf["equityValue"] == f["equityValue"]
    assert lf["rows"] == f["rows"]
    assert lf["pvExplicit"] == f["pvExplicit"] and lf["pvTerminal"] == f["pvTerminal"]
    assert lf["labChecks"]["modelValuePerShare"] == f["intrinsicPerShare"]
    assert all(c == {"status": "kept", "rule": L.RULE_MISSING} for c in lf["labChecks"]["inputs"].values())


@pytest.mark.parametrize("make", (_mature_dividend_payer, _profitable_fast_grower))
@pytest.mark.parametrize("stages", (1, 2, 3))
def test_each_stage_shape_equals_that_model_variant(make, stages):
    rows = make()
    f = _model(rows)
    variant = f["valuationSelection"]["stageVariants"][str(stages)]
    n_high, n_fade = STAGE_SHAPES[stages]
    lf = dl.build_lab_forecast(f, _latest(rows), LabInputs(high_years=n_high, fade_years=n_fade))
    if not variant["applicable"]:
        assert lf["applicable"] is False
        return
    assert lf["intrinsicPerShare"] == variant["intrinsicPerShare"]
    assert len(lf["rows"]) == n_high + n_fade


def test_lab_has_the_page_forecast_shape():
    rows = _mature_dividend_payer()
    f, lf = _lab(rows, target_margin=0.2)
    for key in ("assumptions", "rows", "years", "pvExplicit", "pvTerminal", "terminalValue",
                "firmValue", "equityValue", "intrinsicPerShare", "currentPrice", "marginOfSafety",
                "sensitivity", "waccBuild", "labChecks", "cash", "grossDebt"):
        assert key in lf
    assert lf["valuationSelection"] is None and lf["reverseDcf"] is None and lf["engineInputs"] is None
    assert lf["years"] == [f["baseYear"] + t for t in range(1, len(lf["rows"]) + 1)]
    assert set(lf["labChecks"]["inputs"]) == set(L.INPUT_NAMES)
    assert lf["marginOfSafety"] == approx((lf["intrinsicPerShare"] - 20.0) / 20.0, abs=1e-4)


def test_lab_never_mutates_the_cached_forecast():
    rows = _mature_dividend_payer()
    f = _model(rows)
    before = copy.deepcopy(f)
    dl.build_lab_forecast(f, _latest(rows), LabInputs(target_margin=0.2, high_years=14, wacc=0.09,
                                                      cash=5.0, end_value="liquidation",
                                                      liquidation_proceeds=100.0))
    dl.lab_defaults(f, _latest(rows))
    assert f == before


def test_legacy_engine_has_no_lab(monkeypatch):
    monkeypatch.setenv("VALUATION_ENGINE", "legacy")
    rows = _mature_dividend_payer()
    f = _model(rows)
    assert "engineInputs" not in f
    assert dl.build_lab_forecast(f, _latest(rows), LabInputs())["applicable"] is False
    assert dl.lab_defaults(f, _latest(rows))["applicable"] is False


def test_not_applicable_forecast_passes_its_reason_through():
    out = dl.build_lab_forecast({"applicable": False, "notApplicableReason": "FCFF is the wrong model."},
                                {}, LabInputs())
    assert out == {"applicable": False, "reason": "FCFF is the wrong model."}
    assert dl.build_lab_forecast(None, {}, LabInputs())["applicable"] is False


# ── every input applies ──────────────────────────────────────────────────────

APPLIED = (
    ("baseRevenue", dict(base_revenue=2000.0)), ("revenueGrowth", dict(revenue_growth=0.12)),
    ("highGrowthYears", dict(high_years=14)), ("fadeYears", dict(fade_years=8)),
    # With the stable return at the cost of capital, growth is worth nothing
    # (see the test below), so stable growth is tested with a return above it.
    ("stableGrowth", dict(stable_growth=0.01, stable_return=0.25)), ("marginToday", dict(margin_today=0.10)),
    ("targetMargin", dict(target_margin=0.22)), ("marginYears", dict(margin_years=2, target_margin=0.22)),
    ("taxRate", dict(tax_rate=0.30)), ("returnOnCapital", dict(return_on_capital=0.30)),
    ("salesToCapital", dict(sales_to_capital=3.0)), ("stableReturn", dict(stable_return=0.25)),
    ("wacc", dict(wacc=0.11)), ("riskFree", dict(risk_free=0.06)),
    ("equityPremium", dict(equity_premium=0.07)), ("beta", dict(beta=1.6)),
    ("costOfDebt", dict(cost_of_debt=0.12, debt_weight=0.3)), ("debtWeight", dict(debt_weight=0.5)),
    ("marginalTax", dict(marginal_tax=0.0, debt_weight=0.3)), ("cash", dict(cash=900.0)), ("debt", dict(debt=900.0)),
    ("minorityInterest", dict(minority_interest=300.0)), ("shares", dict(shares=250.0)),
    ("endValue", dict(end_value="liquidation", liquidation_proceeds=500.0)),
    ("liquidationProceeds", dict(end_value="liquidation", liquidation_proceeds=500.0)),
    ("failureProbability", dict(failure_probability=0.25)),
    ("distressProceeds", dict(failure_probability=0.25, distress_proceeds=400.0)),
    ("reinvestment", dict(reinvestment="salesToCapital", sales_to_capital=3.0)),
)


@pytest.mark.parametrize("name,inputs", APPLIED)
def test_each_input_is_applied_and_moves_the_value(name, inputs):
    rows = _mature_dividend_payer()
    f, lf = _lab(rows, **inputs)
    assert lf.get("applicable") is not False, name
    assert lf["labChecks"]["inputs"][name] == {"status": "applied", "rule": None}
    # The value with the other inputs of the case but without this one. The
    # fixture has almost no debt, so the debt inputs are tested at a 30% debt
    # weight; a sales-to-capital ratio switches the method by itself, so the
    # method switch is compared with the page value.
    alone = len(inputs) == 1 or name == "reinvestment"
    baseline = f if alone else dl.build_lab_forecast(f, _latest(rows), LabInputs(
        **{k: v for k, v in inputs.items() if L._NAMES[name] != k}))
    assert lf["intrinsicPerShare"] != baseline["intrinsicPerShare"], name


def test_stable_growth_is_worth_nothing_when_new_capital_earns_its_cost():
    # The reason the case above needs a higher return: at return = cost of
    # capital, the extra profit from growth is exactly paid for by reinvestment.
    rows = _mature_dividend_payer()
    values = {g: _lab(rows, wacc=0.09, stable_return=0.09, stable_growth=g)[1]["intrinsicPerShare"]
              for g in (0.0, 0.01, 0.02, 0.03)}
    assert max(values.values()) - min(values.values()) <= 0.01, values


def test_every_input_name_has_an_applied_case():
    assert {name for name, _ in APPLIED} == set(L.INPUT_NAMES)


def test_bridge_inputs_move_equity_one_for_one():
    rows = _mature_dividend_payer()
    f, lf = _lab(rows, cash=f_cash + 50.0) if (f_cash := _model(rows)["cash"]) is not None else (None, None)
    assert lf["equityValue"] == approx(f["equityValue"] + 50.0, abs=0.01)
    _, more_debt = _lab(rows, debt=f["grossDebt"] + 80.0)
    assert more_debt["equityValue"] == approx(f["equityValue"] - 80.0, abs=0.01)
    assert more_debt["firmValue"] == f["firmValue"]


# ── the rules a reader's number cannot break ─────────────────────────────────

def _kept(rows, name, rule, **inputs):
    f, lf = _lab(rows, **inputs)
    assert lf["labChecks"]["inputs"][name] == {"status": "kept", "rule": rule}, name
    return f, lf


def test_stable_growth_above_the_risk_free_rate_is_kept():
    rows = _mature_dividend_payer()
    f, lf = _kept(rows, "stableGrowth", L.RULE_STABLE_GROWTH_ABOVE_RF, stable_growth=0.0401)
    assert lf["intrinsicPerShare"] == f["intrinsicPerShare"]
    # A higher risk-free rate in the same request raises the cap with it.
    _, ok = _lab(rows, stable_growth=0.05, risk_free=0.06)
    assert ok["labChecks"]["inputs"]["stableGrowth"]["status"] == "applied"
    assert ok["assumptions"]["revenueGrowthTerminal"] == 0.05


def test_stable_return_that_cannot_fund_growth_is_kept():
    rows = _mature_dividend_payer()
    g = _model(rows)["engineInputs"]["gStable"]
    f, lf = _kept(rows, "stableReturn", L.RULE_RETURN_TOO_LOW, stable_return=g / 0.95)
    assert lf["intrinsicPerShare"] == f["intrinsicPerShare"]
    _, ok = _lab(rows, stable_return=g / 0.80)
    assert ok["labChecks"]["inputs"]["stableReturn"]["status"] == "applied"


def test_margin_at_100_percent_is_kept():
    rows = _mature_dividend_payer()
    f, lf = _kept(rows, "targetMargin", L.RULE_MARGIN_AT_100, target_margin=1.0)
    assert lf["intrinsicPerShare"] == f["intrinsicPerShare"]
    _kept(rows, "marginToday", L.RULE_MARGIN_AT_100, margin_today=1.2)


def test_margin_years_outside_the_period_are_kept():
    rows = _mature_dividend_payer()
    _kept(rows, "marginYears", L.RULE_MARGIN_YEARS, high_years=5, fade_years=0, margin_years=6)
    _kept(rows, "marginYears", L.RULE_ONE_STAGE, high_years=0, fade_years=0, margin_years=1)


def test_one_stage_reads_no_growth_no_target_margin_no_sales_to_capital():
    rows = _mature_dividend_payer()
    f = _model(rows)
    plain = dl.build_lab_forecast(f, _latest(rows), LabInputs(high_years=0, fade_years=0))
    lf = dl.build_lab_forecast(f, _latest(rows), LabInputs(
        high_years=0, fade_years=0, revenue_growth=0.5, target_margin=0.5, sales_to_capital=9.0))
    assert lf["intrinsicPerShare"] == plain["intrinsicPerShare"]
    for name in ("revenueGrowth", "targetMargin", "salesToCapital"):
        assert lf["labChecks"]["inputs"][name] == {"status": "kept", "rule": L.RULE_ONE_STAGE}


def test_a_flat_cost_of_capital_keeps_its_parts():
    rows = _mature_dividend_payer()
    f, lf = _lab(rows, wacc=0.09, risk_free=0.10, equity_premium=0.2, beta=3.0, cost_of_debt=0.3,
                 debt_weight=0.9, marginal_tax=0.5)
    _, flat = _lab(rows, wacc=0.09)
    assert lf["intrinsicPerShare"] == flat["intrinsicPerShare"]
    for name in ("riskFree", "equityPremium", "beta", "costOfDebt", "debtWeight", "marginalTax"):
        assert lf["labChecks"]["inputs"][name] == {"status": "kept", "rule": L.RULE_FLAT_WACC}
    assert all(r["wacc"] == 0.09 for r in flat["rows"]) and flat["labChecks"]["waccStable"] == 0.09


def test_liquidation_needs_forecast_years_and_proceeds_need_liquidation():
    rows = _mature_dividend_payer()
    _kept(rows, "endValue", L.RULE_LIQUIDATION_NEEDS_YEARS, high_years=0, fade_years=0,
          end_value="liquidation", liquidation_proceeds=10.0)
    f, lf = _kept(rows, "liquidationProceeds", L.RULE_NOT_LIQUIDATION, liquidation_proceeds=10.0)
    assert lf["intrinsicPerShare"] == f["intrinsicPerShare"]


def test_reinvestment_method_rules():
    payer, loser = _mature_dividend_payer(), _loss_maker()
    # Earnings method needs a positive return: a loss-maker has none.
    f, lf = _kept(loser, "reinvestment", L.RULE_NEEDS_RETURN, reinvestment="earnings")
    assert lf["intrinsicPerShare"] == f["intrinsicPerShare"]
    # A return on capital is not read on the sales-to-capital method.
    _kept(loser, "returnOnCapital", L.RULE_NOT_USED_ON_SALES_TO_CAPITAL, return_on_capital=0.2)
    # Sales to capital alone switches a profitable company onto that method.
    _, switched = _lab(payer, sales_to_capital=2.5)
    assert switched["assumptions"]["reinvestmentMethod"] == "salesToCapital"
    assert switched["assumptions"]["salesToCapital"] == 2.5
    # Named explicitly with the other method, the ratio is not used.
    _kept(payer, "salesToCapital", L.RULE_NOT_USED_ON_EARNINGS, reinvestment="earnings",
          sales_to_capital=2.5)


def test_unsolvable_numbers_are_not_applicable_not_an_error():
    rows = _mature_dividend_payer()
    _, lf = _lab(rows, target_margin=-0.5, margin_today=-0.5)
    assert lf["applicable"] is False and lf["reason"]
    _, low = _lab(rows, wacc=0.02, risk_free=0.10, stable_growth=0.05)   # flat rate keeps rf, so g stays capped
    assert low.get("applicable") is not False or low["reason"]


# ── cost of capital ──────────────────────────────────────────────────────────

@pytest.mark.parametrize("make", FIXTURES)
def test_cost_of_capital_equals_compute_wacc_when_no_part_is_replaced(make):
    rows = make()
    f, latest = _model(rows), _latest(rows)
    e = f["engineInputs"]
    wacc_of_beta = dl.wacc_factory_for(f, latest)(dict.fromkeys(L.WACC_PARTS))
    for beta in (None, 0.6, 0.8, 1.0, 1.3, 2.5):
        want, _ = ia.compute_wacc(latest, beta, e["riskFree"], e["equityPremium"], e["tax"],
                                  lease_debt=e["leaseDebt"] or 0.0)
        assert wacc_of_beta(beta) == want
    # New rates go into compute_wacc as its own arguments.
    parts = {**dict.fromkeys(L.WACC_PARTS), "riskFree": 0.07, "equityPremium": 0.03}
    want, _ = ia.compute_wacc(latest, 1.2, 0.07, 0.03, e["tax"], lease_debt=e["leaseDebt"] or 0.0)
    assert dl.wacc_factory_for(f, latest)(parts)(1.2) == want


def test_replaced_parts_recombine_by_the_stated_formula():
    rows = _mature_dividend_payer()
    f, latest = _model(rows), _latest(rows)
    parts = {**dict.fromkeys(L.WACC_PARTS), "costOfDebt": 0.08, "debtWeight": 0.30, "marginalTax": 0.25}
    got = dl.wacc_factory_for(f, latest)(parts)(1.0)
    cost_of_equity = 0.04 + 1.0 * 0.05
    assert got == approx(0.70 * cost_of_equity + 0.30 * 0.08 * (1 - 0.25), abs=1e-12)
    # Replacing a part with its own model value changes nothing material.
    _, c = ia.compute_wacc(latest, 1.0, 0.04, 0.05, f["engineInputs"]["tax"])
    same = {**dict.fromkeys(L.WACC_PARTS), "marginalTax": ia.MARGINAL_TAX_RATE}
    assert dl.wacc_factory_for(f, latest)(same)(1.0) == approx(c["wacc"], abs=1e-4)
    assert L.recombine_wacc(0.09, None, 0.21, 0.4) == 0.09 and L.recombine_wacc(0.09, 0.05, 0.21, 0.0) == 0.09


def test_cost_of_capital_view_reports_the_parts_in_use():
    rows = _mature_dividend_payer()
    _, lf = _lab(rows, risk_free=0.06, beta=1.5)
    view = lf["labChecks"]["costOfCapital"]
    assert view["riskFree"] == 0.06 and view["beta"] == 1.5 and view["flat"] is False
    assert view["costOfEquity"] == approx(0.06 + 1.5 * 0.05, abs=1e-4)
    assert lf["rows"][0]["wacc"] == view["wacc"]


# ── arithmetic by hand ───────────────────────────────────────────────────────

def _by_hand(e, *, n, g, g_s, m0, mt, tax, roic, ronic, w, margin_years=None, liquidation=None):
    """A two-stage FCFF value written out plainly: n high-growth years at one
    flat cost of capital w, reinvestment = next year's growth / return."""
    fade = n if margin_years is None else margin_years
    rev, df, pv, nopat = e["baseRevenue"], 1.0, 0.0, 0.0
    for t in range(1, n + 1):
        rev *= 1 + g
        margin = m0 + (mt - m0) * (min(1.0, (t - 1) / (fade - 1)) if fade > 1 else 1.0)
        nopat = rev * margin * (1 - tax)
        rate = g / roic if t < n else g_s / ronic
        df *= 1 + w
        pv += nopat * (1 - rate) / df
    if liquidation is None:
        terminal = nopat * (1 + g_s) * (1 - g_s / ronic) / (w - g_s)
    else:
        terminal = liquidation
    return (pv + terminal / df + e["equityAdjust"]) / e["shares"]


def test_a_14_year_growth_period_matches_hand_arithmetic():
    rows = _mature_dividend_payer()
    f = _model(rows)
    e = f["engineInputs"]
    inputs = dict(high_years=14, fade_years=0, revenue_growth=0.09, stable_growth=0.03,
                  margin_today=0.15, target_margin=0.20, tax_rate=0.25, return_on_capital=0.18,
                  stable_return=0.12, wacc=0.085)
    lf = dl.build_lab_forecast(f, _latest(rows), LabInputs(**inputs))
    want = _by_hand(e, n=14, g=0.09, g_s=0.03, m0=0.15, mt=0.20, tax=0.25, roic=0.18, ronic=0.12, w=0.085)
    assert lf["intrinsicPerShare"] == approx(want, abs=0.01)
    assert len(lf["rows"]) == 14 and lf["rows"][-1]["operatingMargin"] == 0.20
    # ... and it is not the 5-year value.
    five = dl.build_lab_forecast(f, _latest(rows), LabInputs(**{**inputs, "high_years": 5}))
    assert five["intrinsicPerShare"] != lf["intrinsicPerShare"]


def test_margin_years_reach_the_target_early_and_match_hand_arithmetic():
    rows = _mature_dividend_payer()
    f = _model(rows)
    e = f["engineInputs"]
    inputs = dict(high_years=14, fade_years=0, revenue_growth=0.09, stable_growth=0.03,
                  margin_today=0.10, target_margin=0.20, tax_rate=0.25, return_on_capital=0.18,
                  stable_return=0.12, wacc=0.085, margin_years=3)
    lf = dl.build_lab_forecast(f, _latest(rows), LabInputs(**inputs))
    assert [r["operatingMargin"] for r in lf["rows"][:4]] == [0.10, 0.15, 0.20, 0.20]
    want = _by_hand(e, n=14, g=0.09, g_s=0.03, m0=0.10, mt=0.20, tax=0.25, roic=0.18, ronic=0.12,
                    w=0.085, margin_years=3)
    assert lf["intrinsicPerShare"] == approx(want, abs=0.01)
    slow = dl.build_lab_forecast(f, _latest(rows), LabInputs(**{**inputs, "margin_years": None}))
    assert lf["intrinsicPerShare"] > slow["intrinsicPerShare"]      # a rising margin reached sooner is worth more


def test_liquidation_replaces_the_perpetuity_and_matches_hand_arithmetic():
    rows = _mature_dividend_payer()
    f = _model(rows)
    e = f["engineInputs"]
    inputs = dict(high_years=6, fade_years=0, revenue_growth=-0.04, stable_growth=0.0,
                  margin_today=0.15, target_margin=0.15, tax_rate=0.25, return_on_capital=0.18,
                  stable_return=0.12, wacc=0.09, end_value="liquidation", liquidation_proceeds=700.0)
    lf = dl.build_lab_forecast(f, _latest(rows), LabInputs(**inputs))
    want = _by_hand(e, n=6, g=-0.04, g_s=0.0, m0=0.15, mt=0.15, tax=0.25, roic=0.18, ronic=0.12,
                    w=0.09, liquidation=700.0)
    assert lf["intrinsicPerShare"] == approx(want, abs=0.01)
    assert lf["terminalValue"] == 700.0 and lf["pvTerminal"] == approx(700.0 / 1.09 ** 6, abs=0.01)
    assert lf["firmValue"] == approx(lf["pvExplicit"] + lf["pvTerminal"], abs=0.02)
    assert lf["sensitivity"] is None and lf["labChecks"]["endValue"] == "liquidation"


def test_failure_adjustment_weights_the_two_outcomes():
    rows = _mature_dividend_payer()
    f, lf = _lab(rows, failure_probability=0.2, distress_proceeds=300.0)
    c = lf["labChecks"]
    assert c["valueIfItWorksPerShare"] == f["intrinsicPerShare"]
    assert c["distressPerShare"] == approx(300.0 / f["engineInputs"]["shares"])
    assert lf["intrinsicPerShare"] == approx(0.8 * f["intrinsicPerShare"] + 0.2 * 3.0, abs=0.01)


def test_terminal_share_is_reported():
    rows = _mature_dividend_payer()
    _, lf = _lab(rows)
    assert lf["labChecks"]["terminalShare"] == approx(lf["pvTerminal"] / lf["firmValue"], abs=1e-4)


def test_sensitivity_centres_on_the_lab_value_and_holds_stable_growth():
    rows = _mature_dividend_payer()
    _, lf = _lab(rows, wacc=0.09, revenue_growth=0.08)
    s = lf["sensitivity"]
    assert s["waccAxis"][2] == 0.09 and s["growthAxis"][2] == 0.08
    assert s["matrix"][2][2] == lf["intrinsicPerShare"]
    assert s["matrix"][0][2] > s["matrix"][4][2]            # a lower cost of capital is worth more


# ── the engine's new optional argument ───────────────────────────────────────

def test_margin_years_none_is_the_engine_as_it_was():
    kw = dict(base_revenue=1000.0, margin_cur=0.10, margin_tgt=0.20, tax=0.25, g_high=0.10,
              g_stable=0.03, n_high=5, n_transition=5, wacc_of_beta=lambda b: 0.07 + 0.02 * (b or 1.0),
              beta_high=1.4, roic_high=0.2, roic_stable=0.12, equity_adjust=-50.0, shares=10.0)
    plain = run_fcff_revenue(**kw)
    assert run_fcff_revenue(**kw, margin_years=None) == plain
    assert run_fcff_revenue(**kw, margin_years=10) == plain          # the whole period, stated
    assert run_fcff_revenue(**kw, margin_years=99) == plain          # longer than the period: clamped
    assert run_fcff_revenue(**kw, margin_years=2)["intrinsicPerShare"] > plain["intrinsicPerShare"]


# ── defaults ─────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("make", FIXTURES)
def test_defaults_sent_back_unchanged_give_the_page_value(make):
    rows = make()
    f, latest = _model(rows), _latest(rows)
    d = dl.lab_defaults(f, latest)
    assert d["applicable"] is True and set(d["inputs"]) == set(L.INPUT_NAMES)
    assert d["valuePerShare"] == f["intrinsicPerShare"]
    for name, bound in d["bounds"].items():
        value = d["inputs"][name]
        assert value is None or bound["min"] <= value <= bound["max"], name
    # Every default except the flat rate (which would replace the beta path).
    body = {k: v for k, v in d["inputs"].items() if v is not None and k != "wacc"}
    lf = dl.build_lab_forecast(f, latest, dl.lab_inputs_from_body(body))
    assert lf["intrinsicPerShare"] == approx(f["intrinsicPerShare"], abs=0.02)


# ── routes ───────────────────────────────────────────────────────────────────

def _client(monkeypatch, rows=None):
    from fastapi.testclient import TestClient
    rows = rows or _mature_dividend_payer()
    forecast = _model(rows)
    monkeypatch.setattr(api, "_story_base", lambda tk: (
        {"forecast": forecast, "name": "Test Co"}, sorted(rows, key=lambda r: int(r["Calendar Year"]))))
    return TestClient(api.app), forecast


def test_routes_price_an_empty_body_at_the_page_value(monkeypatch):
    c, f = _client(monkeypatch)
    d = c.get("/api/individual/TEST/dcf-lab").json()
    assert d["applicable"] is True and d["valuePerShare"] == f["intrinsicPerShare"]
    empty = c.post("/api/individual/TEST/dcf-lab", json={}).json()
    assert empty["intrinsicPerShare"] == f["intrinsicPerShare"]
    longer = c.post("/api/individual/TEST/dcf-lab", json={"highGrowthYears": 14}).json()
    assert len(longer["rows"]) == 14 + f["engineInputs"]["nTransition"]
    assert longer["intrinsicPerShare"] != f["intrinsicPerShare"]


def test_route_rejects_nonsense_at_the_boundary(monkeypatch):
    c, _ = _client(monkeypatch)
    bad = ({"highGrowthYears": 31}, {"fadeYears": 21}, {"highGrowthYears": 2.5}, {"stableGrowth": 0.5},
           {"revenueGrowth": "abc"}, {"wacc": 0}, {"failureProbability": 1.5}, {"shares": 0},
           {"reinvestment": "magic"}, {"endValue": "sale"}, {"unknownField": 1}, {"beta": True},
           {"targetMargin": 1.0}, {"cash": -1})
    for body in bad:
        assert c.post("/api/individual/TEST/dcf-lab", json=body).status_code == 422, body
    good = ({"highGrowthYears": 30, "fadeYears": 20}, {"highGrowthYears": 0, "fadeYears": 0},
            {"stableGrowth": -0.10}, {"reinvestment": "salesToCapital", "salesToCapital": 2},
            {"endValue": "liquidation", "liquidationProceeds": 0})
    for body in good:
        assert c.post("/api/individual/TEST/dcf-lab", json=body).status_code == 200, body


def test_route_bounds_are_the_bounds_the_page_is_told(monkeypatch):
    c, _ = _client(monkeypatch)
    bounds = c.get("/api/individual/TEST/dcf-lab").json()["bounds"]
    assert set(bounds) == set(dl.BOUNDS)
    ints = {"highGrowthYears", "fadeYears", "marginYears"}
    for name, b in bounds.items():
        lo, hi = (int(b["min"]), int(b["max"])) if name in ints else (b["min"], b["max"])
        step = 1 if name in ints else max(abs(hi), 1.0) * 1e-3
        assert c.post("/api/individual/TEST/dcf-lab", json={name: lo}).status_code == 200, (name, lo)
        assert c.post("/api/individual/TEST/dcf-lab", json={name: hi}).status_code == 200, (name, hi)
        assert c.post("/api/individual/TEST/dcf-lab", json={name: hi + step}).status_code == 422, (name, hi)
        assert c.post("/api/individual/TEST/dcf-lab", json={name: lo - step}).status_code == 422, (name, lo)


def test_routes_without_a_forecast_are_not_applicable(monkeypatch):
    from fastapi.testclient import TestClient
    monkeypatch.setattr(api, "_story_base", lambda tk: ({"name": "Bank"}, [{"Calendar Year": "2025"}]))
    c = TestClient(api.app)
    # Its own ticker: the defaults route is cached by ticker for 30 minutes.
    assert c.get("/api/individual/NOFC/dcf-lab").json()["applicable"] is False
    assert c.post("/api/individual/NOFC/dcf-lab", json={}).json()["applicable"] is False
