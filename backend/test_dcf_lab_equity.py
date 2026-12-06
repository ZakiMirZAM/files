"""DCF lab, equity track (valuation/lab_equity.py + dcf_lab_equity.py).

Locks:
  * an untouched lab equals each page value to the cent (and its rows,
    terminal value and margin of safety) on the equity fixtures;
  * every input applies and moves the value;
  * every rule keeps the model's number and names itself;
  * one two-year dividend case and one excess-return case by hand;
  * the cached analysis is never mutated;
  * the legacy engine has no equity lab.

Network-free and DB-free: plain dicts stand in for sqlite3.Row.

Run:  cd backend && python -m pytest test_dcf_lab_equity.py -q
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "data"))

import pytest  # noqa: E402

import individualanalysis as ia  # noqa: E402
import dcf_lab_equity as dle  # noqa: E402
from valuation import lab_equity as le  # noqa: E402
from test_damodaran_models import _mature_dividend_payer, _payer_with_buybacks  # noqa: E402
from test_equity_engines import _bank, _bank_below_cost_of_equity  # noqa: E402


@pytest.fixture(autouse=True)
def _clean_flags(monkeypatch):
    monkeypatch.delenv("GROWTH_MODEL", raising=False)
    monkeypatch.delenv("VALUATION_ENGINE", raising=False)


FIXTURES = [
    ("mature", _mature_dividend_payer, dict(beta=1.0, rf=0.04, erp=0.045, price=50.0)),
    ("mature_nobeta", _mature_dividend_payer, dict(price=40.0)),
    ("buybacks", _payer_with_buybacks, dict(beta=1.0, rf=0.04, erp=0.045, price=50.0)),
    ("bank", _bank, dict(beta=1.1, rf=0.042, erp=0.046, price=24.0)),
    ("bank_no_price", _bank, dict(beta=1.1, rf=0.042, erp=0.046, price=None, price_unusable=True)),
    ("bank_below_ke", _bank_below_cost_of_equity, dict(beta=1.2, rf=0.04, erp=0.05, price=8.0)),
]


def _analysis(build, kw):
    rows = build()
    return {
        "dividendDiscount": ia._dividend_discount_model(rows, **kw),
        "fcfeRegulatory": ia._fcfe_regulatory_capital(rows, **kw),
        "residualIncome": ia._residual_income(rows, **kw),
    }


def _bank_analysis():
    return _analysis(_bank, dict(beta=1.1, rf=0.042, erp=0.046, price=24.0))


# ── 1. Untouched lab = the page, to the cent ─────────────────────────────────

_SAME_KEYS = {
    "dividend": ("intrinsicPerShare", "marginOfSafety", "rows", "pvDividends", "terminalValue",
                 "pvTerminal", "terminalPayout", "horizonYears", "costOfEquity", "eps0", "dps0",
                 "payout", "growthInitial", "growthTerminal", "recommendedStages"),
    "fcfe": ("intrinsicPerShare", "marginOfSafety", "rows", "pvFcfe", "terminalValue",
             "pvTerminal", "horizonYears", "costOfEquity", "bvps0", "roeUsed",
             "equityReinvestmentRate", "growthInitial", "growthTerminal"),
    "excessReturn": ("intrinsicPerShare", "marginOfSafety", "rows", "terminalValue",
                     "pvTerminal", "horizonYears", "costOfEquity", "bvps0", "roeUsed",
                     "payout", "retention", "growthTerminal", "justifiedPB",
                     "fairValueSingleStage"),
}


@pytest.mark.parametrize("model_id", dle.MODEL_IDS)
@pytest.mark.parametrize("name,build,kw", FIXTURES, ids=[f[0] for f in FIXTURES])
def test_untouched_lab_equals_the_page(model_id, name, build, kw):
    analysis = _analysis(build, kw)
    page = analysis[dle.PAYLOAD_KEYS[model_id]]
    if not page or not page.get("applicable"):
        pytest.skip(f"{model_id} is not applicable on {name}")
    lab = dle.build_equity_lab(analysis, model_id, {})
    assert lab.get("applicable"), lab
    for key in _SAME_KEYS[model_id]:
        assert lab[key] == page[key], key
    assert lab["engineInputs"] is None
    assert all(c["status"] == "kept" and c["rule"] == le.RULE_MISSING
               for c in lab["labChecks"]["inputs"].values())
    assert lab["labChecks"]["modelValuePerShare"] == page["intrinsicPerShare"]


def test_fixtures_cover_every_model():
    # The cent check above is a guard only if each model runs somewhere.
    seen = {m: 0 for m in dle.MODEL_IDS}
    for _, build, kw in FIXTURES:
        a = _analysis(build, kw)
        for m in dle.MODEL_IDS:
            seen[m] += bool((a[dle.PAYLOAD_KEYS[m]] or {}).get("applicable"))
    assert all(n >= 3 for n in seen.values()), seen


def test_defaults_list_the_model_numbers():
    analysis = _bank_analysis()
    d = dle.equity_lab_defaults(analysis)
    assert d["applicable"] is True
    assert d["currentPrice"] == 24.0
    for m in dle.MODEL_IDS:
        entry = d["models"][m]
        page = analysis[dle.PAYLOAD_KEYS[m]]
        assert entry["applicable"] is True
        assert set(entry["inputs"]) == set(dle._NAMES[m])
        assert set(entry["bounds"]) == set(dle._NAMES[m])
        assert entry["valuePerShare"] == page["intrinsicPerShare"]
        # Loading the defaults back as the reader's numbers gives the page value.
        # The dividend model's cost of equity is shown for reference only: as
        # a flat rate it would also replace the stable phase's beta-1 rate.
        back = dle.build_equity_lab(analysis, m, {
            k: v for k, v in entry["inputs"].items()
            if v is not None and not (m == "dividend" and k == "costOfEquity")})
        assert back["intrinsicPerShare"] == page["intrinsicPerShare"], m


# ── 2. Every input applies and moves the value ───────────────────────────────

def _moves(model_id, inputs):
    """(name, value) pairs, each a change from the model's own number."""
    if model_id == "dividend":
        return [
            ("eps0", inputs["eps0"] * 1.1), ("payout", inputs["payout"] - 0.05),
            ("growth", inputs["growth"] + 0.01), ("highYears", inputs["highYears"] + 2),
            ("fadeYears", inputs["fadeYears"] + 3), ("stableGrowth", inputs["stableGrowth"] - 0.005),
            ("stableReturnOnEquity", inputs["stableReturnOnEquity"] + 0.03),
            ("stablePayout", 0.5), ("costOfEquity", inputs["costOfEquity"] + 0.01),
            ("riskFree", inputs["riskFree"] - 0.005),
            ("equityPremium", inputs["equityPremium"] + 0.01), ("beta", inputs["beta"] + 0.2),
        ]
    out = [("bookValue", inputs["bookValue"] * 1.1),
           ("returnOnEquity", inputs["returnOnEquity"] + 0.02)]
    if model_id == "fcfe":
        out.append(("growthStart", inputs["growthStart"] + 0.01))
    else:
        out.append(("retention", inputs["retention"] - 0.1))
    return out + [
        ("stableGrowth", inputs["stableGrowth"] - 0.005), ("years", inputs["years"] + 3),
        ("costOfEquity", inputs["costOfEquity"] + 0.01), ("riskFree", inputs["riskFree"] - 0.005),
        ("equityPremium", inputs["equityPremium"] + 0.01), ("beta", inputs["beta"] + 0.2),
    ]


