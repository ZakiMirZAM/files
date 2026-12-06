"""Stress shocks for the DCF stress table: measured recession numbers, never guesses.

Pure functions. Each one returns figures with a short plain "source" text, and
None plus a reason where the data is missing. Nothing here scores, grades or
labels a company, and nothing raises on missing data.

  * recession_years: the fiscal years on file that overlap a recession period.
  * company_shocks / industry_shocks: revenue change, operating margin, margin
    change and ROE in those years, and the worst of each.
  * macro_shocks / indicators: today's level against the recession-peak level of
    the 10-year Treasury yield, the Baa spread, the high-yield spread and the
    implied equity premium; the yield-curve recession probability; the
    company's cash from operations, interest and total debt.
  * default_scenarios: the stress table's rows, each shock from the numbers above.
  * expected_value: probability-weighted value, refused unless the
    probabilities are complete.

The callers pass the data in (rows, a financials connection, a market-data
connection, recession bands from api.fetch_recession_bands); this module never
imports api.
"""
from __future__ import annotations

import datetime as _dt
import math
import statistics
from typing import Any, Iterable, Mapping, Optional, Sequence

from marketdata.fred_client import read_series
from valuation.inputs import row_val

# Published US recession dates (peak month to trough month), the two the
# warehouse (fiscal 2008 on) can overlap. End dates are the first day after the
# trough month, the same convention as api.fetch_recession_bands.
DEFAULT_BANDS: tuple[dict, ...] = (
    {"start": "2007-12-01", "end": "2009-07-01", "range": "Dec 2007 to Jun 2009"},
    {"start": "2020-02-01", "end": "2020-05-01", "range": "Feb 2020 to Apr 2020"},
)

_MIN_PEERS = 3        # fewer companies than this gives no industry median


