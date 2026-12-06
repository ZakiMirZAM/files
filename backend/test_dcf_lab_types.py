"""Model types on the DCF lab, the advantage table, the management table and
the value of control (dcf_lab_types.py, the lab_defaults hook in dcf_lab.py).

What these tests lock:

  * every model type's preset is a partial lab body inside the lab's bounds,
    and every applicable preset prices through build_lab_forecast;
  * the declining, cyclical, liquidation, young and distressed presets load
    the figures the plan states, checked by hand;
  * the recommendation names valid types and carries their values;
  * the advantage table's base row is the page value and the no excess
    return row is at or below it; the management table's middle level is the
    page value and values rise with the return;
  * the value of control is (improved - today) x probability;
  * nothing mutates the cached forecast, and no reader-facing sentence has an
    em dash, an author name or a book title;
  * the Procter & Gamble worked example of the owner's notes, to the cent.

Network-free and DB-free.

Run:  cd backend && python -m pytest test_dcf_lab_types.py -q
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
import dcf_lab_types as T  # noqa: E402
from valuation import policy as vpolicy  # noqa: E402
from valuation.lab import LabInputs, LabModel, value_lab  # noqa: E402
from valuation.selector import MODEL_TYPE_IDS  # noqa: E402
from valuation.story import TEN_YEAR_DEFAULT_RATE  # noqa: E402
from test_damodaran_models import _mature_dividend_payer, _profitable_fast_grower, _row  # noqa: E402
from test_dcf_lab import _loss_maker, _model, _latest  # noqa: E402


def _decliner(rate=0.94):
    """Revenue shrinking every year on a thin margin: return below its cost."""
    rows, rev = [], 2000.0
    for y in range(2016, 2026):
        rows.append(_row(y, rev, 0.06 * rev, equity=1500.0, debt=300.0, cash=100.0,
                         capex=-40.0, dep=60.0, **{"Weighted Average Shs Out Dil": 100.0}))
        rev *= rate
    return rows


def _cyclical():
    """Revenue that falls in four of nine years and a margin that swings; the
    capital base grows, and goodwill and intangibles are on the balance sheet."""
    rows, rev = [], 1000.0
    growth = [0.25, -0.20, 0.30, -0.15, 0.28, -0.18, 0.30, -0.12, 0.25]
    margins = [0.20, 0.06, 0.22, 0.08, 0.24, 0.05, 0.21, 0.07, 0.23, 0.10]
    for i, y in enumerate(range(2016, 2026)):
        rows.append(_row(y, rev, margins[i] * rev, equity=800.0 + 30 * i, debt=200.0, cash=50.0,
                         **{"Weighted Average Shs Out Dil": 100.0, "Goodwill": 100.0,
                            "Intangible Assets": 50.0}))
        if i < len(growth):
            rev *= 1 + growth[i]
    return rows


FIXTURES = (_mature_dividend_payer, _profitable_fast_grower, _loss_maker)
ALL = FIXTURES + (_decliner, _cyclical)
_BBB = {"creditAnalysis": {"rating": {"letter": "Baa2/BBB"}}}


def _case(make, analysis=None):
    rows = make()
    f = _model(rows)
    assert f["applicable"] is True and dl.lab_ready(f), make.__name__
    return rows, f, _latest(rows), (analysis if analysis is not None else _BBB)


def _by_id(types):
    return {p["id"]: p for p in types}


# ── presets ──────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("make", ALL)
def test_ten_presets_in_catalogue_order_with_the_catalogue_fields(make):
    rows, f, _, an = _case(make)
    types = T.presets(f, an, rows)
    assert [p["id"] for p in types] == list(MODEL_TYPE_IDS)
    for p in types:
        for key in ("id", "name", "whenItFits", "track", "shape", "endValue", "presetHints",
                    "howItWorks", "applicable", "reason", "inputs", "presetNote", "valuePerShare"):
            assert key in p, (p["id"], key)
        assert p["inputs"]["highGrowthYears"] == p["shape"]["highYears"]
        assert p["inputs"]["fadeYears"] == p["shape"]["fadeYears"]
        assert p["inputs"]["endValue"] == p["endValue"]
        assert (p["reason"] is None) == p["applicable"], p["id"]


@pytest.mark.parametrize("make", ALL)
def test_every_preset_is_inside_the_lab_bounds(make):
    rows, f, _, an = _case(make)
    for p in T.presets(f, an, rows):
        for name, value in p["inputs"].items():
            assert name in dl.lab_defaults(f, _latest(rows))["inputs"], name
            if name in dl.BOUNDS:
                lo, hi = dl.BOUNDS[name]
                assert lo <= value <= hi, (p["id"], name, value)


@pytest.mark.parametrize("make", ALL)
def test_every_applicable_preset_prices_and_is_applied_in_full(make):
    rows, f, latest, an = _case(make)
    for p in T.presets(f, an, rows):
        if not p["applicable"]:
            continue
        lf = dl.build_lab_forecast(f, latest, T._lab_inputs(p["inputs"]))
        assert lf.get("applicable") is not False, p["id"]
        assert lf["intrinsicPerShare"] == p["valuePerShare"], p["id"]
        assert all(lf["labChecks"]["inputs"][k]["status"] == "applied" for k in p["inputs"]), p["id"]
        assert len(lf["rows"]) == p["shape"]["highYears"] + p["shape"]["fadeYears"]


def test_model_shape_preset_equals_the_page_value():
    # The mature payer runs five high years and no fade, the two-stage shape;
    # the fast grower runs five and five, the three-stage shape.
    for make, type_id in ((_mature_dividend_payer, "two_stage"), (_profitable_fast_grower, "three_stage")):
        rows, f, _, an = _case(make)
        assert _by_id(T.presets(f, an, rows))[type_id]["valuePerShare"] == f["intrinsicPerShare"]


def test_stable_on_a_loss_maker_is_not_applicable_with_a_plain_reason():
    rows, f, _, an = _case(_loss_maker)
    p = _by_id(T.presets(f, an, rows))["stable"]
    assert p["applicable"] is False and p["valuePerShare"] is None
    assert "loss" in p["reason"]


def test_cyclical_preset_takes_the_cycle_median_in_two_years():
    rows, f, latest, an = _case(_cyclical)
    p = _by_id(T.presets(f, an, rows))["cyclical"]
    margins = [ia._safe_div(r["Operating Income"], r["Revenue"]) for r in rows]
    assert p["applicable"] is True
    assert p["inputs"]["targetMargin"] == approx(
        vpolicy.margin_target(margins, cyclical=True)["value"], abs=1e-12)
    assert p["inputs"]["marginToday"] == approx(f["engineInputs"]["marginCurrent"], abs=1e-12)
    assert p["inputs"]["marginYears"] == 2
    lf = dl.build_lab_forecast(f, latest, T._lab_inputs(p["inputs"]))
    assert lf["rows"][1]["operatingMargin"] == approx(p["inputs"]["targetMargin"], abs=1e-4)


def test_cyclical_preset_refuses_a_loss_making_cycle():
    rows, f, _, an = _case(_loss_maker)
    p = _by_id(T.presets(f, an, rows))["cyclical"]
    assert p["applicable"] is False and "loss" in p["reason"]


@pytest.mark.parametrize("rate,floor_hit", ((0.94, False), (0.85, True)))
def test_declining_preset_uses_the_own_trend_floored_at_minus_ten(rate, floor_hit):
    rows, f, _, an = _case(lambda: _decliner(rate))
    trend = f["growthReconciliation"]["organicTrend"]
    assert trend < 0
    p = _by_id(T.presets(f, an, rows))["declining"]
    assert p["inputs"]["revenueGrowth"] == trend
    assert p["inputs"]["stableGrowth"] == max(trend, -0.10)
    assert (p["inputs"]["stableGrowth"] == -0.10) is floor_hit
    assert p["applicable"] is True


def test_declining_preset_keeps_the_model_growth_when_revenue_is_not_falling():
    rows, f, _, an = _case(_mature_dividend_payer)
    p = _by_id(T.presets(f, an, rows))["declining"]
    assert "revenueGrowth" not in p["inputs"] and "stableGrowth" not in p["inputs"]
    assert "not a decline" in p["presetNote"]


@pytest.mark.parametrize("make", ALL)
def test_liquidation_starts_at_book_invested_capital_at_the_end(make):
    rows, f, latest, an = _case(make)
    p = _by_id(T.presets(f, an, rows))["liquidation"]
    pre = {k: v for k, v in p["inputs"].items() if k not in ("endValue", "liquidationProceeds")}
    lf = dl.build_lab_forecast(f, latest, T._lab_inputs(pre))
    expected = ia._valuation_capital(latest) + sum(r["reinvestment"] for r in lf["rows"])
    assert p["inputs"]["liquidationProceeds"] == approx(expected, abs=1e-6)
    assert p["inputs"]["endValue"] == "liquidation" and p["applicable"] is True
    assert "book value of invested capital" in p["presetNote"]


@pytest.mark.parametrize("letter,young,distressed", (
    ("Baa2/BBB", TEN_YEAR_DEFAULT_RATE["BBB"], TEN_YEAR_DEFAULT_RATE["BB"]),
    ("Caa/CCC", TEN_YEAR_DEFAULT_RATE["CCC/C"], TEN_YEAR_DEFAULT_RATE["CCC/C"]),
    (None, 0.0, 0.0),
))
def test_young_and_distressed_failure_chance_from_the_rating(letter, young, distressed):
    an = {"creditAnalysis": {"rating": {"letter": letter}}} if letter else {}
    rows, f, _, _ = _case(_loss_maker, an)
    types = _by_id(T.presets(f, an, rows))
    for type_id, p_expected in (("young", young), ("distressed", distressed)):
        p = types[type_id]
        assert p["inputs"]["failureProbability"] == p_expected
        assert p["inputs"]["distressProceeds"] == 0.0
        assert p["inputs"]["reinvestment"] == "salesToCapital"
        assert p["inputs"]["salesToCapital"] == f["engineInputs"]["salesToCapital"]
        assert p["applicable"] is True


def test_young_takes_the_industry_ratio_when_the_model_has_none():
    rows, f, _, an = _case(_mature_dividend_payer)
    assert f["engineInputs"]["salesToCapital"] is None
    p = _by_id(T.presets(f, an, rows))["young"]
    assert p["inputs"]["salesToCapital"] == f["growthReconciliation"]["industrySalesToCapital"]
    assert "industry" in p["presetNote"]


def test_young_without_any_ratio_is_not_applicable():
    rows, f, _, an = _case(_mature_dividend_payer)
    f = copy.deepcopy(f)
    f["growthReconciliation"]["industrySalesToCapital"] = None
    p = _by_id(T.presets(f, an, rows))["young"]
    assert p["applicable"] is False and "sales to capital" in p["reason"]


def test_presets_on_no_lab_pass_the_reason_through():
    out = T.presets({"applicable": False, "notApplicableReason": "FCFF is the wrong model."}, {}, [])
    assert out == {"applicable": False, "reason": "FCFF is the wrong model."}


# ── signals and the recommendation ───────────────────────────────────────────

def test_signals_read_the_payload():
    rows, f, latest, an = _case(_cyclical)
    s = T.signals(f, an, latest, rows)
    assert s["stage"] == f["lifecycle"]["stage"]
    assert s["excess_return"] == approx(f["assumptions"]["roic"] - f["assumptions"]["wacc"])
    assert s["margin_cyclical"] is True
    assert s["revenue_trend"] == f["growthReconciliation"]["organicTrend"]
    assert s["rating_class"] == "BBB" and s["is_financial"] is False
    assert s["g_fund"] == f["engineInputs"]["gHigh"]
    # No rows: the cyclical test cannot be run, so it is unknown.
    assert T.signals(f, {}, latest)["margin_cyclical"] is None
    assert T.signals(f, {}, latest, rows)["rating_class"] is None


@pytest.mark.parametrize("make,expected", (
    (_mature_dividend_payer, "two_stage"), (_profitable_fast_grower, "long_growth"),
    (_loss_maker, "young"), (_decliner, "declining"), (_cyclical, "cyclical"),
))
def test_recommendation_ids_are_valid_and_carry_values(make, expected):
    rows, f, _, an = _case(make)
    rec = T.recommendation(f, an, rows)
    types = _by_id(T.presets(f, an, rows))
    assert rec["applicable"] is True and rec["recommended"] == expected
    assert rec["valuePerShare"] == types[expected]["valuePerShare"] is not None
    assert "valueReason" in rec and rec["reasons"]
    for alt in rec["alternatives"]:
        assert alt["id"] in MODEL_TYPE_IDS
        assert "valuePerShare" in alt and "valueReason" in alt
        p = types[alt["id"]]
        assert alt["valuePerShare"] == (p["valuePerShare"] if p["applicable"] else None)
    shown = {rec["recommended"], *(a["id"] for a in rec["alternatives"])}
    assert {n["id"] for n in rec["notOffered"]} == set(MODEL_TYPE_IDS) - shown


# ── advantage table ──────────────────────────────────────────────────────────

_ADV_IDS = ["noExcessReturn", "advantageEndsAfterForecast", "base", "growthLonger5",
            "growthLonger10", "returnKeptForever"]


@pytest.mark.parametrize("make", ALL)
def test_advantage_base_row_is_the_page_value(make):
    _, f, latest, _ = _case(make)
    t = T.advantage_table(f, latest)
    assert [r["id"] for r in t["rows"]] == _ADV_IDS
    base = t["rows"][2]
    assert base["valuePerShare"] == f["intrinsicPerShare"] == t["baseValuePerShare"]
    assert base["changeFromBase"] == 0.0
    for r in t["rows"]:
        if r["applicable"]:
            assert r["changeFromBase"] == approx(r["valuePerShare"] - base["valuePerShare"], abs=0.006)


@pytest.mark.parametrize("make", (_mature_dividend_payer, _profitable_fast_grower, _cyclical))
def test_no_excess_return_is_at_or_below_base_when_return_beats_cost(make):
    _, f, latest, _ = _case(make)
    t = T.advantage_table(f, latest)
    m = dl.lab_model(f)
    assert m.roic_high > t["costOfCapital"]["growthYears"]
    rows = {r["id"]: r for r in t["rows"]}
    assert rows["noExcessReturn"]["valuePerShare"] <= rows["base"]["valuePerShare"]
    assert rows["noExcessReturn"]["inputs"]["returnOnCapital"] == approx(t["costOfCapital"]["growthYears"], abs=5e-5)
    assert rows["advantageEndsAfterForecast"]["inputs"] == {"stableReturn": approx(t["costOfCapital"]["stable"], abs=5e-5)}
    assert rows["returnKeptForever"]["inputs"] == {"stableReturn": m.roic_high}
    assert rows["returnKeptForever"]["valuePerShare"] >= rows["base"]["valuePerShare"]


def test_longer_growth_rows_add_years_and_keep_the_margin_path():
    _, f, latest, _ = _case(_profitable_fast_grower)
    rows = {r["id"]: r for r in T.advantage_table(f, latest)["rows"]}
    assert rows["growthLonger5"]["inputs"] == {"highGrowthYears": 10, "marginYears": 10}
    assert rows["growthLonger10"]["inputs"] == {"highGrowthYears": 15, "marginYears": 10}
    assert rows["base"]["valuePerShare"] < rows["growthLonger5"]["valuePerShare"] < rows["growthLonger10"]["valuePerShare"]


def test_advantage_on_sales_to_capital_sets_only_the_stable_return():
    _, f, latest, _ = _case(_loss_maker)
    rows = {r["id"]: r for r in T.advantage_table(f, latest)["rows"]}
    assert list(rows["noExcessReturn"]["inputs"]) == ["stableReturn"]
    assert "sales to capital" in rows["noExcessReturn"]["note"]
    assert rows["returnKeptForever"]["applicable"] is False
    assert rows["returnKeptForever"]["reason"]


# ── management table ─────────────────────────────────────────────────────────

@pytest.mark.parametrize("make", (_mature_dividend_payer, _profitable_fast_grower))
def test_management_middle_level_is_the_page_value_and_values_rise(make):
    _, f, latest, _ = _case(make)
    t = T.management_table(f, latest, make())
    levels = t["levels"]
    assert [l["id"] for l in levels] == ["costOfCapital", "midpoint", "today", "today125", "today150"]
    assert levels[2]["valuePerShare"] == f["intrinsicPerShare"]
    values = [l["valuePerShare"] for l in levels]
    assert values == sorted(values) and values[0] < values[-1]
    m = dl.lab_model(f)
    for l in levels:
        assert l["reinvestmentRate"] == approx(m.g_high / l["returnOnNewInvestment"], abs=1e-4)
    assert levels[0]["returnOnNewInvestment"] == approx(t["costOfCapital"], abs=5e-5)
    assert levels[1]["returnOnNewInvestment"] == approx((levels[0]["returnOnNewInvestment"] + m.roic_high) / 2)
    assert levels[4]["returnOnNewInvestment"] == approx(1.5 * m.roic_high)


def test_management_levels_not_applicable_on_sales_to_capital_or_a_stable_model():
    for make in (_loss_maker, _decliner):
        rows, f, latest, _ = _case(make)
        t = T.management_table(f, latest, rows)
        assert t["applicable"] is True and t["levels"] == [] and t["levelsReason"]
        assert "measured" in t


def test_measured_incremental_return_and_goodwill_by_hand():
    rows, f, latest, _ = _case(_cyclical)
    m = T.management_table(f, latest, rows)["measured"]
    by_year = {int(r["Calendar Year"]): r for r in rows}
    for item, k in zip(m["incrementalReturn"], (3, 5)):
        a, b = by_year[2025 - k], by_year[2025]
        d_nopat = ia._nopat_for_row(b) - ia._nopat_for_row(a)
        d_cap = ia._valuation_capital(b) - ia._valuation_capital(a)
        assert d_cap == approx(30.0 * k)
        assert item["value"] == approx(round(d_nopat / d_cap, 4))
        assert (item["fromYear"], item["toYear"]) == (2025 - k, 2025)
    cb = ia._capital_base(latest, f["assumptions"]["wacc"])
    assert m["returnOnCapital"]["withGoodwill"] == cb["roic"]
    assert m["returnOnCapital"]["withoutGoodwill"] == cb["roicTangible"]
    assert cb["roicTangible"] > cb["roic"]


def test_measured_figures_say_why_when_missing():
    rows, f, latest, _ = _case(_mature_dividend_payer)
    m = T.management_table(f, latest, rows)["measured"]
    for item in m["incrementalReturn"]:
        assert item["value"] is None and "did not rise" in item["reason"]
    assert m["returnOnCapital"]["withGoodwill"] is None and m["returnOnCapital"]["reason"]
    short = rows[-3:]
    item = T.management_table(f, latest, short)["measured"]["incrementalReturn"][0]
    assert item["value"] is None and "2022" in item["reason"]


# ── value of control ─────────────────────────────────────────────────────────

def test_value_of_control_by_hand():
    _, f, latest, _ = _case(_mature_dividend_payer)
    improved = LabInputs(target_margin=0.22, return_on_capital=0.15)
    out = T.value_of_control(f, latest, improved, 0.4)
    sq = f["intrinsicPerShare"]
    imp = dl.build_lab_forecast(f, latest, improved)["intrinsicPerShare"]
    assert out["statusQuo"] == sq and out["improved"] == imp
    assert out["valueOfControl"] == round(imp - sq, 2)
    assert out["expectedValueOfControl"] == round(0.4 * (imp - sq), 2)
    assert out["valueWithChance"] == round(sq + 0.4 * (imp - sq), 2)
    assert out["probability"] == 0.4 and out["improvedChecks"]["targetMargin"]["status"] == "applied"
    zero = T.value_of_control(f, latest, improved, 0.0)
    assert zero["expectedValueOfControl"] == 0.0 and zero["valueWithChance"] == sq


@pytest.mark.parametrize("p", (-0.01, 1.01, float("nan"), float("inf"), True, None, "0.5"))
def test_value_of_control_refuses_a_probability_outside_zero_to_one(p):
    _, f, latest, _ = _case(_mature_dividend_payer)
    out = T.value_of_control(f, latest, LabInputs(), p)
    assert out["applicable"] is False and out["reason"]


# ── the lab_defaults hook ────────────────────────────────────────────────────

_NEW_KEYS = ("modelTypes", "recommendation", "advantage", "management")


def test_lab_defaults_keeps_its_keys_and_adds_four_with_analysis_and_rows():
    rows, f, latest, an = _case(_mature_dividend_payer)
    plain = dl.lab_defaults(f, latest)
    assert not set(_NEW_KEYS) & set(plain)
    full = dl.lab_defaults(f, latest, analysis=an, rows=rows)
    assert {k: full[k] for k in plain} == plain
    assert isinstance(full["modelTypes"], list) and len(full["modelTypes"]) == 10
    assert full["recommendation"]["recommended"] == "two_stage"
    assert full["advantage"]["applicable"] is True and full["management"]["applicable"] is True
    # Only one of the two given: no blocks.
    assert not set(_NEW_KEYS) & set(dl.lab_defaults(f, latest, analysis=an))


def test_a_failing_block_is_caught_and_the_defaults_still_load(monkeypatch):
    rows, f, latest, an = _case(_mature_dividend_payer)

    def boom(*a, **k):
        raise RuntimeError("boom")
    monkeypatch.setattr(T, "advantage_table", boom)
    out = dl.lab_defaults(f, latest, analysis=an, rows=rows)
    assert out["applicable"] is True and "inputs" in out
    assert out["advantage"]["applicable"] is False and out["advantage"]["reason"]
    assert isinstance(out["modelTypes"], list) and out["management"]["applicable"] is True


@pytest.mark.parametrize("make", ALL)
def test_nothing_mutates_the_cached_forecast(make):
    rows, f, latest, an = _case(make)
    before, rows_before = copy.deepcopy(f), copy.deepcopy(rows)
    dl.lab_defaults(f, latest, analysis=an, rows=rows)
    T.value_of_control(f, latest, LabInputs(target_margin=0.2), 0.5)
    assert f == before and rows == rows_before


# ── reader-facing text ───────────────────────────────────────────────────────

_BANNED = ("—", "Damodaran", "Mauboussin", "Penman", "Graham", "Dodd", "Buffett",
           "Greenwald", "Koller", "McKinsey", "Rappaport", "Ziegel", "Erickson",
           "Rosenbaum", "Investment Valuation", "Narrative and Numbers", "Ch.", "chapter")


def _strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from _strings(v)


@pytest.mark.parametrize("make", ALL)
def test_reader_facing_text_has_no_em_dash_and_no_author(make):
    rows, f, latest, an = _case(make)
    out = dl.lab_defaults(f, latest, analysis=an, rows=rows)
    blocks = [out[k] for k in _NEW_KEYS]
    blocks.append(T.value_of_control(f, latest, LabInputs(), 2.0))
    texts = list(_strings(blocks))
    assert texts
    for s in texts:
        for bad in _BANNED:
            assert bad not in s, (bad, s)


# ── the owner's worked example ───────────────────────────────────────────────

def test_procter_and_gamble_worked_example_to_the_cent():
    """Base 114.95, no excess return on new investment 76.27, advantage ends
    after year 5: 84.53 (owner's DCF notes). The two rates are one flat rate
    per phase: the engine asks the cost of capital for today's beta in the
    high years and for beta 1.0 (stable_beta from high growth) after them."""
    m = LabModel(base_revenue=84284.0, margin_cur=0.2426, margin_tgt=0.2426, tax=0.2034,
                 g_high=0.03869, g_stable=0.0392, n_high=5, n_transition=0, beta=0.9,
                 roic_high=0.2091, roic_stable=0.1406, reinvest_method="earnings",
                 sales_to_capital=None, equity_adjust=9556.0 - 35463.0 - 272.0,
                 cash=9556.0, debt=35463.0, minority=272.0, shares=2454.4, rf=0.045)
    high, stable = 0.073992, 0.0806

    def factory(parts):
        return lambda b: high if b == 0.9 else stable
    base = value_lab(m, LabInputs(), factory)
    assert [r["wacc"] for r in base["engine"]["rows"]] == [round(high, 4)] * 5
    assert base["engine"]["waccStable"] == stable
    assert base["valuePerShare"] == 114.95
    assert value_lab(m, LabInputs(return_on_capital=high, stable_return=stable),
                     factory)["valuePerShare"] == 76.27
    assert value_lab(m, LabInputs(stable_return=stable), factory)["valuePerShare"] == 84.53
