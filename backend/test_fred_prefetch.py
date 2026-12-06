"""The economic and credit pages fetch their FRED series in parallel.

The prefetch only fills ``fred_fetch``'s cache before a page builds. These tests
pin that it asks for each listed series once with the page's dates, and that the
lists hold every series a builder names in the source, so a new series is not
left to load on its own.

Run:  cd backend && python -m pytest test_fred_prefetch.py -q
"""

from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "data"))

import api  # noqa: E402


def test_prefetch_requests_each_series_once_with_the_given_dates(monkeypatch):
    requested = []
    monkeypatch.setattr(api, "fred_fetch",
                        lambda sid, start, end: requested.append((sid, start, end)) or [])

    api._prefetch_fred(("GDP", "UNRATE", "DGS10"), "2011-01-01", "2026-12-06")

    assert sorted(requested) == [
        ("DGS10", "2011-01-01", "2026-12-06"),
        ("GDP", "2011-01-01", "2026-12-06"),
        ("UNRATE", "2011-01-01", "2026-12-06"),
    ]


def test_lists_hold_every_series_the_builders_name():
    with open(api.__file__, encoding="utf-8") as f:
        source = f.read()
    named = set(re.findall(r'fred_fetch\("([A-Z0-9]+)", start, end\)', source))
    listed = set(api._ECONOMIC_FRED_SERIES) | set(api._CREDIT_FRED_SERIES)

    assert named, "the source scan found no series; the pattern is stale"
    assert named - {"USREC"} <= listed  # USREC loads through fetch_recession_bands, with its own dates


def test_lists_have_no_duplicates():
    for series in (api._ECONOMIC_FRED_SERIES, api._CREDIT_FRED_SERIES):
        assert len(series) == len(set(series))