def _finite(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _r(v: Optional[float], nd: int = 4) -> Optional[float]:
    return None if v is None else round(v, nd)


def _date(s: Any) -> Optional[_dt.date]:
    try:
        return _dt.date.fromisoformat(str(s)[:10])
    except (TypeError, ValueError):
        return None


def _bands(bands: Optional[Sequence[Mapping]]) -> list[tuple[_dt.date, _dt.date, str]]:
    """(start, end exclusive, range text) for each band that parses."""
    out = []
    for b in (bands if bands else DEFAULT_BANDS):
        s, e = _date(b.get("start")), _date(b.get("end"))
        if s and e and e > s:
            out.append((s, e, b.get("range") or f"{s.isoformat()} to {e.isoformat()}"))
    return out


def _year(row: Mapping) -> Optional[int]:
    try:
        return int(row["Calendar Year"])
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def _str(row: Mapping, col: str) -> Optional[str]:
    try:
        v = row[col]
    except (KeyError, IndexError):
        return None
    return None if v is None else str(v)


def _period(row: Mapping) -> Optional[tuple[_dt.date, _dt.date]]:
    """The fiscal year's span: the year to the period end "Date" when present,
    else the calendar year of "Calendar Year"."""
    end = _date(_str(row, "Date"))
    if end is not None:
        try:
            start = end.replace(year=end.year - 1) + _dt.timedelta(days=1)
        except ValueError:                       # 29 February
            start = end - _dt.timedelta(days=364)
        return start, end
    y = _year(row)
    return (_dt.date(y, 1, 1), _dt.date(y, 12, 31)) if y is not None else None


def _sorted_rows(rows: Iterable[Mapping]) -> list:
    return sorted((r for r in rows if _year(r) is not None), key=_year)


# ── Recession years ─────────────────────────────────────────────────────────

def recession_years(rows: Iterable[Mapping], bands: Optional[Sequence[Mapping]] = None) -> list[int]:
    """Fiscal years on file whose period overlaps a recession band, ascending.

    A fiscal year spans the twelve months to its period end ("Date"), or the
    calendar year when no date is stored. bands: [{"start", "end"}] ISO dates
    with an exclusive end (api.fetch_recession_bands); None or empty uses
    DEFAULT_BANDS."""
    spans = _bands(bands)
    out = set()
    for row in rows:
        p, y = _period(row), _year(row)
        if p is None or y is None:
            continue
        if any(p[0] < e and s <= p[1] for s, e, _ in spans):
            out.add(y)
    return sorted(out)


# ── Company and industry shocks ─────────────────────────────────────────────

def _ratios(row: Mapping, prev: Optional[Mapping]) -> dict:
    """Revenue change, operating margin, change in margin and ROE of one year."""
    rev = row_val(row, "Revenue")
    op = row_val(row, "Operating Income")
    ni = row_val(row, "Net Income")
    eq = row_val(row, "Total Stockholders Equity")
    margin = op / rev if rev and rev > 0 and op is not None else None
    prev_rev = row_val(prev, "Revenue") if prev is not None else None
    prev_op = row_val(prev, "Operating Income") if prev is not None else None
    prev_margin = (prev_op / prev_rev
                   if prev_rev and prev_rev > 0 and prev_op is not None else None)
    return {
        "revenueChange": (rev / prev_rev - 1.0
                          if rev is not None and prev_rev and prev_rev > 0 else None),
        "operatingMargin": margin,
        "marginChange": (margin - prev_margin
                         if margin is not None and prev_margin is not None else None),
        # Negative book equity gives no ROE (not a loss).
        "roe": ni / eq if ni is not None and eq is not None and eq > 0 else None,
    }


_SHOCK_KEYS = ("revenueChange", "operatingMargin", "marginChange", "roe")


def _worst(per_year: list[dict]) -> dict:
    """The lowest value of each measure across the years, with its year."""
    out = {}
    for k in _SHOCK_KEYS:
        vals = [(y[k], y["year"]) for y in per_year if y.get(k) is not None]
        v, yr = min(vals) if vals else (None, None)
        out[k] = {"value": _r(v), "year": yr}
    return out


def company_shocks(rows: Iterable[Mapping], years: Sequence[int]) -> dict:
    """The company's revenue change against the prior year, operating margin,
    change in margin and ROE (net income over year-end stockholders' equity) in
    each recession year on file, and the worst of each.

    Returns {"available", "reason", "years": [{"year", "revenueChange",
    "operatingMargin", "marginChange", "roe"}], "missingYears", "worst":
    {measure: {"value", "year"}}, "source"}. A measure with no data is None."""
    rows = _sorted_rows(rows)
    by_year = {_year(r): r for r in rows}
    per_year, missing = [], []
    for y in sorted(set(years)):
        row = by_year.get(y)
        if row is None:
            missing.append(y)
            continue
        per_year.append({"year": y, **{k: _r(v) for k, v in _ratios(row, by_year.get(y - 1)).items()}})
    worst = _worst(per_year)
    has_any = any(worst[k]["value"] is not None for k in _SHOCK_KEYS)
    return {
        "available": has_any,
        "reason": None if has_any else "The company has no filing on file for a recession year.",
        "years": per_year,
        "missingYears": missing,
        "worst": worst,
        "source": ("The company's own filings in each fiscal year that overlaps a recession; "
                   "revenue change is against the year before."),
    }


_INDUSTRY_YEAR_SQL = """
SELECT f."Revenue", f."Operating Income", f."Net Income", f."Total Stockholders Equity",
       p."Revenue", p."Operating Income"
FROM financials f
JOIN tickers t ON t.ticker = f.Ticker
LEFT JOIN financials p
  ON p.Ticker = f.Ticker
 AND CAST(p."Calendar Year" AS INTEGER) = CAST(f."Calendar Year" AS INTEGER) - 1
WHERE t.industry = ? AND CAST(f."Calendar Year" AS INTEGER) = ?
  AND f."Revenue" > 0 AND f."Market Cap" > 0
"""


def _median(vals: list[float]) -> Optional[float]:
    return statistics.median(vals) if len(vals) >= _MIN_PEERS else None


def industry_shocks(conn, industry: Optional[str], years: Sequence[int]) -> dict:
    """The industry's median revenue change, operating margin, change in margin
    and ROE in each recession year, from the financials table.

    Same universe as story_dcf.industry_ranges (companies in the industry with
    revenue and a market cap that year). Ratios only: each is unitless within its
    own filer, so nothing is converted. Bands drop broken figures: margin within
    -100% to 100%, revenue change -90% to +300%, ROE within -100% to 100% on
    positive equity. A median needs three companies.

    Returns {"available", "reason", "industry", "years": [{"year",
    "revenueChange", "operatingMargin", "marginChange", "roe", "companies",
    "counts": {measure: n}}], "worst", "source"}."""
    base = {"industry": industry, "years": [], "worst": _worst([]),
            "source": ("The median of the industry's companies on file in each fiscal year "
                       "that overlaps a recession.")}
    if not industry:
        return {**base, "available": False, "reason": "The company has no industry on file."}
    per_year = []
    try:
        for y in sorted(set(years)):
            vals: dict[str, list[float]] = {k: [] for k in _SHOCK_KEYS}
            n = 0
            for rev, op, ni, eq, prev_rev, prev_op in conn.execute(_INDUSTRY_YEAR_SQL, (industry, y)):
                n += 1
                if op is not None and abs(op / rev) <= 1.0:
                    m = op / rev
                    vals["operatingMargin"].append(m)
                    if prev_rev and prev_rev > 0 and prev_op is not None \
                            and abs(prev_op / prev_rev) <= 1.0:
                        vals["marginChange"].append(m - prev_op / prev_rev)
                if prev_rev and prev_rev > 0 and -0.9 <= rev / prev_rev - 1.0 <= 3.0:
                    vals["revenueChange"].append(rev / prev_rev - 1.0)
                if ni is not None and eq is not None and eq > 0 and abs(ni / eq) <= 1.0:
                    vals["roe"].append(ni / eq)
            per_year.append({"year": y, **{k: _r(_median(v)) for k, v in vals.items()},
                             "companies": n, "counts": {k: len(v) for k, v in vals.items()}})
    except Exception as exc:  # noqa: BLE001 - a missing table is missing data, never a crash
        return {**base, "available": False, "reason": f"The industry figures could not be read ({exc})."}
    worst = _worst(per_year)
    has_any = any(worst[k]["value"] is not None for k in _SHOCK_KEYS)
    return {**base, "available": has_any,
            "reason": None if has_any else ("Fewer than three companies in the industry have "
                                            "figures for a recession year."),
            "years": per_year, "worst": worst}


# ── Market series ───────────────────────────────────────────────────────────

# id -> (name, stored in percent?, source text, compare by calendar year?)
_MACRO = {
    "DGS10": ("tenYearTreasury", True, "10-year Treasury yield, FRED series DGS10", False),
    "BAA10Y": ("baaSpread", True, "Baa corporate yield minus the 10-year Treasury, FRED series BAA10Y", False),
    "BAMLH0A0HYM2": ("highYieldSpread", True, "High-yield option-adjusted spread, FRED series BAMLH0A0HYM2", False),
    # Annual points, one per year, so a recession is matched by calendar year.
    "ERP_IMPLIED": ("impliedEquityPremium", False,
                    "Implied equity risk premium of the S&P 500, solved each year from index "
                    "earnings, dividends and the 10-year yield", True),
}


def _read(conn, series_id: str) -> list:
    try:
        return read_series(conn, series_id) if conn is not None else []
    except Exception:  # noqa: BLE001 - missing data, never a crash
        return []


def _monthly(obs: list) -> dict[str, float]:
    by: dict[str, list[float]] = {}
    for o in obs:
        by.setdefault(o.date[:7], []).append(o.value)
    return {m: sum(v) / len(v) for m, v in sorted(by.items())}


def _in_band(date: str, spans, by_year: bool) -> Optional[str]:
    d = _date(date)
    if d is None:
        return None
    for s, e, text in spans:
        if by_year:
            if s.year <= d.year <= (e - _dt.timedelta(days=1)).year:
                return text
        elif s <= d < e:
            return text
    return None


def _largest_year_rise(obs: list, scale: float) -> Optional[dict]:
    """The largest rise of the monthly average over any twelve months."""
    months = _monthly(obs)
    best = None
    for m, v in months.items():
        prior = f"{int(m[:4]) - 1}{m[4:]}"
        if prior in months:
            rise = (v - months[prior]) * scale
            if best is None or rise > best["value"]:
                best = {"value": round(rise, 4), "from": prior, "to": m}
    return best


def _series_levels(conn, series_id: str, spans) -> dict:
    name, pct, source, by_year = _MACRO[series_id]
    scale = 0.01 if pct else 1.0
    obs = _read(conn, series_id)
    out = {"series": series_id, "source": source, "today": None, "recessionPeak": None,
           "change": None, "reason": None}
    if not obs:
        return {**out, "reason": f"Series {series_id} is not in the market database."}
    last = obs[-1]
    out["today"] = {"value": round(last.value * scale, 4), "date": last.date}
    peak = None
    for o in obs:
        band = _in_band(o.date, spans, by_year)
        if band and (peak is None or o.value > peak[0]):
            peak = (o.value, o.date, band)
    if peak is None:
        return {**out, "reason": (f"The stored history of {series_id} starts {obs[0].date}, after "
                                  "the recession periods, so there is no recession peak.")}
    out["recessionPeak"] = {"value": round(peak[0] * scale, 4), "date": peak[1], "recession": peak[2]}
    out["change"] = round((peak[0] - last.value) * scale, 4)
    return out


def macro_shocks(market_conn, bands: Optional[Sequence[Mapping]] = None) -> dict:
    """Today's level and the highest level inside a recession band for the
    10-year Treasury yield, the Baa spread, the high-yield spread and the implied
    equity premium, as fractions (4.91% is 0.0491), plus change = peak minus
    today. The 10-year entry also carries largestYearRise: the biggest rise of
    its monthly average over any twelve months on file.

    Returns {name: {"series", "source", "today": {"value", "date"} | None,
    "recessionPeak": {"value", "date", "recession"} | None, "change", "reason"}}
    with names tenYearTreasury, baaSpread, highYieldSpread, impliedEquityPremium."""
    spans = _bands(bands)
    out = {}
    for sid, (name, pct, _, _) in _MACRO.items():
        out[name] = _series_levels(market_conn, sid, spans)
    obs = _read(market_conn, "DGS10")
    out["tenYearTreasury"]["largestYearRise"] = _largest_year_rise(obs, 0.01) if obs else None
    return out


# ── Indicators ──────────────────────────────────────────────────────────────

_PROBIT_A, _PROBIT_B = -0.5333, -0.6330


def recession_probability(spread_pct_points: float) -> float:
    """P = Phi(-0.5333 - 0.6330 x spread), spread = 10-year minus 3-month
    Treasury yield in percentage points."""
    z = _PROBIT_A + _PROBIT_B * spread_pct_points
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


_PROB_SOURCE = ("Chance of a US recession within 12 months from the gap between the 10-year "
                "and 3-month Treasury yields (monthly averages, FRED DGS10 and DGS3MO), "
                "by the published yield-curve formula P = Phi(-0.5333 - 0.6330 x gap).")


def _probability(conn) -> dict:
    base = {"value": None, "spread": None, "month": None, "source": _PROB_SOURCE, "reason": None}
    ten, three = _monthly(_read(conn, "DGS10")), _monthly(_read(conn, "DGS3MO"))
    if not three:
        return {**base, "reason": "Series DGS3MO (3-month Treasury) is not loaded in the market "
                                  "database yet, so the yield-curve probability cannot be computed."}
    if not ten:
        return {**base, "reason": "Series DGS10 (10-year Treasury) is not in the market database."}
    common = sorted(set(ten) & set(three))
    if not common:
        return {**base, "reason": "The 10-year and 3-month series share no month on file."}
    m = common[-1]
    spread = ten[m] - three[m]
    return {**base, "value": round(recession_probability(spread), 4),
            "spread": round(spread, 4), "month": m}


def _erp_history(conn) -> Optional[dict]:
    vals = [o.value for o in _read(conn, "ERP_IMPLIED")]
    if not vals:
        return None
    return {"min": round(min(vals), 4), "median": round(statistics.median(vals), 4),
            "max": round(max(vals), 4), "count": len(vals)}


def indicators(market_conn, latest_row: Optional[Mapping],
               bands: Optional[Sequence[Mapping]] = None) -> dict:
    """The figures shown beside the stress table.

    Returns {"recessionProbability": {"value", "spread", "month", "source",
    "reason"}, "macro": macro_shocks(...), "equityPremiumHistory": {"min",
    "median", "max", "count"} | None, "company": {"fiscalYear",
    "cashFromOperations", "interestExpense", "totalDebt", "cashToInterest",
    "debtToCash", "source", "reasons": {field: text}}}. Company money figures are
    the latest row's own (USD in the warehouse)."""
    return {
        "recessionProbability": _probability(market_conn),
        "macro": macro_shocks(market_conn, bands),
        "equityPremiumHistory": _erp_history(market_conn),
        "company": _company_cover(latest_row),
    }


def _company_cover(row: Optional[Mapping]) -> dict:
    out = {"fiscalYear": None, "cashFromOperations": None, "interestExpense": None,
           "totalDebt": None, "cashToInterest": None, "debtToCash": None,
           "source": "The company's latest annual filing on file.", "reasons": {}}
    if row is None:
        out["reasons"]["all"] = "No filing is on file for the company."
        return out
    cfo = row_val(row, "Operating Cash Flow")
    if cfo is None:
        cfo = row_val(row, "Net Cash Provided By Operating Activities")
    interest = row_val(row, "Interest Expense")
    debt = row_val(row, "Total Debt")
    if interest == 0 and debt and debt > 0:
        # A stored zero against real debt is missing data, not free borrowing.
        interest = None
        out["reasons"]["interestExpense"] = ("Interest expense is stored as zero against real "
                                             "debt, so it is treated as missing.")
    for k, v in (("cashFromOperations", cfo), ("interestExpense", interest), ("totalDebt", debt)):
        out[k] = v
        if v is None and k not in out["reasons"]:
            out["reasons"][k] = "Not on file in the latest filing."
    out["fiscalYear"] = _year(row)
    if cfo is not None and interest and interest > 0:
        out["cashToInterest"] = round(cfo / interest, 2)
    if debt is not None and cfo and cfo > 0:
        out["debtToCash"] = round(debt / cfo, 2)
    return out


# ── Scenarios ───────────────────────────────────────────────────────────────

SHOCK_KEYS = ("revenueChange", "marginToday", "marginRecoveryYears", "riskFreeChange",
              "equityPremiumChange", "defaultSpreadChange", "growthYearsFactor",
              "failureProbabilityStep", "roeLevel")

MARGIN_RECOVERY_YEARS = 3
_FAILURE_STEP_SOURCE = ("One rating class lower; used only by models that carry a chance "
                        "of failure.")


def _scenario(sid: str, name: str, shocks: Optional[dict] = None, sources: Optional[dict] = None,
              reason: Optional[str] = None) -> dict:
    return {"id": sid, "name": name, "available": reason is None, "reason": reason,
            "shocks": {k: (shocks or {}).get(k) for k in SHOCK_KEYS},
            "sources": dict(sources or {})}


def _pct(v: float) -> str:
    return f"{v * 100:.1f}%"


def _unavailable(sid: str, name: str, shocks: Optional[dict]) -> Optional[dict]:
    if not shocks or not shocks.get("available"):
        return _scenario(sid, name, reason=(shocks or {}).get("reason")
                         or "No figures for a recession year are available.")
    return None


def _company_scenario(shocks: Optional[dict]) -> dict:
    sid, name = "company_recession", "Company's worst recession year"
    missing = _unavailable(sid, name, shocks)
    if missing:
        return missing
    w = shocks["worst"]
    s, src = {}, {}
    if w["revenueChange"]["value"] is not None:
        s["revenueChange"] = w["revenueChange"]["value"]
        src["revenueChange"] = (f"The company's revenue change in fiscal "
                                f"{w['revenueChange']['year']}, the lowest in a recession year.")
    if w["operatingMargin"]["value"] is not None:
        s["marginToday"] = w["operatingMargin"]["value"]
        s["marginRecoveryYears"] = MARGIN_RECOVERY_YEARS
        src["marginToday"] = (f"The company's operating margin in fiscal "
                              f"{w['operatingMargin']['year']}, the lowest in a recession year.")
        src["marginRecoveryYears"] = (f"The margin returns to the target in "
                                      f"{MARGIN_RECOVERY_YEARS} years.")
    if w["roe"]["value"] is not None:
        s["roeLevel"] = w["roe"]["value"]
        src["roeLevel"] = (f"The company's return on equity in fiscal {w['roe']['year']}, "
                           "the lowest in a recession year; used by the equity models.")
    s["failureProbabilityStep"] = 1
    src["failureProbabilityStep"] = _FAILURE_STEP_SOURCE
    return _scenario(sid, name, s, src)


def _industry_scenario(shocks: Optional[dict], company_margin: Optional[float]) -> dict:
    """Revenue takes the industry median change; the margin moves by the industry
    median change in margin from the company's own margin (another company's
    margin level is not this company's); ROE is not applied, for the same reason."""
    sid, name = "industry_recession", "Industry in that recession"
    missing = _unavailable(sid, name, shocks)
    if missing:
        return missing
    w = shocks["worst"]
    s, src = {}, {}
    if w["revenueChange"]["value"] is not None:
        s["revenueChange"] = w["revenueChange"]["value"]
        src["revenueChange"] = (f"The industry median revenue change in fiscal "
                                f"{w['revenueChange']['year']}, the lowest in a recession year.")
    mc = w["marginChange"]["value"]
    if mc is not None and mc < 0 and _finite(company_margin):
        s["marginToday"] = round(company_margin + mc, 4)
        s["marginRecoveryYears"] = MARGIN_RECOVERY_YEARS
        src["marginToday"] = (f"The company's margin today moved by the industry median change "
                              f"in margin in fiscal {w['marginChange']['year']} "
                              f"({mc * 100:+.1f} points).")
        src["marginRecoveryYears"] = (f"The margin returns to the target in "
                                      f"{MARGIN_RECOVERY_YEARS} years.")
    elif mc is not None and mc >= 0:
        src["marginToday"] = ("No change: the industry median margin did not fall in a "
                              "recession year.")
    elif mc is not None:
        src["marginToday"] = "No change: the company's margin today is not given."
    src["roeLevel"] = ("Not applied: the industry median return on equity is a level for "
                       "other companies.")
    s["failureProbabilityStep"] = 1
    src["failureProbabilityStep"] = _FAILURE_STEP_SOURCE
    return _scenario(sid, name, s, src)


def _higher_rates(macro: Optional[dict]) -> dict:
    name = "Higher rates"
    t = (macro or {}).get("tenYearTreasury") or {}
    if t.get("change") is not None and t["change"] > 0:
        p = t["recessionPeak"]
        return _scenario("higher_rates", name, {"riskFreeChange": t["change"]},
                         {"riskFreeChange": (f"10-year Treasury yield at its recession high "
                                             f"({_pct(p['value'])} on {p['date']}) against today's "
                                             f"{_pct(t['today']['value'])}.")})
    rise = t.get("largestYearRise")
    if rise and rise["value"] > 0:
        return _scenario("higher_rates", name, {"riskFreeChange": rise["value"]},
                         {"riskFreeChange": (f"The largest twelve-month rise in the 10-year "
                                             f"Treasury yield on file, {rise['from']} to "
                                             f"{rise['to']}; the recession highs are below "
                                             "today's yield.")})
    return _scenario("higher_rates", name, reason=t.get("reason")
                     or "No 10-year Treasury history is available to measure a rate rise.")


def _credit_squeeze(macro: Optional[dict]) -> dict:
    name = "Credit squeeze"
    macro = macro or {}
    baa, erp = macro.get("baaSpread") or {}, macro.get("impliedEquityPremium") or {}
    s, src = {}, {}
    if baa.get("change") is not None and baa["change"] > 0:
        p = baa["recessionPeak"]
        s["defaultSpreadChange"] = baa["change"]
        src["defaultSpreadChange"] = (f"Baa spread at its recession high ({_pct(p['value'])} on "
                                      f"{p['date']}) against today's {_pct(baa['today']['value'])}.")
    if erp.get("change") is not None and erp["change"] > 0:
        p = erp["recessionPeak"]
        s["equityPremiumChange"] = erp["change"]
        src["equityPremiumChange"] = (f"Implied equity premium in the recession year "
                                      f"({_pct(p['value'])}, {p['date'][:4]}) against today's "
                                      f"{_pct(erp['today']['value'])}.")
    elif erp.get("today") is not None:
        src["equityPremiumChange"] = ("No change: the implied equity premium on file was not "
                                      "higher in a recession year than today.")
    if "defaultSpreadChange" not in s:
        return _scenario("credit_squeeze", name, reason=baa.get("reason")
                         or "The Baa spread was not wider in a recession than today.")
    s["failureProbabilityStep"] = 1
    src["failureProbabilityStep"] = _FAILURE_STEP_SOURCE
    return _scenario("credit_squeeze", name, s, src)


def default_scenarios(company: Optional[dict], industry: Optional[dict],
                      macro: Optional[dict], *, company_margin: Optional[float] = None) -> list[dict]:
    """The stress table's rows, in order: base, company_recession,
    industry_recession, higher_rates, credit_squeeze, shorter_advantage, custom.

    company / industry / macro are the outputs of company_shocks,
    industry_shocks and macro_shocks; company_margin is the company's operating
    margin today (the model's current margin), which the industry row moves by
    the industry's median change in margin. Each row: {"id", "name", "available",
    "reason", "shocks": {every SHOCK_KEYS key, None = no change}, "sources":
    {shock key: text}}. Shock units: revenueChange a fraction of base revenue;
    marginToday an absolute operating margin for year 1; marginRecoveryYears
    whole years; riskFreeChange, equityPremiumChange, defaultSpreadChange
    fractions added; growthYearsFactor multiplies the high-growth years;
    failureProbabilityStep rating classes; roeLevel an absolute ROE."""
    return [
        _scenario("base", "Base"),
        _company_scenario(company),
        _industry_scenario(industry, company_margin),
        _higher_rates(macro),
        _credit_squeeze(macro),
        _scenario("shorter_advantage", "Shorter advantage period", {"growthYearsFactor": 0.5},
                  {"growthYearsFactor": "The years of growth with excess returns are cut by half."}),
        _scenario("custom", "Your scenario"),
    ]


# ── Expected value ──────────────────────────────────────────────────────────

def expected_value(values: Sequence[Optional[float]],
                   probabilities: Sequence[Optional[float]]) -> dict:
    """Sum of value x probability across the scenarios.

    Refused ({"applicable": False, "reason"}) unless the lists are the same
    length, every probability is between 0 and 1 and they sum to 1 within 0.001,
    and every scenario with a probability above 0 has a value. A scenario with
    no value is ignored only when its probability is 0.
    Returns {"applicable": True, "value", "probabilitySum"}."""
    if len(values) != len(probabilities) or not values:
        return {"applicable": False, "reason": "Each scenario needs one value and one probability."}
    if not all(_finite(p) and 0.0 <= p <= 1.0 for p in probabilities):
        return {"applicable": False, "reason": "Every probability must be between 0% and 100%."}
    total = sum(probabilities)
    if abs(total - 1.0) > 0.001:
        return {"applicable": False,
                "reason": f"The probabilities sum to {total * 100:.1f}%, not 100%."}
    ev = 0.0
    for v, p in zip(values, probabilities):
        if p == 0:
            continue
        if not _finite(v):
            return {"applicable": False,
                    "reason": "A scenario with a probability above 0% has no value."}
        ev += v * p
    return {"applicable": True, "value": round(ev, 2), "probabilitySum": round(total, 4)}


# ── Stress table: every method priced under every scenario ──────────────────
#
# Imports for this half only: the table re-prices the page's own forecast
# through the DCF lab (dcf_lab.py), so it needs the lab glue, the story glue
# and the page's EVA function. The pure shock readers above need none of them.

import dataclasses  # noqa: E402

import individualanalysis as ia  # noqa: E402
from dcf_lab import (BOUNDS as LAB_BOUNDS, lab_defaults, lab_inputs_from_body,  # noqa: E402
                     lab_model, lab_ready, wacc_factory_for)
from dcf_lab_equity import build_equity_lab, equity_lab_defaults  # noqa: E402
from story_dcf import build_story_forecast, story_inputs_from_body  # noqa: E402
from valuation.lab import LabInputs, LabModel, value_lab  # noqa: E402
from valuation.story import (StoryInputs, TEN_YEAR_DEFAULT_RATE,  # noqa: E402
                             stable_growth as _story_stable_growth)

# The 10-year default rates from the best rating class to the worst.
_DEFAULT_RATES_ASCENDING = tuple(sorted(TEN_YEAR_DEFAULT_RATE.values()))

PRICE_GROWTH_BAND = (-0.10, 0.60)

STRESS_NOTE = ("The table holds adverse scenarios only: each row prices the same company "
               "with the stated shocks laid over its numbers.")

_METHOD_NAMES = {
    "model": "Model",
    "yourNumbers": "Your numbers",
    "story": "Story",
    "eva": "Economic value added",
    "priceGrowth": "Revenue growth the price needs",
    "dividend": "Dividends",
    "bankFcfe": "Bank cash flow to equity",
    "excessReturn": "Excess return",
}


def _half_up(x: float) -> int:
    return int(math.floor(x + 0.5))


def _clamp(name: str, value: float, notes: list) -> float:
    """value inside dcf_lab.BOUNDS[name]; a clamp is written to notes."""
    lo, hi = LAB_BOUNDS[name]
    if value < lo or value > hi:
        kept = min(max(value, lo), hi)
        notes.append(f"{name} was held at {kept:g}, the end of its allowed range ({lo:g} to {hi:g}).")
        return kept
    return value


def apply_shocks(base: LabInputs, shocks: Optional[Mapping], *, defaults: Mapping,
                 notes: Optional[list] = None) -> LabInputs:
    """The scenario's shocks laid over a set of lab inputs; a new LabInputs.

    defaults: dcf_lab.lab_defaults(...)["inputs"], the numbers in force where
    base leaves a field None. A shock key that is missing or None changes
    nothing, so no shocks return base itself. Every reason a shock is not
    applied, and every clamp to dcf_lab.BOUNDS, is appended to notes.

      * revenueChange x: base revenue in force times (1 + x).
      * growthYearsFactor f: highGrowthYears and fadeYears in force times f,
        each rounded half up, at least 0. Applied before the margin, so the
        margin path fits the new period.
      * marginToday m: the margin of year 1. marginRecoveryYears r: the year the
        margin reaches its target (the lab's marginYears), clamped to 1 to the
        number of forecast years. With zero forecast years neither is applied.
        A marginYears the base gave that no longer fits the period is clamped.
      * riskFreeChange, equityPremiumChange, defaultSpreadChange: added to the
        rate in force. Without a flat cost of capital the risk-free rate and
        the equity premium go into the site's cost of capital function (whose
        pre-tax cost of debt is risk-free + spread, so it moves with the
        risk-free rate), and a spread change sets the pre-tax cost of debt to
        the cost in force + riskFreeChange + defaultSpreadChange. With a flat
        cost of capital W in force:
            W' = W + riskFreeChange
                   + (1 - debt weight) x beta x equityPremiumChange
                   + debt weight x defaultSpreadChange x (1 - marginal tax)
        with the debt weight, beta (None means 1.0) and marginal tax in force.
        Stable growth in force above the new risk-free rate is lowered to it
        (the lab enforces the same ceiling).
      * failureProbabilityStep k: a failure probability in force above 0
        moves k times to the next higher 10-year default rate of a rating class
        (TEN_YEAR_DEFAULT_RATE); a probability of 0 is not changed.
      * roeLevel: read by the equity models only; ignored here."""
    notes = notes if notes is not None else []
    s = {k: v for k, v in (shocks or {}).items() if k in SHOCK_KEYS and _finite(v)}
    if not s:
        return base
    changes: dict = {}

    def force(field: str, key: str):
        v = getattr(base, field)
        return v if v is not None else defaults.get(key)

    if "revenueChange" in s:
        rev = force("base_revenue", "baseRevenue")
        if _finite(rev):
            changes["base_revenue"] = _clamp("baseRevenue", rev * (1.0 + s["revenueChange"]), notes)

    n_high = int(force("high_years", "highGrowthYears") or 0)
    n_fade = int(force("fade_years", "fadeYears") or 0)
    if "growthYearsFactor" in s:
        f = max(0.0, s["growthYearsFactor"])
        n_high = int(_clamp("highGrowthYears", _half_up(n_high * f), notes))
        n_fade = int(_clamp("fadeYears", _half_up(n_fade * f), notes))
        changes["high_years"], changes["fade_years"] = n_high, n_fade
    total = n_high + n_fade

    if "marginToday" in s or "marginRecoveryYears" in s:
        if total == 0:
            notes.append("The margin shock is not applied: these numbers have no forecast years "
                         "for the margin to recover in.")
        else:
            if "marginToday" in s:
                changes["margin_today"] = _clamp("marginToday", s["marginToday"], notes)
            if "marginRecoveryYears" in s:
                r = _half_up(s["marginRecoveryYears"])
                kept = min(max(r, 1), total)
                if kept != r:
                    notes.append(f"The margin recovery was held at {kept} years, the forecast "
                                 f"years available.")
                changes["margin_years"] = kept
    if "margin_years" not in changes and base.margin_years is not None and base.margin_years > total:
        changes["margin_years"] = total if total >= 1 else None
        notes.append("The year the margin reaches its target was moved inside the shorter period.")

    d_rf = s.get("riskFreeChange", 0.0)
    d_erp = s.get("equityPremiumChange", 0.0)
    d_spread = s.get("defaultSpreadChange", 0.0)
    if base.wacc is not None:
        if d_rf or d_erp or d_spread:
            wd = force("debt_weight", "debtWeight") or 0.0
            beta = force("beta", "beta")
            beta = 1.0 if beta is None else beta
            tm = force("marginal_tax", "marginalTax") or 0.0
            changes["wacc"] = _clamp("wacc", base.wacc + d_rf + (1.0 - wd) * beta * d_erp
                                     + wd * d_spread * (1.0 - tm), notes)
        rf_new = (defaults.get("riskFree") or 0.0) + d_rf
    else:
        rf_now = force("risk_free", "riskFree")
        if d_rf and _finite(rf_now):
            changes["risk_free"] = _clamp("riskFree", rf_now + d_rf, notes)
        if d_erp:
            erp_now = force("equity_premium", "equityPremium")
            if _finite(erp_now):
                changes["equity_premium"] = _clamp("equityPremium", erp_now + d_erp, notes)
        if d_spread or (base.cost_of_debt is not None and d_rf):
            kd = force("cost_of_debt", "costOfDebt")
            if not _finite(kd):
                notes.append("The spread shock is not applied: the company has no cost of debt "
                             "on file.")
            else:
                changes["cost_of_debt"] = _clamp("costOfDebt", kd + d_rf + d_spread, notes)
        rf_new = changes.get("risk_free", rf_now)
    g = force("stable_growth", "stableGrowth")
    if _finite(rf_new) and _finite(g) and g > rf_new + 1e-12:
        changes["stable_growth"] = _clamp("stableGrowth", rf_new, notes)
        notes.append("Stable growth was lowered to the new risk-free rate, its ceiling.")

    step = s.get("failureProbabilityStep")
    if step is not None and step >= 1:
        p = force("failure_probability", "failureProbability") or 0.0
        if p <= 0:
            notes.append("No chance of failure is set, so the failure shock does not apply.")
        else:
            new = p
            for _ in range(int(step)):
                nxt = next((r for r in _DEFAULT_RATES_ASCENDING if r > new + 1e-12), None)
                if nxt is None:
                    notes.append("The chance of failure is already at or above the worst rating "
                                 "class's default rate.")
                    break
                new = nxt
            if new != p:
                changes["failure_probability"] = _clamp("failureProbability", new, notes)
    return dataclasses.replace(base, **changes) if changes else base


def story_as_lab(story_forecast: Mapping) -> LabInputs:
    """The numbers a priced story used, as lab inputs, so a story is stressed
    through the same lab path as every other FCFF method.

    story_forecast: story_dcf.build_story_forecast(...) (applicable). The story
    runs on the page's rounded assumptions and the rates in its waccBuild, so
    those are passed too: base revenue, margin today, tax, return on capital,
    shares, risk-free rate, equity premium and beta. Then the growth used, the
    target margin, the reinvestment method and sales to capital, the stable
    return, the stage years that ran, the failure probability and distress
    proceeds, and the story's stable growth min(rf, max(0, growth)), which is
    never above the risk-free rate, so the lab always accepts it."""
    a, c, wb = story_forecast["assumptions"], story_forecast["storyChecks"], story_forecast["waccBuild"]
    stages = c["stages"]
    n_high, n_fade = int(stages["nHigh"]), int(stages["nTransition"])
    g_used = c["revenueGrowth"]["used"]
    rf = c["riskFreeRate"]
    margin_today = a["operatingMarginCurrent"]
    if n_high + n_fade == 0 and (c["inputs"].get("targetMargin") or {}).get("status") == "applied":
        # A 1-stage story runs its margin from today.
        margin_today = a["operatingMarginTarget"]
    shares = a["dilutedShares"]
    roic = a.get("roic")
    return LabInputs(
        base_revenue=a["baseRevenue"], revenue_growth=g_used,
        high_years=n_high, fade_years=n_fade,
        stable_growth=_story_stable_growth(g_used, rf),
        margin_today=margin_today, target_margin=a["operatingMarginTarget"],
        tax_rate=a["taxRate"], reinvestment=a["reinvestmentMethod"],
        return_on_capital=roic if _finite(roic) and roic > 0 else None,
        sales_to_capital=a.get("salesToCapital"), stable_return=a.get("stableRoic"),
        risk_free=wb["riskFreeRate"], equity_premium=wb["equityRiskPremium"], beta=wb.get("beta"),
        cash=story_forecast.get("cash") or 0.0, debt=story_forecast.get("grossDebt") or 0.0,
        minority_interest=story_forecast.get("minorityInterest") or 0.0, shares=shares,
        failure_probability=c["failureProbability"],
        distress_proceeds=c["distressPerShare"] * shares,
    )


# ── Cells ───────────────────────────────────────────────────────────────────

_NO_SHOCK = "No shock is set for this scenario."
_LAB_UNSOLVABLE = ("These numbers do not produce a solvable valuation: the operating profit is "
                   "not positive, or the stable-phase cost of capital does not clear the stable "
                   "growth rate.")


def _join(notes: list) -> Optional[str]:
    seen = list(dict.fromkeys(n for n in notes if n))
    return " ".join(seen) if seen else None


def _run_lab(forecast: dict, latest: Mapping, lab: LabInputs,
             model: Optional[LabModel] = None) -> Optional[dict]:
    """value_lab on the page's model: the same call build_lab_forecast makes.
    model replaces lab_model(forecast) for the story column (story_model)."""
    return value_lab(model or lab_model(forecast), lab, wacc_factory_for(forecast, latest))


def story_model(forecast: dict, story_forecast: Mapping) -> LabModel:
    """The lab model a story is stressed on. The page's model, except where the
    story runs with no stable return: a story keeps the model's stable return
    only on the earnings method (valuation.story.resolve_story), and a lab
    input cannot say "none", so the model's stable return is cleared here."""
    model = lab_model(forecast)
    if story_forecast["assumptions"].get("stableRoic") is None and model.roic_stable is not None:
        model = dataclasses.replace(model, roic_stable=None)
    return model


def _eva_of_run(v: dict, latest: Mapping) -> Optional[float]:
    """The page's EVA method (individualanalysis._eva_valuation) on one lab run,
    with the arguments compute_forecast gives it: the run's rows, invested
    capital of the latest row, the cost of capital at the run's beta, stable
    growth, the equity bridge and the shares."""
    rows, kw = v["engine"]["rows"], v["kwargs"]
    if not rows:
        return None
    eva = ia._eva_valuation(
        rows, invested_capital0=ia._invested_capital(latest), wacc=v["waccOfBeta"](kw["beta_high"]),
        g_term=kw["g_stable"], equity_adjust=kw["equity_adjust"], shares=kw["shares"],
        horizon=len(rows))
    return None if eva is None else eva["intrinsicPerShare"]


def _usable_price(forecast: dict) -> Optional[float]:
    if ((forecast.get("priceComparison") or {}).get("applicable")) is False:
        return None
    price = forecast.get("currentPrice")
    return price if _finite(price) and price > 0 else None


def _price_growth(forecast: dict, latest: Mapping, lab: LabInputs) -> tuple:
    """(growth, note): the revenue growth at which the lab's value equals
    today's price, by the page's own reverse DCF scan
    (individualanalysis._reverse_dcf_scan: a 1-point grid over
    PRICE_GROWTH_BAND, every crossing bisected, the root nearest the growth in
    force) with the lab as valuer. Stable growth stays where the lab puts it,
    as on the page."""
    price = _usable_price(forecast)
    if price is None:
        return None, "No usable current price is on file, so there is no growth to solve for."
    model, factory = lab_model(forecast), wacc_factory_for(forecast, latest)
    first = value_lab(model, lab, factory)
    if first is None:
        return None, _LAB_UNSOLVABLE
    kw = first["kwargs"]

    def valuer(g: float, _g_term: float) -> Optional[float]:
        out = value_lab(model, dataclasses.replace(lab, revenue_growth=g), factory)
        return None if out is None else out["valuePerShare"]

    scan = ia._reverse_dcf_scan(
        base_revenue=kw["base_revenue"], margin_cur=kw["margin_cur"], margin_tgt=kw["margin_tgt"],
        tax=kw["tax"], roic=kw["roic_high"], wacc=first["waccOfBeta"](kw["beta_high"]),
        rf_eff=first["riskFreeUsed"], equity_adjust=kw["equity_adjust"], shares=kw["shares"],
        price=price, g_base=kw["g_high"], hist_growth=None,
        reinvest_method=kw["reinvest_method"], sales_to_capital=kw["sales_to_capital"],
        valuer=valuer, band=PRICE_GROWTH_BAND)
    if scan is None:
        return None, "No growth in the range gives a value with these numbers."
    if scan["status"] == "solved":
        return scan["impliedGrowth"], None
    lo, hi = PRICE_GROWTH_BAND
    if scan["status"] == "below_band":
        return None, (f"Even a {abs(lo) * 100:.0f}% yearly revenue decline gives a value above "
                      "the price.")
    return None, f"Even {hi * 100:.0f}% yearly revenue growth gives a value below the price."


# ── Equity columns (dividend, bank FCFE, excess return) ─────────────────────
# Priced through dcf_lab_equity (the equity lab): an empty body is the page's
# own run, to the cent. Each scenario lays over its roeLevel, riskFreeChange
# and equityPremiumChange only.

# table method id -> equity lab model id
_EQUITY_IDS = (("dividend", "dividend"), ("bankFcfe", "fcfe"), ("excessReturn", "excessReturn"))
_EQUITY_NO_SHOCK = "None of this scenario's shocks applies to this model, so its value is unchanged."


def equity_body(model_id: str, inputs: Mapping, shocks: Optional[Mapping],
                notes: Optional[list] = None) -> dict:
    """The equity lab body for one scenario. inputs: that model's numbers in
    force (equity_lab_defaults(...)["models"][model_id]["inputs"]).

      * riskFreeChange, equityPremiumChange: added to the model's risk-free
        rate and equity premium (the cost of equity is rebuilt by CAPM).
      * roeLevel: the return on equity of the bank FCFE and excess-return
        models; not applied when it is not above 0 (neither model values a
        loss), and not applied to the dividend model, which has no return on
        equity for the forecast years.
      * Stable growth stays at the model's number, lowered to the new risk-free
        rate when that falls below it (the equity lab would otherwise re-derive
        it from the moved inputs).
    Every other shock is not read. Returns {} when nothing applies."""
    notes = notes if notes is not None else []
    s = {k: v for k, v in (shocks or {}).items() if k in SHOCK_KEYS and _finite(v)}
    body: dict = {}
    d_rf, d_erp = s.get("riskFreeChange", 0.0), s.get("equityPremiumChange", 0.0)
    if d_rf:
        body["riskFree"] = inputs["riskFree"] + d_rf
    if d_erp:
        body["equityPremium"] = max(0.0, inputs["equityPremium"] + d_erp)
    if "roeLevel" in s:
        if model_id == "dividend":
            notes.append("The dividend model has no return on equity for the forecast years, "
                         "so the return on equity shock is not applied.")
        elif s["roeLevel"] <= 0:
            notes.append("A return on equity at or below zero cannot be valued by this model, "
                         "so the return on equity shock is not applied.")
        else:
            body["returnOnEquity"] = s["roeLevel"]
    if body:
        rf_used = body.get("riskFree", inputs["riskFree"])
        g = inputs.get("stableGrowth")
        if _finite(g):
            body["stableGrowth"] = min(g, rf_used)
            if g > rf_used + 1e-12:
                notes.append("Stable growth was lowered to the new risk-free rate, its ceiling.")
    return body


def _equity_columns(analysis: Optional[Mapping]) -> list:
    """The equity methods the company's page values: [{"id", "name",
    "available", "reason", "cell": callable(shocks) -> (value, note)}]. A
    model the page could not value is left out."""
    defaults = equity_lab_defaults(analysis) if analysis else {"applicable": False}
    if not defaults.get("applicable"):
        return []
    out = []
    for mid, lab_id in _EQUITY_IDS:
        model = defaults["models"].get(lab_id) or {}
        if not model.get("applicable"):
            continue

        def cell(shocks, _id=lab_id, _inputs=model["inputs"]):
            notes: list = []
            body = equity_body(_id, _inputs, shocks, notes)
            if shocks and not body:
                notes.append(_EQUITY_NO_SHOCK)
            run = build_equity_lab(analysis, _id, body)
            if run.get("applicable") is False:
                return None, _join(notes + [run.get("reason")])
            return run["intrinsicPerShare"], _join(notes)
        out.append({"id": mid, "name": _METHOD_NAMES[mid], "available": True, "reason": None,
                    "cell": cell})
    return out


# ── The table ───────────────────────────────────────────────────────────────

def _lab_method(mid: str, forecast: dict, latest: Mapping, base: LabInputs,
                defaults: Mapping, model: Optional[LabModel] = None) -> dict:
    def cell(shocks):
        notes: list = []
        v = _run_lab(forecast, latest, apply_shocks(base, shocks, defaults=defaults, notes=notes),
                     model)
        if v is None:
            return None, _join(notes + [_LAB_UNSOLVABLE])
        return v["valuePerShare"], _join(notes)
    return {"id": mid, "name": _METHOD_NAMES[mid], "available": True, "reason": None, "cell": cell}


def _methods(forecast, latest, analysis, lab, story) -> list:
    methods: list = []
    if lab_ready(forecast) and _run_lab(forecast, latest, LabInputs()) is not None:
        defaults = lab_defaults(forecast, latest)["inputs"]
        model_base = LabInputs()
        methods.append(_lab_method("model", forecast, latest, model_base, defaults))
        if lab is not None:
            methods.append(_lab_method("yourNumbers", forecast, latest, lab, defaults))
        if story is not None:
            sf = build_story_forecast(forecast, latest, story)
            if sf.get("applicable") is not False:
                methods.append(_lab_method("story", forecast, latest, story_as_lab(sf), defaults,
                                           story_model(forecast, sf)))
        if (forecast.get("eva") or {}).get("intrinsicPerShare") is not None:
            def eva_cell(shocks):
                notes: list = []
                v = _run_lab(forecast, latest,
                             apply_shocks(model_base, shocks, defaults=defaults, notes=notes))
                if v is None:
                    return None, _join(notes + [_LAB_UNSOLVABLE])
                value = _eva_of_run(v, latest)
                if value is None:
                    return None, _join(notes + ["Economic value added needs forecast years and "
                                                "invested capital."])
                return value, _join(notes)
            methods.append({"id": "eva", "name": _METHOD_NAMES["eva"], "available": True,
                            "reason": None, "cell": eva_cell})

        def growth_cell(shocks):
            notes: list = []
            g, note = _price_growth(forecast, latest,
                                    apply_shocks(model_base, shocks, defaults=defaults, notes=notes))
            return g, _join(notes + [note])
        methods.append({"id": "priceGrowth", "name": _METHOD_NAMES["priceGrowth"],
                        "available": True, "reason": None, "unit": "rate", "cell": growth_cell})
    methods.extend(_equity_columns(analysis))
    return methods


def _has_shock(shocks: Optional[Mapping]) -> bool:
    return any(_finite(v) for k, v in (shocks or {}).items() if k in SHOCK_KEYS)


def _expected(methods: list, rows: list, probabilities: Mapping) -> tuple:
    ids = [r["id"] for r in rows]
    unknown = [k for k in probabilities if k not in ids]
    probs = [probabilities.get(i) for i in ids]
    probs = [0.0 if p is None else p for p in probs]
    total = sum(probs) if all(_finite(p) for p in probs) else None
    out = {}
    for m in methods:
        if unknown:
            out[m["id"]] = {"applicable": False,
                            "reason": "A probability is given for a scenario that is not in the table."}
        elif m.get("unit") == "rate":
            out[m["id"]] = {"applicable": False,
                            "reason": "An expected value is taken over values per share, not over "
                                      "growth rates."}
        else:
            out[m["id"]] = expected_value([r["cells"][m["id"]]["value"] for r in rows], probs)
    return out, (round(total, 4) if total is not None else None)


def stress_table(forecast: Optional[dict], latest: Mapping, analysis: Optional[Mapping], *,
                 scenarios: Sequence[Mapping], lab: Optional[LabInputs] = None,
                 story: Optional[StoryInputs] = None,
                 probabilities: Optional[Mapping] = None) -> dict:
    """Value per share of each method under each scenario, and its change from
    the method's own base value (no shocks), which equals the page's value.

    Methods: model (the untouched lab), yourNumbers (when lab is given), story
    (when story is given; the priced story run through the lab, story_as_lab),
    eva (the page's EVA method on the model's stressed rows), priceGrowth (the
    revenue growth today's price needs, a rate: cells carry "unit": "rate"),
    and the equity models the page values (dividend, bankFcfe, excessReturn,
    through the equity lab; see equity_body). A method that does not apply is
    left out. A scenario that is unavailable, or has no shock set, gets no
    values. probabilities {scenarioId: p}: a missing scenario counts as 0;
    "expected" holds expected_value per method (refused unless they sum to 1).
    Never mutates forecast or analysis."""
    methods = _methods(forecast, latest, analysis, lab, story)
    if not methods:
        f = forecast or {}
        return {"applicable": False,
                "reason": f.get("notApplicableReason") or f.get("reason")
                or "No valuation method on the page can be stressed for this company."}
    base_runs = {m["id"]: m["cell"]({}) for m in methods}
    base_values = {k: v[0] for k, v in base_runs.items()}
    out_rows = []
    for sc in scenarios:
        shocks = {k: (sc.get("shocks") or {}).get(k) for k in SHOCK_KEYS}
        cells = {}
        for m in methods:
            nd = 4 if m.get("unit") == "rate" else 2
            if not m["available"]:
                value, note = None, m["reason"]
            elif sc["id"] == "base":
                value, note = base_runs[m["id"]]
            elif not sc.get("available", True):
                value, note = None, sc.get("reason")
            elif not _has_shock(shocks):
                value, note = None, _NO_SHOCK
            else:
                value, note = m["cell"](shocks)
            base = base_values[m["id"]]
            cell = {"value": value,
                    "changeFromBase": (round(value - base, nd)
                                       if _finite(value) and _finite(base) else None),
                    "note": note}
            if m.get("unit"):
                cell["unit"] = m["unit"]
            cells[m["id"]] = cell
        out_rows.append({"id": sc["id"], "name": sc["name"], "available": sc.get("available", True),
                         "reason": sc.get("reason"), "shocks": shocks,
                         "sources": dict(sc.get("sources") or {}), "cells": cells})
    expected, psum = None, None
    if probabilities is not None:
        expected, psum = _expected(methods, out_rows, probabilities)
    return {
        "applicable": True,
        "methods": [{**{k: m[k] for k in ("id", "name", "available", "reason")},
                     **({"unit": m["unit"]} if m.get("unit") else {})} for m in methods],
        "scenarios": out_rows,
        "expected": expected,
        "probabilitySum": psum,
    }


# ── The route's payload ─────────────────────────────────────────────────────

def _with_overrides(scenarios: list, overrides: Optional[Mapping]) -> list:
    """The reader's shock edits laid over the default rows, as new dicts. A
    number replaces the shock and its source reads "Your number."; null removes
    the shock. The base row takes no edits. A row with no measured data becomes
    available once the reader sets a shock on it."""
    overrides = overrides or {}
    out = []
    for sc in scenarios:
        edits = overrides.get(sc["id"]) if sc["id"] != "base" else None
        shocks, sources = dict(sc["shocks"]), dict(sc["sources"])
        if not edits:
            out.append({**sc, "shocks": shocks, "sources": sources})
            continue
        for k, v in edits.items():
            if k not in SHOCK_KEYS:
                continue
            shocks[k] = v
            if v is None:
                sources.pop(k, None)
            else:
                sources[k] = "Your number."
        available = bool(sc["available"]) or _has_shock(shocks)
        out.append({**sc, "shocks": shocks, "sources": sources, "available": available,
                    "reason": None if available else sc["reason"]})
    return out


def build_stress(forecast: Optional[dict], latest: Optional[Mapping], analysis: Optional[Mapping],
                 rows: Sequence[Mapping], market_conn, db_conn, *, body: Optional[Mapping] = None,
                 bands: Optional[Sequence[Mapping]] = None) -> dict:
    """The dcf-stress route's payload.

    body (camelCase, already validated by the route): {"lab": lab inputs |
    null, "story": story inputs | null, "shocks": {scenarioId: {shockKey:
    number | null}} | null, "probabilities": {scenarioId: p} | null}. Either
    connection may be None: that data is then unavailable with a reason, and
    nothing raises. bands: api.fetch_recession_bands(...) output, else
    DEFAULT_BANDS. Never mutates forecast, analysis or rows."""
    body = body or {}
    rows = list(rows or [])
    years = recession_years(rows, bands)
    company = company_shocks(rows, years)
    industry_name = (analysis or {}).get("industry")
    if db_conn is None:
        industry = {"available": False, "reason": "The financials database is not available.",
                    "industry": industry_name, "years": [], "worst": _worst([]),
                    "source": None}
    else:
        industry = industry_shocks(db_conn, industry_name, years)
    macro = macro_shocks(market_conn, bands)
    margin = ((forecast or {}).get("engineInputs") or {}).get("marginCurrent")
    scenarios = _with_overrides(default_scenarios(company, industry, macro, company_margin=margin),
                                body.get("shocks"))
    lab = lab_inputs_from_body(body["lab"]) if body.get("lab") else None
    story = story_inputs_from_body(body["story"]) if body.get("story") else None
    if latest is None:
        table = {"applicable": False, "reason": "No filing is on file for the company."}
    else:
        table = stress_table(forecast, latest, analysis, scenarios=scenarios, lab=lab, story=story,
                             probabilities=body.get("probabilities"))
    return {
        "applicable": bool(table.get("applicable")),
        "table": table,
        "indicators": indicators(market_conn, latest, bands),
        "shockSources": {"company": company, "industry": industry, "macro": macro},
        "recessionYears": years,
        "note": STRESS_NOTE,
    }
