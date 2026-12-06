"""The group pages share one by-year aggregate.

The sector and industry pages read size-weighted averages by (year, group) for
the Value Score and for the extra tiles. Both readers take them from
``api._group_averages_by_year``, which scans ``financials`` once per group
column and keeps only the columns a reader uses.

These tests pin two things: the shared aggregate holds the same numbers as the
full-width aggregate for every column a reader uses, and a second reader or a
second group name does not scan again.

Run:  cd backend && python -m pytest test_group_aggregate.py -q
"""

from __future__ import annotations

import os
import sqlite3
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "data"))

SECTORS = {"Technology": ("AAA", "BBB", "CCC"), "Energy": ("DDD", "EEE", "FFF")}


@pytest.fixture
def api_on_warehouse(tmp_path, monkeypatch):
    """api with get_db() on a two-sector, two-year warehouse and an empty cache."""
    import financial_db

    import api

    db = financial_db.FinancialDB(str(tmp_path / "f.db"))
    conn = sqlite3.connect(db.db_path)
    conn.execute("CREATE TABLE IF NOT EXISTS security_map "
                 "(symbol TEXT PRIMARY KEY, cik TEXT, is_primary INTEGER)")
    for sector, tickers in SECTORS.items():
        for i, ticker in enumerate(tickers, start=1):
            conn.execute(
                "INSERT INTO tickers (ticker, name, sector, industry) VALUES (?, ?, ?, ?)",
                (ticker, ticker, sector, sector + " Sub"))
            for year in (2024, 2025):
                conn.execute(
                    'INSERT INTO financials (Ticker, "Calendar Year", "Reported Currency", '
                    '"Market Cap", "Revenue", "Net Income", "Total Assets", '
                    '"Total Stockholders Equity", "ROE", "Current Ratio") '
                    "VALUES (?, ?, 'USD', ?, ?, ?, ?, ?, ?, ?)",
                    (ticker, year, i * 1.0e9, i * 4.0e8, i * 5.0e7, i * 8.0e8,
                     i * 3.0e8, 0.10 * i, 1.0 + i))
    conn.execute("INSERT OR REPLACE INTO fx_rates(currency, usd_per_unit, asof) "
                 "VALUES ('USD', 1.0, '2026-01-01')")
    conn.commit()
    conn.close()

    monkeypatch.setattr(api, "get_db", lambda: db)
    api.invalidate_cache("db")
    yield api, db
    api.invalidate_cache("db")


def test_shared_aggregate_matches_the_full_width_aggregate(api_on_warehouse):
    import industry_averages

    api, db = api_on_warehouse
    shared = api._group_averages_by_year("sector")
    full = industry_averages.compute_sector_averages_by_year(db)

    assert set(shared) == set(full) == {2024, 2025}
    for year, groups in shared.items():
        assert set(groups) == set(full[year]) == set(SECTORS)
        for group, entry in groups.items():
            assert entry == {key: full[year][group][key] for key in entry}

    read_by_score = {m for m, *_ in industry_averages.SCORE_METRICS} - {"CAPE (approx)"}
    read_by_tiles = {row[3] for row in api._GROUP_EXTRA_METRICS}
    assert read_by_score | read_by_tiles <= set(shared[2025]["Technology"])


def test_readers_and_group_names_share_one_scan(api_on_warehouse, monkeypatch):
    api, _ = api_on_warehouse
    scans = []
    real = api.compute_sector_averages_by_year
    monkeypatch.setattr(api, "compute_sector_averages_by_year",
                        lambda *a, **k: scans.append(1) or real(*a, **k))
    monkeypatch.setattr(api, "compute_cape", lambda db, col: {})
    monkeypatch.setattr(api, "compute_dcf", lambda db, col, **k: {})
    monkeypatch.setattr(api, "get_live_wacc_params", lambda: {"rf": 0.04, "erp": 0.045})

    valuation = api._group_valuation("sector")
    tech = api._group_derived_metrics("sector", "Technology")
    energy = api._group_derived_metrics("sector", "Energy")

    assert len(scans) == 1
    assert set(valuation) == set(SECTORS)
    assert all(v["valueScore"] is not None for v in valuation.values())
    turnover = next(m for m in tech if m["name"] == "Asset Turnover")
    assert [round(p["value"], 6) for p in turnover["trend"]] == [0.5, 0.5]
    assert energy