@pytest.mark.parametrize("model_id", dle.MODEL_IDS)
def test_each_input_applies_and_moves_the_value(model_id):
    analysis = _bank_analysis()
    page = analysis[dle.PAYLOAD_KEYS[model_id]]
    inputs = dle.equity_lab_defaults(analysis)["models"][model_id]["inputs"]
    moves = _moves(model_id, inputs)
    assert {n for n, _ in moves} == set(dle._NAMES[model_id])
    for name, value in moves:
        body = {name: value}
        if model_id == "dividend" and name == "growth" and inputs["highYears"] + inputs["fadeYears"] == 0:
            body["highYears"] = 5
        lab = dle.build_equity_lab(analysis, model_id, body)
        assert lab.get("applicable"), (name, lab)
        assert lab["labChecks"]["inputs"][name] == {"status": "applied", "rule": None}, name
        assert lab["intrinsicPerShare"] != page["intrinsicPerShare"], name


def test_lower_risk_free_pulls_stable_growth_down_by_the_page_rule():
    analysis = _bank_analysis()
    for m in dle.MODEL_IDS:
        lab = dle.build_equity_lab(analysis, m, {"riskFree": 0.02})
        assert lab["labChecks"]["stableGrowth"] <= 0.02 + 1e-12, m
        assert lab["labChecks"]["stableGrowthSource"] == "pageRule", m
        assert lab["growthTerminal"] <= 0.02, m


# ── 3. Every rule keeps the model's number ───────────────────────────────────

