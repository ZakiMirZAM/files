"""Pure excess-return and bank FCFE arithmetic (valuation/equity_engines.py).

Two jobs:

1. CHARACTERIZATION: the full output dicts of
   ``individualanalysis._residual_income`` and ``_fcfe_regulatory_capital``
   were captured BEFORE the arithmetic moved into the pure module, under both
   VALUATION_ENGINE=damodaran and =legacy, and stored in
   ``test_equity_engines_expected.json``. After the refactor every dict must be
   exactly equal (same keys, same rounded numbers).

2. DIRECT TESTS of the pure functions: a 2-year case worked by hand, the
   unsolvable terminal case (ke <= g_term) and an override case (a reader's
   own ROE and cost of equity).

Network-free and DB-free: plain dicts stand in for sqlite3.Row.

Run:  cd backend && python -m pytest test_equity_engines.py -q
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "data"))

import pytest  # noqa: E402

import individualanalysis as ia  # noqa: E402
from valuation import equity_engines as ee  # noqa: E402
from test_damodaran_models import (  # noqa: E402
    _row, _mature_dividend_payer, _payer_with_buybacks,
)

EXPECTED_PATH = os.path.join(os.path.dirname(__file__), "test_equity_engines_expected.json")


# ── Fixtures ─────────────────────────────────────────────────────────────────

def _bank():
    """A spread lender: assets 12x equity, an explicit ROE / BVPS / payout /
    P/B column per year (the vendor columns the real rows carry)."""
    rows, ni, eq = [], 110.0, 1000.0
    for i, y in enumerate(range(2016, 2026)):
        roe = ni / eq
        rows.append(_row(
            y, 900.0 + 40 * i, ni / 0.75, equity=eq, debt=3000.0, cash=500.0,
            **{
                "t_sector": "Financial Services",
                "Net Income": ni,
                "ROE": roe,
                "Book Value Per Share": eq / 50.0,
                "Weighted Average Shs Out Dil": 50.0,
                "Payout Ratio": 0.35,
                "Dividends Paid": -(ni * 0.35),
                "Total Assets": eq * 12.0,
                "PB Ratio": 1.1,
                "Interest Income": 700.0,
                "Interest Expense": 300.0,
            },
        ))
        ni *= 1.06
        eq *= 1.065
    return rows


def _bank_below_cost_of_equity():
    """A lender earning less than its cost of equity: negative excess return,
    book value worth less than book."""
    rows = []
    for i, y in enumerate(range(2018, 2026)):
        eq = 2000.0 * (1.03 ** i)
        ni = eq * 0.06
        rows.append(_row(
            y, 1500.0, ni / 0.75, equity=eq, debt=5000.0,
            **{
                "t_sector": "Financial Services",
                "Net Income": ni,
                "Weighted Average Shs Out Dil": 200.0,
                "Dividends Paid": -(ni * 0.6),
                "Total Assets": eq * 14.0,
            },
        ))
    return rows


def _no_book():
    rows = _mature_dividend_payer()
    for r in rows:
        r["Total Stockholders Equity"] = -50.0
    return rows


# (name, rows builder, kwargs). beta=0 makes ke = rf = g_term, the unsolvable
# terminal; beta=-0.2 puts ke BELOW rf.
CASES = [
    ("mature_b1", _mature_dividend_payer, dict(beta=1.0, rf=0.04, erp=0.045, price=50.0)),
    ("mature_b13_h5", _mature_dividend_payer, dict(beta=1.3, rf=0.035, erp=0.05, price=30.0, horizon=5)),
    ("mature_h1", _mature_dividend_payer, dict(beta=0.9, rf=0.04, erp=0.045, price=25.0, horizon=1)),
    ("mature_nobeta", _mature_dividend_payer, dict(price=40.0)),
    ("mature_ke_eq_g", _mature_dividend_payer, dict(beta=0.0, rf=0.04, erp=0.045, price=50.0)),
    ("mature_ke_lt_g", _mature_dividend_payer, dict(beta=-0.2, rf=0.04, erp=0.045, price=50.0)),
    ("mature_ke_far_below", _mature_dividend_payer, dict(beta=-0.8, rf=0.04, erp=0.045, price=50.0)),
    ("buybacks_b1", _payer_with_buybacks, dict(beta=1.0, rf=0.04, erp=0.045, price=50.0)),
    ("bank_b11", _bank, dict(beta=1.1, rf=0.042, erp=0.046, price=24.0)),
    ("bank_unusable_price", _bank, dict(beta=1.1, rf=0.042, erp=0.046, price=None, price_unusable=True)),
    ("bank_below_ke", _bank_below_cost_of_equity, dict(beta=1.2, rf=0.04, erp=0.05, price=8.0)),
    ("no_book", _no_book, dict(beta=1.0, rf=0.04, erp=0.045, price=50.0)),
]

FUNCS = {
    "residual_income": lambda rows, kw: ia._residual_income(rows, **kw),
    "fcfe_regulatory": lambda rows, kw: ia._fcfe_regulatory_capital(rows, **kw),
}

ENGINES = ("damodaran", "legacy")


def capture_all() -> dict:
    """{engine: {func: {case: output dict}}}; used once to write the fixture."""
    out: dict = {}
    for engine in ENGINES:
        os.environ["VALUATION_ENGINE"] = engine
        out[engine] = {}
        for fname, fn in FUNCS.items():
            out[engine][fname] = {name: fn(build(), dict(kw)) for name, build, kw in CASES}
    os.environ.pop("VALUATION_ENGINE", None)
    return out


@pytest.fixture(autouse=True)
def _clean_flags(monkeypatch):
    monkeypatch.delenv("GROWTH_MODEL", raising=False)
    monkeypatch.delenv("VALUATION_ENGINE", raising=False)


# ── 1. Characterization: outputs unchanged by the refactor ───────────────────

_EXPECTED: dict = {}
if os.path.exists(EXPECTED_PATH):
    with open(EXPECTED_PATH, encoding="utf-8") as _fh:
        _EXPECTED = json.load(_fh)


@pytest.mark.parametrize("engine", ENGINES)
@pytest.mark.parametrize("fname", sorted(FUNCS))
@pytest.mark.parametrize("case", [c[0] for c in CASES])
def test_output_identical_to_pre_refactor_capture(monkeypatch, engine, fname, case):
    monkeypatch.setenv("VALUATION_ENGINE", engine)
    _, build, kw = next(c for c in CASES if c[0] == case)
    got = FUNCS[fname](build(), dict(kw))
    # JSON round-trip: the stored literal is what the API would serialise.
    got = json.loads(json.dumps(got))
    # Slice 7 lab: an applicable damodaran run carries one new key,
    # "engineInputs" (its exact arguments). Legacy and not-applicable outputs
    # never gain it. Every pre-existing key must still be identical.
    if engine == "damodaran" and got and got.get("applicable"):
        assert isinstance(got.pop("engineInputs"), dict)
    else:
        assert "engineInputs" not in (got or {})
    assert got == _EXPECTED[engine][fname][case]


def test_fixture_covers_the_edge_cases():
    # The capture is only a guard if it exercises the branches that matter.
    d = _EXPECTED["damodaran"]
    assert d["residual_income"]["mature_ke_eq_g"]["terminalValue"] is None
    assert d["residual_income"]["mature_ke_eq_g"]["justifiedPB"] is None
    assert d["residual_income"]["no_book"]["applicable"] is False
    assert d["residual_income"]["bank_below_ke"]["rows"][0]["residualIncome"] < 0
    assert len(d["fcfe_regulatory"]["mature_h1"]["rows"]) == 1
    assert d["residual_income"]["bank_b11"]["recommended"] is True
    assert d["fcfe_regulatory"]["mature_ke_far_below"]["terminalValue"] is None


# ── 2. Pure functions, by hand ───────────────────────────────────────────────

def test_excess_return_two_years_by_hand():
    # bvps0 10, ROE 15%, ke 10%, book grows 5% then 3%, g_term 3%.
    # Y1: RI = (0.15-0.10) x 10 = 0.5      PV = 0.5/1.1 = 0.454545...
    # Y2: BV = 10.5; RI = 0.05 x 10.5 = 0.525   PV = 0.525/1.21 = 0.433884...
    # TV = 0.525 x 1.03 / (0.10-0.03) = 7.725;  PV = 7.725/1.21 = 6.384297...
    # V = 10 + 0.888430 + 6.384297 = 17.272727...
    out = ee.run_excess_return(bvps0=10.0, roe=0.15, ke=0.10,
                               bv_growth_path=[0.05, 0.03], g_term=0.03)
    ri = [r["residualIncome"] for r in out["rows"]]
    assert ri[0] == 0.5 and ri[1] == pytest.approx(0.525, abs=0.0051)
    assert [r["bvpsBegin"] for r in out["rows"]] == [10.0, 10.5]
    assert [r["equityCharge"] for r in out["rows"]] == [1.0, 1.05]
    assert out["pvExcess"] == round(0.5 / 1.1 + 0.525 / 1.21, 2)
    assert out["raw"]["pvExcess"] == pytest.approx(0.5 / 1.1 + 0.525 / 1.21)
    assert out["raw"]["intrinsic"] == pytest.approx(10 + 0.5 / 1.1 + 0.525 / 1.21 + 7.725 / 1.21)
    assert out["terminalValue"] == pytest.approx(7.725, abs=0.0051)
    assert out["pvTerminal"] == 6.38
    assert out["intrinsicPerShare"] == 17.27
    # Single stage: (0.15-0.03)/(0.10-0.03) = 1.714285...; x 10 = 17.14
    assert out["justifiedPB"] == 1.71
    assert out["fairValueSingleStage"] == 17.14
    assert out["horizonYears"] == 2


def test_excess_return_builds_its_own_growth_path():
    a = ee.run_excess_return(bvps0=10.0, roe=0.15, ke=0.10, g_term=0.03,
                             g_bv=0.09, horizon=4, fade=True)
    b = ee.run_excess_return(bvps0=10.0, roe=0.15, ke=0.10, g_term=0.03,
                             bv_growth_path=ia._fade_growth(0.09, 0.03, 4))
    assert a == b
    flat = ee.run_excess_return(bvps0=10.0, roe=0.15, ke=0.10, g_term=0.03,
                                g_bv=0.09, horizon=4, fade=False)
    assert flat["rows"][-1]["bvpsBegin"] == round(10.0 * 1.09 ** 3, 2)


def test_excess_return_unsolvable_terminal():
    out = ee.run_excess_return(bvps0=10.0, roe=0.15, ke=0.03,
                               bv_growth_path=[0.05, 0.03], g_term=0.03)
    assert out["terminalValue"] is None
    assert out["pvTerminal"] == 0.0
    assert out["justifiedPB"] is None
    assert out["fairValueSingleStage"] is None
    # Value is book + explicit PV only: never a made-up terminal.
    assert out["intrinsicPerShare"] == round(10.0 + out["raw"]["pvExcess"], 2)


def test_excess_return_refuses_unusable_inputs():
    assert ee.run_excess_return(bvps0=0.0, roe=0.1, ke=0.1, bv_growth_path=[0.0], g_term=0.0) is None
    assert ee.run_excess_return(bvps0=10.0, roe=None, ke=0.1, bv_growth_path=[0.0], g_term=0.0) is None
    assert ee.run_excess_return(bvps0=10.0, roe=0.1, ke=None, bv_growth_path=[0.0], g_term=0.0) is None
    assert ee.run_excess_return(bvps0=10.0, roe=0.1, ke=0.1, g_term=0.0) is None   # no path


def test_excess_return_override_roe_and_ke():
    # A reader's own inputs: ROE 12%, ke 9%, flat 4% book growth, 3 years.
    out = ee.run_excess_return(bvps0=20.0, roe=0.12, ke=0.09,
                               bv_growth_path=[0.04] * 3, g_term=0.04)
    bv, pv = 20.0, 0.0
    for t in range(1, 4):
        pv += (0.12 - 0.09) * bv / 1.09 ** t
        last = (0.12 - 0.09) * bv
        bv *= 1.04
    tv = last * 1.04 / (0.09 - 0.04)
    expected = 20.0 + pv + tv / 1.09 ** 3
    assert out["intrinsicPerShare"] == round(expected, 2)
    assert out["justifiedPB"] == round((0.12 - 0.04) / (0.09 - 0.04), 2)


def test_fcfe_two_years_by_hand():
    # bvps0 10, ROE 12%, ke 10%, growth 6% then 3%, g_term 3%.
    # Y1: EPS 1.2, kept 0.6, FCFE 0.6, PV 0.545454...
    # Y2: BV 10.6; EPS 1.272, kept 0.318, FCFE 0.954, PV 0.788429...
    # TV = 0.954 x 1.03 / 0.07 = 14.037428...; PV = 11.601180...
    out = ee.run_fcfe_regulatory(bvps0=10.0, roe=0.12, ke=0.10,
                                 growth_path=[0.06, 0.03], g_term=0.03)
    assert [r["fcfe"] for r in out["rows"]] == [0.6, 0.95]
    assert [r["eps"] for r in out["rows"]] == [1.2, 1.27]
    assert [r["equityReinvested"] for r in out["rows"]] == [0.6, 0.32]
    assert [r["growth"] for r in out["rows"]] == [0.06, 0.03]
    assert out["pvFcfe"] == round(0.6 / 1.1 + 0.954 / 1.21, 2)
    assert out["terminalValue"] == 14.04
    assert out["pvTerminal"] == 11.6
    assert out["intrinsicPerShare"] == round(0.6 / 1.1 + 0.954 / 1.21
                                             + 0.954 * 1.03 / 0.07 / 1.21, 2)


def test_fcfe_unsolvable_terminal():
    out = ee.run_fcfe_regulatory(bvps0=10.0, roe=0.12, ke=0.03,
                                 growth_path=[0.06, 0.03], g_term=0.03)
    assert out["terminalValue"] is None
    assert out["pvTerminal"] is None
    assert out["intrinsicPerShare"] == out["pvFcfe"]


def test_fcfe_refuses_unusable_inputs():
    assert ee.run_fcfe_regulatory(bvps0=-1.0, roe=0.1, ke=0.1, growth_path=[0.0], g_term=0.0) is None
    assert ee.run_fcfe_regulatory(bvps0=10.0, roe=0.0, ke=0.1, growth_path=[0.0], g_term=0.0) is None
    assert ee.run_fcfe_regulatory(bvps0=10.0, roe=0.1, ke=None, growth_path=[0.0], g_term=0.0) is None
    assert ee.run_fcfe_regulatory(bvps0=10.0, roe=0.1, ke=0.1, g_term=0.0) is None


def test_fcfe_override_and_built_path():
    built = ee.run_fcfe_regulatory(bvps0=15.0, roe=0.14, ke=0.11, g_start=0.08,
                                   g_term=0.035, horizon=6)
    given = ee.run_fcfe_regulatory(bvps0=15.0, roe=0.14, ke=0.11, g_term=0.035,
                                   growth_path=ia._fade_growth(0.08, 0.035, 6))
    assert built == given
    # Higher ROE at the same ke and growth is worth more.
    richer = ee.run_fcfe_regulatory(bvps0=15.0, roe=0.18, ke=0.11, g_start=0.08,
                                    g_term=0.035, horizon=6)
    assert richer["intrinsicPerShare"] > built["intrinsicPerShare"]
