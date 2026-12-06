"""A fallback result is retried soon, not pinned for the full cache time.

A failed FRED request used to become an empty series that the cache kept for six
hours, and a failed rate fetch became the 4.5% fallback for six hours: one bad
minute blanked the economic page and shifted every cost of equity until the
entry expired. A fallback result now carries the ``_Degraded`` marker, and
``cached`` keeps a marked result for ``_DEGRADED_TTL_SECONDS`` only.

Run:  cd backend && python -m pytest test_degraded_cache.py -q
"""

from __future__ import annotations

import os
import sys
import urllib.error

import pytest

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "data"))

import api  # noqa: E402

PREFIXES = ("test-degraded", "fred", "macro")


@pytest.fixture(autouse=True)
def _clean_cache():
    for prefix in PREFIXES:
        api.invalidate_cache(prefix)
    yield
    for prefix in PREFIXES:
        api.invalidate_cache(prefix)


def _fred_down(monkeypatch):
    def refuse(*args, **kwargs):
        raise urllib.error.URLError("FRED is down")
    monkeypatch.setattr(api.urllib.request, "urlopen", refuse)


def test_cache_drops_a_fallback_result_after_the_short_ttl(monkeypatch):
    monkeypatch.setattr(api, "_DEGRADED_TTL_SECONDS", 0.0)
    builds = []

    @api.cached(ttl_seconds=3600, key_prefix="test-degraded")
    def source(healthy):
        builds.append(healthy)
        return [1, 2] if healthy else api._DegradedList()

    assert source(False) == [] and source(False) == []
    assert source(True) == [1, 2] and source(True) == [1, 2]
    assert builds == [False, False, True]


def test_failed_fred_fetch_is_marked_as_a_fallback(monkeypatch):
    _fred_down(monkeypatch)
    monkeypatch.setattr(api, "FRED_API_KEY", "key")

    result = api.fred_fetch("TESTSERIES", "2011-01-01", "2026-12-06")

    assert result == [] and isinstance(result, api._Degraded)


def test_fred_without_a_key_is_empty_but_not_retried(monkeypatch):
    _fred_down(monkeypatch)
    monkeypatch.setattr(api, "FRED_API_KEY", "")

    result = api.fred_fetch("TESTSERIES", "2011-01-01", "2026-12-06")

    assert result == [] and not isinstance(result, api._Degraded)


def test_fallback_rates_are_marked_and_live_rates_are_not(monkeypatch):
    monkeypatch.setattr(api, "_live_implied_erp", lambda: (0.05, "implied_two_stage"))

    monkeypatch.setattr(api, "fred_fetch", lambda *a: [])
    fallback = api.get_live_wacc_params()
    assert fallback["rfSource"] == "static_fallback" and isinstance(fallback, api._Degraded)

    api.invalidate_cache("macro")
    monkeypatch.setattr(api, "fred_fetch", lambda *a: [{"date": "2026-12-04", "value": 3.92}])
    live = api.get_live_wacc_params()
    assert live == {"rf": 0.0392, "erp": 0.05, "erpMethod": "implied_two_stage",
                    "rfSource": "live_dgs10"}
    assert not isinstance(live, api._Degraded)


def test_prefetch_reports_a_failed_series(monkeypatch):
    monkeypatch.setattr(
        api, "fred_fetch",
        lambda sid, start, end: api._DegradedList() if sid == "BAD" else [{"value": 1.0}])

    assert api._prefetch_fred(("GOOD", "BAD"), "2011-01-01", "2026-12-06") is True
    assert api._prefetch_fred(("GOOD",), "2011-01-01", "2026-12-06") is False