_KEEPS = [
    ("dividend", {"stableGrowth": 0.09}, "stableGrowth", le.RULE_STABLE_GROWTH_ABOVE_RF),
    ("fcfe", {"stableGrowth": 0.09}, "stableGrowth", le.RULE_STABLE_GROWTH_ABOVE_RF),
    ("excessReturn", {"stableGrowth": 0.09}, "stableGrowth", le.RULE_STABLE_GROWTH_ABOVE_RF),
    ("dividend", {"payout": 1.5}, "payout", le.RULE_PAYOUT_RANGE),
    ("dividend", {"stablePayout": -0.1}, "stablePayout", le.RULE_PAYOUT_RANGE),
    ("dividend", {"stableReturnOnEquity": 0.0}, "stableReturnOnEquity", le.RULE_NEEDS_POSITIVE_ROE),
    ("dividend", {"eps0": -1.0}, "eps0", le.RULE_NEEDS_POSITIVE),
    ("dividend", {"highYears": -1}, "highYears", le.RULE_YEARS_BELOW_ZERO),
    ("excessReturn", {"retention": 1.2}, "retention", le.RULE_RETENTION_RANGE),
    ("excessReturn", {"returnOnEquity": -0.05}, "returnOnEquity", le.RULE_NEEDS_POSITIVE_ROE),
    ("fcfe", {"returnOnEquity": 0.0}, "returnOnEquity", le.RULE_NEEDS_POSITIVE_ROE),
    ("fcfe", {"bookValue": 0.0}, "bookValue", le.RULE_NEEDS_POSITIVE),
    ("fcfe", {"years": 0}, "years", le.RULE_NEEDS_ONE_YEAR),
    ("excessReturn", {"years": 0}, "years", le.RULE_NEEDS_ONE_YEAR),
]


@pytest.mark.parametrize("model_id,body,name,rule", _KEEPS)
def test_each_rule_keeps_the_model_number(model_id, body, name, rule):
    analysis = _bank_analysis()
    page = analysis[dle.PAYLOAD_KEYS[model_id]]
    lab = dle.build_equity_lab(analysis, model_id, body)
    assert lab["labChecks"]["inputs"][name] == {"status": "kept", "rule": rule}
    assert lab["intrinsicPerShare"] == page["intrinsicPerShare"]


@pytest.mark.parametrize("model_id", dle.MODEL_IDS)
def test_a_flat_cost_of_equity_keeps_its_parts(model_id):
    analysis = _bank_analysis()
    flat = dle.build_equity_lab(analysis, model_id, {"costOfEquity": 0.11})
    both = dle.build_equity_lab(analysis, model_id, {"costOfEquity": 0.11, "riskFree": 0.01,
                                                     "equityPremium": 0.09, "beta": 2.0})
    for part in ("riskFree", "equityPremium", "beta"):
        assert both["labChecks"]["inputs"][part] == {
            "status": "kept", "rule": le.RULE_FLAT_COST_OF_EQUITY}
    assert both["intrinsicPerShare"] == flat["intrinsicPerShare"]
    assert both["costOfEquity"] == 0.11


def test_one_stage_does_not_use_growth():
    analysis = _bank_analysis()
    page = analysis["dividendDiscount"]
    lab = dle.build_equity_lab(analysis, "dividend",
                               {"highYears": 0, "fadeYears": 0, "growth": 0.5})
    assert lab["labChecks"]["inputs"]["growth"]["rule"] == le.RULE_ONE_STAGE
    same = dle.build_equity_lab(analysis, "dividend", {"highYears": 0, "fadeYears": 0})
    assert lab["intrinsicPerShare"] == same["intrinsicPerShare"]
    assert lab["rows"] == [] and page["rows"]


def test_stable_payout_overrides_the_stable_return():
    analysis = _bank_analysis()
    lab = dle.build_equity_lab(analysis, "dividend",
                               {"stablePayout": 0.6, "stableReturnOnEquity": 0.30})
    assert lab["labChecks"]["inputs"]["stableReturnOnEquity"]["rule"] == le.RULE_STABLE_PAYOUT_SET
    assert lab["terminalPayout"] == 0.6
    only = dle.build_equity_lab(analysis, "dividend", {"stablePayout": 0.6})
    assert only["intrinsicPerShare"] == lab["intrinsicPerShare"]


@pytest.mark.parametrize("model_id", dle.MODEL_IDS)
def test_cost_of_equity_at_or_below_stable_growth_is_not_applicable(model_id):
    analysis = _bank_analysis()
    lab = dle.build_equity_lab(analysis, model_id, {"costOfEquity": 0.03, "stableGrowth": 0.03})
    assert lab["applicable"] is False
    assert "stable growth" in lab["reason"]
    assert lab["labChecks"]["inputs"]["costOfEquity"]["status"] == "applied"


# ── 4. By hand ───────────────────────────────────────────────────────────────

