"""Slice 5: the model-type catalogue and its recommendation rules.

Pure tests (no DB, no network). select_model is locked here against the
archetypes the book uses (Con Ed 0, P&G 5, Amgen 10) and the loss-maker
fixture of test_damodaran_models.py, so the new catalogue cannot move it.
"""
from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from valuation import selector as s  # noqa: E402

AUTHORS = ("Damodaran", "Mauboussin", "McKinsey", "Rappaport", "Greenwald",
           "Helmer", "Dorsey", "Porter")
BOOKS = ("Investment Valuation", "Expectations Investing", "Beyond Earnings",
         "Valuation Workbook", "Narrative and Numbers", "Base Rate Book")

# A healthy, mature, large company: the neutral base every case edits.
BASE = dict(stage="mature", excess_return=0.05, size_usd=50e9, g_fund=0.06,
            rf=0.04, roic=0.15, margin_current=0.18, margin_cyclical=False,
            revenue_trend=0.05, interest_coverage=12.0, rating_class="A",
            is_financial=False)


def rec(**over):
    return s.recommend_model_type(**{**BASE, **over})


CASES = {
    "stable": dict(excess_return=0.01, g_fund=0.02),
    "two_stage": {},
    "three_stage": dict(g_fund=0.30),
    "long_growth": dict(stage="growth", excess_return=0.12, size_usd=2e9,
                        g_fund=0.15),
    "cyclical": dict(margin_cyclical=True),
    "declining": dict(revenue_trend=-0.03, excess_return=-0.01, roic=0.06,
                      margin_current=0.05),
    "young": dict(stage="emerging", margin_current=-0.05, roic=-0.10,
                  excess_return=None, rating_class="B", interest_coverage=None),
    "distressed": dict(margin_current=-0.05, roic=-0.10, rating_class="CCC/C",
                       interest_coverage=0.4),
}


# ── catalogue ───────────────────────────────────────────────────────────────

def test_catalogue_is_complete_ordered_and_unique():
    assert s.MODEL_TYPE_IDS == ("stable", "two_stage", "three_stage",
                                "long_growth", "linear_fade", "cyclical",
                                "declining", "liquidation", "young",
                                "distressed")
    assert len(set(s.MODEL_TYPE_IDS)) == len(s.MODEL_TYPE_IDS)


def test_catalogue_shapes_tracks_and_hints():
    shape = {m.id: (m.high_years, m.fade_years) for m in s.MODEL_TYPES}
    assert shape == {"stable": (0, 0), "two_stage": (5, 0),
                     "three_stage": (5, 5), "long_growth": (10, 10),
                     "linear_fade": (0, 10), "cyclical": (5, 0),
                     "declining": (5, 0), "liquidation": (10, 0),
                     "young": (5, 5), "distressed": (5, 5)}
    for m in s.MODEL_TYPES:
        assert m.track in ("fcff", "fcffSalesToCapital", "equity")
        assert m.end_value in ("perpetuity", "liquidation")
    assert s.model_type("young").track == "fcffSalesToCapital"
    assert s.model_type("liquidation").end_value == "liquidation"
    assert dict(s.model_type("cyclical").preset_hints) == {
        "marginSource": "cycleMedian", "marginYears": 2}
    assert s.model_type("declining").preset_hints["stableGrowthFloor"] == -0.10
    for t in ("young", "distressed"):
        assert dict(s.model_type(t).preset_hints) == {
            "reinvestment": "salesToCapital", "failureProbability": "fromRating"}
    d = s.model_type("long_growth").to_dict()
    assert set(d) == {"id", "name", "whenItFits", "track", "shape", "endValue",
                      "presetHints", "howItWorks"}
    assert d["shape"] == {"highYears": 10, "fadeYears": 10}


def test_catalogue_entries_are_immutable():
    with pytest.raises(Exception):
        s.model_type("stable").name = "x"  # type: ignore[misc]
    with pytest.raises(TypeError):
        s.model_type("cyclical").preset_hints["marginYears"] = 9  # type: ignore[index]


# ── one test for each type ──────────────────────────────────────────────────

@pytest.mark.parametrize("type_id", sorted(CASES))
def test_each_type_is_recommended_from_its_signal(type_id):
    assert rec(**CASES[type_id])["recommended"] == type_id


def test_distressed_from_low_coverage_alone():
    r = rec(margin_current=-0.02, roic=-0.01, rating_class="B",
            interest_coverage=0.5)
    assert r["recommended"] == "distressed"
    assert any("0.50" in x for x in r["reasons"])


def test_young_when_return_cannot_be_measured():
    r = rec(roic=None, margin_current=0.03)
    assert r["recommended"] == "young"


def test_linear_fade_is_an_alternative_when_growth_slows():
    r = rec(growth_persistent=False)
    assert r["recommended"] == "two_stage"
    assert "linear_fade" in [a["id"] for a in r["alternatives"]]
    # Not offered when growth is persistent or not above the risk-free rate.
    assert "linear_fade" not in [a["id"] for a in rec(growth_persistent=True)["alternatives"]]
    assert "linear_fade" not in [a["id"] for a in rec(growth_persistent=False, g_fund=0.03)["alternatives"]]


def test_liquidation_is_never_recommended_only_an_alternative():
    r = rec(**CASES["declining"])
    assert "liquidation" in [a["id"] for a in r["alternatives"]]
    for over in [*CASES.values(), {}]:
        for persist in (None, True, False):
            assert rec(**over, growth_persistent=persist)["recommended"] != "liquidation"


