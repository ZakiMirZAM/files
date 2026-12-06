"""Years of excess growth on the company's own numbers (dcf_years.py).

The glue builds the solver's drivers and runner from the DCF lab, so the
result must equal reverse_breakeven.implied_growth_years called directly on
the same kwargs, runner and stable cost of capital.

Network-free and DB-free. Run:  cd backend && python -m pytest test_dcf_years.py -q
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import pytest  # noqa: E402

import dcf_lab as dl  # noqa: E402
import dcf_years as dy  # noqa: E402
import reverse_breakeven as rb  # noqa: E402
from test_dcf_lab import _latest, _model  # noqa: E402
from test_damodaran_models import _mature_dividend_payer, _profitable_fast_grower  # noqa: E402
from valuation.lab import LabInputs, resolve_lab  # noqa: E402


def _setup(make=_profitable_fast_grower):
    rows = make()
    return _model(rows), _latest(rows)


def _direct(f, latest, lab, target):
    resolved = resolve_lab(dl.lab_model(f), lab)
    wob = dl.wacc_factory_for(f, latest)(resolved["waccParts"])
    return rb.implied_growth_years(resolved["kwargs"], rb.engine_runner(wob), target,
                                   wacc_stable=wob(1.0))


def _midpoint(f, latest, lab=LabInputs()):
    curve = _direct(f, latest, lab, 1.0)["curve"]
    return (curve[0]["valuePerShare"] + curve[-1]["valuePerShare"]) / 2.0


def test_fast_grower_is_solved_monotone_and_equals_the_solver_called_directly():
    f, latest = _setup()
    target = _midpoint(f, latest)
    out = dy.growth_years(f, latest, lab=None, target=target, target_kind="custom")
    assert out["applicable"] is True and out["status"] == "solved"
    values = [c["valuePerShare"] for c in out["curve"]]
    assert all(b > a for a, b in zip(values, values[1:]))
    direct = _direct(f, latest, LabInputs(), target)
    assert {k: out[k] for k in direct} == direct
    assert 0 < out["impliedYears"] < 30


def test_lab_inputs_are_the_drivers_held():
    f, latest = _setup()
    lab = LabInputs(revenue_growth=0.20, target_margin=0.30, fade_years=2)
    target = _midpoint(f, latest, lab)
    out = dy.growth_years(f, latest, lab=lab, target=target, target_kind="custom")
    assert {k: out[k] for k in _direct(f, latest, lab, target)} == _direct(f, latest, lab, target)
    held = out["heldDrivers"]
    assert held["revenueGrowth"] == 0.20 and held["targetMargin"] == 0.30 and held["fadeYears"] == 2
    e = f["engineInputs"]
    assert held["marginToday"] == e["marginCurrent"] and held["taxRate"] == e["tax"]
    if held["reinvestment"] == "earnings":
        assert held["returnOnCapital"] == e["roicHigh"] and held["salesToCapital"] is None
    assert held["costOfCapitalGrowthYears"] > 0


def test_target_kinds():
    f, latest = _setup()
    price = dy.growth_years(f, latest, lab=None, target=None, target_kind="price")
    assert price["applicable"] is True and price["target"] == f["currentPrice"]
    model = dy.growth_years(f, latest, lab=None, target=123.0, target_kind="modelValue")
    assert model["target"] == f["intrinsicPerShare"]
    assert dy.growth_years(f, latest, lab=None, target=None, target_kind="custom")["applicable"] is False
    assert dy.growth_years(f, latest, lab=None, target=-5.0, target_kind="custom")["applicable"] is False
    assert dy.growth_years(f, latest, lab=None, target=1.0, target_kind="other")["applicable"] is False


def test_no_usable_price_or_no_forecast_is_not_applicable():
    f, latest = _setup()
    g = copy.deepcopy(f)
    g["priceComparison"] = {"applicable": False, "reason": "The price is in another currency."}
    out = dy.growth_years(g, latest, lab=None, target=None, target_kind="price")
    assert out == {"applicable": False, "reason": "The price is in another currency."}
    g["priceComparison"], g["currentPrice"] = None, None
    assert dy.growth_years(g, latest, lab=None, target=None, target_kind="price")["applicable"] is False
    assert dy.growth_years(None, latest, lab=None, target=1.0, target_kind="custom")["applicable"] is False
    na = dy.growth_years({"applicable": False, "notApplicableReason": "Banks use equity models."},
                         latest, lab=None, target=1.0, target_kind="custom")
    assert na == {"applicable": False, "reason": "Banks use equity models."}


def test_numbers_the_lab_cannot_price_are_not_applicable():
    f, latest = _setup(_mature_dividend_payer)
    out = dy.growth_years(f, latest, lab=LabInputs(target_margin=-0.5, margin_today=-0.5),
                          target=10.0, target_kind="custom")
    assert out["applicable"] is False and out["reason"]


def test_failure_probability_weights_each_point():
    f, latest = _setup()
    plain = dy.growth_years(f, latest, lab=None, target=50.0, target_kind="custom")
    risky = dy.growth_years(f, latest, lab=LabInputs(failure_probability=0.5), target=50.0,
                            target_kind="custom")
    for a, b in zip(plain["curve"], risky["curve"]):
        if a["valuePerShare"] is not None:
            assert b["valuePerShare"] == pytest.approx(0.5 * a["valuePerShare"], abs=0.011)


def test_never_mutates_the_forecast():
    f, latest = _setup()
    before = copy.deepcopy(f)
    dy.growth_years(f, latest, lab=LabInputs(high_years=12), target=None, target_kind="price")
    assert f == before