def test_two_year_dividend_case_by_hand():
    # EPS 2, payout 50%, growth 10% for 2 years, flat ke 10%, stable growth 3%,
    # stable ROE 12% -> stable payout 1 - 0.03/0.12 = 75%.
    # Y1: EPS 2.20, DPS 1.10, PV 1.10/1.10 = 1.00
    # Y2: EPS 2.42, DPS 1.21, PV 1.21/1.21 = 1.00
    # TV = 2.42 x 1.03 x 0.75 / (0.10 - 0.03) = 26.70643; PV = /1.21 = 22.07143
    # V = 1 + 1 + 22.07143 = 24.07
    model = le.DividendModel(eps0=1.0, payout_high=0.3, g_high=0.05, g_stable=0.02,
                             beta=1.0, rf=0.04, erp=0.05, roe_used=0.12, roe_stable=0.10,
                             n_high=5, n_transition=5, price=20.0)
    v = le.value_dividend(model, le.DividendInputs(
        eps0=2.0, payout=0.5, growth=0.10, high_years=2, fade_years=0,
        stable_growth=0.03, stable_return_on_equity=0.12, cost_of_equity=0.10))
    assert v["applicable"]
    assert [r["dps"] for r in v["engine"]["rows"]] == [1.1, 1.21]
    assert [r["pv"] for r in v["engine"]["rows"]] == [1.0, 1.0]
    assert v["engine"]["payoutStable"] == 0.75
    assert v["engine"]["terminalValue"] == pytest.approx(2.42 * 1.03 * 0.75 / 0.07, abs=1e-4)
    assert v["valuePerShare"] == round(2.0 + 2.42 * 1.03 * 0.75 / 0.07 / 1.21, 2) == 24.07
    assert v["marginOfSafety"] == round((24.07 - 20.0) / 20.0, 4)


def test_excess_return_case_by_hand():
    # Book 10, ROE 15%, ke 10%, retention 1/3 -> book grows 5% then fades to
    # stable 3% over 2 years.
    # Y1: excess = 0.05 x 10 = 0.5, PV 0.454545
    # Y2: book 10.5, excess 0.525, PV 0.433884
    # TV = 0.525 x 1.03 / 0.07 = 7.725, PV 6.384298
    # V = 10 + 0.888430 + 6.384298 = 17.27
    model = le.ExcessModel(bvps0=8.0, roe=0.12, ke=0.09, retention=0.5, g_bv=0.06,
                           g_term=0.04, horizon=8, fade=True, beta=1.0, rf=0.04,
                           erp=0.05, price=15.0)
    v = le.value_excess(model, le.ExcessInputs(
        book_value=10.0, return_on_equity=0.15, retention=1 / 3, stable_growth=0.03,
        years=2, cost_of_equity=0.10))
    assert v["applicable"]
    assert [r["residualIncome"] for r in v["engine"]["rows"]] == [0.5, pytest.approx(0.525, abs=0.0051)]
    assert [r["bvpsBegin"] for r in v["engine"]["rows"]] == [10.0, 10.5]
    assert v["valuePerShare"] == 17.27
    expected = 10 + 0.5 / 1.1 + 0.525 / 1.21 + 7.725 / 1.21
    assert v["marginOfSafety"] == round((expected - 15.0) / 15.0, 4)


# ── 5. No mutation ───────────────────────────────────────────────────────────

def test_the_cached_analysis_is_never_mutated():
    analysis = _bank_analysis()
    before = copy.deepcopy(analysis)
    dle.equity_lab_defaults(analysis)
    for m, body in (("dividend", {"growth": 0.2, "highYears": 4, "riskFree": 0.03}),
                    ("fcfe", {"returnOnEquity": 0.2, "years": 12}),
                    ("excessReturn", {"retention": 0.2, "costOfEquity": 0.12}),
                    ("fcfe", {"costOfEquity": 0.02, "stableGrowth": 0.02})):
        out = dle.build_equity_lab(analysis, m, body)
        if out.get("rows"):
            out["rows"].append({"junk": True})
    assert analysis == before


# ── 6. Legacy engine: no equity lab ──────────────────────────────────────────

def test_legacy_engine_has_no_equity_lab(monkeypatch):
    monkeypatch.setenv("VALUATION_ENGINE", "legacy")
    analysis = _bank_analysis()
    for page in analysis.values():
        assert page["applicable"] is True and "engineInputs" not in page
    d = dle.equity_lab_defaults(analysis)
    assert d["applicable"] is False
    for m in dle.MODEL_IDS:
        assert d["models"][m] == {"applicable": False, "reason": dle._NO_INPUTS}
        assert dle.build_equity_lab(analysis, m, {"riskFree": 0.03}) == {
            "applicable": False, "reason": dle._NO_INPUTS}


def test_not_applicable_page_and_unknown_model():
    analysis = _bank_analysis()
    analysis["fcfeRegulatory"] = {"applicable": False, "reason": "No book value."}
    d = dle.equity_lab_defaults(analysis)
    assert d["applicable"] is True
    assert d["models"]["fcfe"] == {"applicable": False, "reason": "No book value."}
    assert dle.build_equity_lab(analysis, "fcfe", {})["reason"] == "No book value."
    assert dle.build_equity_lab(analysis, "nope", {})["applicable"] is False
    assert dle.equity_lab_defaults(None)["applicable"] is False
