"""The SQL fragment every group query has to carry, written once.

The warehouse holds BOTH a NULL sector or industry and an empty-string one, and
a query that tests only for NULL lets the blank through as a group of its own:
the sector list grew a nameless eleventh row, and the industry averages grew a
nameless industry that every blank-labelled company was averaged into.

The fragment was typed out at eighteen call sites across ``api.py``,
``industry_averages.py``, ``comparitivestockanalysis.py``,
``connections/bundle.py`` and the two ``industry_structure`` modules, so
dropping the TRIM half at one of them was a one-character mistake nobody would
see in review. ``backend/test_blank_group_guard.py`` asserts that every group
query goes through here.

Dependency free on purpose: the modules that need it sit in three different
packages and one of them is imported by the others.
"""

from __future__ import annotations

from datetime import date


def named_group_sql(col: str) -> str:
    """``<col> IS NOT NULL AND TRIM(<col>) <> ''`` for a column expression.

    ``col`` is written exactly as the query spells it, table alias included:
    ``named_group_sql("t.industry")``, ``named_group_sql("sector")``.
    """
    return f"{col} IS NOT NULL AND TRIM({col}) <> ''"


# FX-normalised size weight shared by the by-year group aggregates. Requires the
# query to carry `LEFT JOIN fx_rates x ON x.currency = f."Reported Currency"`.
# USD / NULL currency -> 1.0 per unit; a known currency -> its usd_per_unit; an
# unknown currency -> NULL (the row drops from both numerator and denominator).
# A row's market cap is as-of its OWN fiscal year end, so it must be converted at
# THAT year's exchange rate. Using the spot rate for every year understates a 2016
# JPY filer by ~28% and a KRW filer by ~19% while inflating EUR/GBP by ~8% — a
# systematic mis-weighting between currency blocs that grows the further back the
# chart goes.
#
# Exception: the company's most recent stored year carries a SPOT cap (
# `refresh_market_caps` overwrites it every week), so pairing it with a spot FX
# rate is the correct as-of match. `FX_SPOT_FROM_YEAR` is that boundary.
#
# Any query using FX_WEIGHT_SQL MUST carry BOTH joins in FX_JOIN_SQL.
FX_SPOT_FROM_YEAR = date.today().year - 1

FX_JOIN_SQL = (
    ' LEFT JOIN fx_rates x ON x.currency = f."Reported Currency"'
    " LEFT JOIN fx_rates_hist xh ON xh.currency = f.\"Reported Currency\""
    ' AND xh.year = CAST(f."Calendar Year" AS INTEGER)'
)

FX_WEIGHT_SQL = (
    'f."Market Cap" * COALESCE('
    # historical years -> that year's rate
    f'CASE WHEN CAST(f."Calendar Year" AS INTEGER) < {FX_SPOT_FROM_YEAR} '
    'THEN xh.usd_per_unit END, '
    # latest year (spot cap) / no historical rate -> spot
    'x.usd_per_unit, '
    # USD or unknown currency -> 1.0; anything else -> NULL (row drops out)
    "CASE WHEN f.\"Reported Currency\" = 'USD' "
    "OR f.\"Reported Currency\" IS NULL THEN 1.0 ELSE NULL END)"
)


def rows_for_ticker(conn, sql: str, column: str, params: tuple) -> list:
    """Rows of a query that filters on one ticker symbol.

    ``sql`` carries ``{ticker_match}`` where the predicate goes, ``column`` is the
    ticker column as the query spells it, and ``params`` holds the symbol in upper
    case at that position.

    The exact match runs first because it uses the primary key. The
    case-insensitive match scans the whole table, so it runs only when the exact
    match finds nothing: the warehouse stores a few symbols in another case
    (``True``).
    """
    rows: list = []
    for match in (f"{column} = ?", f"UPPER({column}) = ?"):
        rows = conn.execute(sql.replace("{ticker_match}", match), params).fetchall()
        if rows:
            break
    return rows