def test_long_growth_needs_all_three_conditions():
    lg = CASES["long_growth"]
    # Excess below 8 points: the rules may give 10 years but not long_growth.
    assert rec(**{**lg, "excess_return": 0.05})["recommended"] != "long_growth"
    # Large and mature with a wide edge and very high growth: three stages.
    r = rec(stage="mature", excess_return=0.12, size_usd=500e9, g_fund=0.30)
    assert r["recommended"] == "three_stage"


def test_financial_company_is_not_this_functions_job():
    r = rec(is_financial=True)
    assert r["recommended"] is None
    assert r["alternatives"] == []
    assert "equity models" in r["reasons"][0]
    assert [x["id"] for x in r["notOffered"]] == list(s.MODEL_TYPE_IDS)


def test_rule_order_losses_beat_decline_and_cycle():
    r = rec(margin_current=-0.05, roic=-0.1, revenue_trend=-0.05,
            excess_return=-0.1, margin_cyclical=True)
    assert r["recommended"] == "young"
    r = rec(revenue_trend=-0.05, excess_return=-0.01, margin_cyclical=True)
    assert r["recommended"] == "declining"


def test_reuses_high_growth_period_sentences():
    over = CASES["two_stage"]
    args = {**BASE, **over}
    _, _, sentences = s.high_growth_period(args["stage"], args["excess_return"],
                                           args["size_usd"], args["g_fund"],
                                           args["rf"])
    assert rec(**over)["reasons"][:len(sentences)] == sentences


@pytest.mark.parametrize("type_id", sorted(CASES))
def test_every_type_shown_exactly_once(type_id):
    r = rec(**CASES[type_id])
    ids = [r["recommended"], *(a["id"] for a in r["alternatives"]),
           *(x["id"] for x in r["notOffered"])]
    assert sorted(ids) == sorted(s.MODEL_TYPE_IDS)


# ── text rules ──────────────────────────────────────────────────────────────

def _all_strings():
    for m in s.MODEL_TYPES:
        yield m.name
        yield m.when_it_fits
        yield m.how_it_works
    overs = [*CASES.values(), {"is_financial": True},
             {"growth_persistent": False}, {"roic": None},
             {"margin_cyclical": True, "margin_current": None}]
    for over in overs:
        r = rec(**over)
        yield from r["reasons"]
        for a in (*r["alternatives"], *r["notOffered"]):
            yield a["reason"]


def test_user_facing_text_rules():
    texts = list(_all_strings())
    assert texts
    for t in texts:
        assert "—" not in t, t
        for a in (*AUTHORS, *BOOKS):
            assert a not in t, (a, t)
    sentences = [t for t in texts if t not in {m.name for m in s.MODEL_TYPES}]
    for t in sentences:
        assert t.endswith("."), t


def test_negative_figures_use_the_true_minus_sign():
    r = rec(**CASES["declining"])
    assert any("−3.0%" in x for x in r["reasons"])
    assert not any("-3.0%" in x for x in r["reasons"])


# ── select_model is unchanged ───────────────────────────────────────────────

SELECT = [
    # Con Ed: mature, no excess, growth at the risk-free rate -> 0 years.
    (dict(fcff_ok=True, stage="mature", excess_return=0.0, size_usd=20e9,
          g_fund=0.02, rf=0.04, roic=0.07, margin_current=0.15, payout=0.6,
          historical_growth=0.02), ("fcff", 1, 0, "con-ed", False)),
    # P&G: mature, wide edge, large -> 5 years; high payout, slowing -> H ok.
    (dict(fcff_ok=True, stage="mature", excess_return=0.13, size_usd=300e9,
          g_fund=0.06, rf=0.04, roic=0.20, margin_current=0.22, payout=0.6,
          historical_growth=0.08), ("fcff", 2, 5, "pg", True)),
    # Amgen: growth stage, wide edge -> 10 years in three stages.
    (dict(fcff_ok=True, stage="growth", excess_return=0.17, size_usd=2e12,
          g_fund=0.13, rf=0.04, roic=0.26, margin_current=0.40, payout=0.2,
          historical_growth=0.15), ("fcff", 3, 10, "amgen", False)),
    # Loss-maker (test_damodaran_models negative-margin fixture) -> nstage.
    (dict(fcff_ok=True, stage="emerging", excess_return=None, size_usd=1e9,
          g_fund=0.25, rf=0.04, roic=-0.10, margin_current=-0.06, payout=None,
          historical_growth=0.25), ("nstage", 3, 10, "amgen", False)),
    # Bank -> dividends.
    (dict(fcff_ok=False, stage="mature", excess_return=0.03, size_usd=100e9,
          g_fund=0.05, rf=0.04, roic=None, margin_current=None, payout=0.5,
          historical_growth=0.04), ("ddm", 2, 5, "pg", False)),
]


@pytest.mark.parametrize("kwargs,expected", SELECT)
def test_select_model_outputs_unchanged(kwargs, expected):
    c = s.select_model(**kwargs)
    assert (c.track, c.stages, c.high_growth_years, c.archetype,
            c.h_model_applicable) == expected
    _, _, period = s.high_growth_period(kwargs["stage"], kwargs["excess_return"],
                                        kwargs["size_usd"], kwargs["g_fund"],
                                        kwargs["rf"])
    assert c.rationale[1:] == period
