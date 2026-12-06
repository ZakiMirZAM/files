"""A ticker lookup uses the primary key, and still finds a symbol stored in another case.

``WHERE UPPER(Ticker) = ?`` cannot use the index, so every company page scanned
all of ``financials``. ``group_sql.rows_for_ticker`` tries the exact match first
and keeps the case-insensitive scan for the symbols the warehouse stores in
another case (``True``).

Run:  cd backend && python -m pytest test_ticker_lookup.py -q
"""

from __future__ import annotations

import os
import sqlite3
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))

from group_sql import rows_for_ticker  # noqa: E402

SQL = 'SELECT Ticker, yr FROM financials WHERE {ticker_match} AND yr >= ? ORDER BY yr'


@pytest.fixture
def conn():
    c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE financials (Ticker TEXT, yr INTEGER, PRIMARY KEY (Ticker, yr))")
    c.executemany("INSERT INTO financials VALUES (?, ?)",
                  [("AAPL", 2024), ("AAPL", 2025), ("True", 2024), ("True", 2025), ("MSFT", 2025)])
    return c


def _scan_result(c, symbol, year):
    return c.execute(SQL.replace("{ticker_match}", "UPPER(Ticker) = ?"), (symbol, year)).fetchall()


@pytest.mark.parametrize("symbol", ["AAPL", "MSFT", "TRUE", "NOPE"])
def test_same_rows_as_the_case_insensitive_scan(conn, symbol):
    assert rows_for_ticker(conn, SQL, "Ticker", (symbol, 2024)) == _scan_result(conn, symbol, 2024)


def test_exact_match_does_not_run_the_scan(conn):
    statements: list[str] = []
    conn.set_trace_callback(statements.append)
    rows_for_ticker(conn, SQL, "Ticker", ("AAPL", 2024))
    assert len(statements) == 1 and "UPPER" not in statements[0]


def test_symbol_in_another_case_falls_back_to_the_scan(conn):
    statements: list[str] = []
    conn.set_trace_callback(statements.append)
    rows = rows_for_ticker(conn, SQL, "Ticker", ("TRUE", 2024))
    assert [r[0] for r in rows] == ["True", "True"]
    assert len(statements) == 2 and "UPPER" in statements[1]
