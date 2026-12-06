# IntrinsicFinEd backend: review findings (2026-12-06)

Goal of the review: make sessions faster and the code simpler. Remove no functionality. Change no calculation result.
Inventory (the contract): `docs/analysis/2026-12-06-backend-inventory.md`. Route IDs (A.., B.., R.., J..) refer to it.

Status words. VERIFIED: the cited code was read and the finding is true. INFERRED: the code suggests it; nobody measured it.
"Number": YES means the correction changes a displayed number, so it is an owner decision and was not made.
"Done": the correction is in the branch `refactor/backend-review`.

## Where the time of a cold sector or industry page goes (measured on a database copy)

| Step | Before | After |
|---|---|---|
| By-year group aggregate, all 217 columns, one build | 40.4 s | 12.7 s (only the columns the readers use) |
| The same aggregate was built by `_group_valuation` AND by `_group_derived_metrics`, and again for each new group name | 2 builds + 1 per group | 1 build per group column, shared |
| `compute_cape` (group column `sector`) | 16.2 s | not changed |
| `compute_dcf` (group column `sector`) | 8.0 s | not changed |
| `_by_year_with_groups` | 4.9 s | not changed |
| `_group_excess_return` | 2.9 s | not changed |

## a. Inconsistencies

| ID | Finding | Status | Number | Done |
|---|---|---|---|---|
| I1 | Peer rosters disagree: the by-year aggregates keep primary listings only; `_group_excess_return` and `_industry_scorecard` do not, so a second listing counts twice. | VERIFIED | YES | no, owner decision |
| I2 | The industry scorecard (B3) builds its cells from the unfiltered roster and copies `valueScore` from the sector matrix (B2), which uses the filtered roster. | VERIFIED in part | YES | no, owner decision |
| I3 | `_by_year_with_groups` filters `IS NOT NULL`; every other group query uses `named_group_sql`. | VERIFIED | YES if blank groups exist | no, owner decision |
| I4 | Margin of safety is a percent in the ranking (B6) and a decimal on the individual page (B9). | VERIFIED | no | no (document the unit; the frontend depends on both) |
| I5 | The FX weight SQL existed in `api.py` and in `industry_averages.py` with the same text. | VERIFIED | no | DONE: one copy in `group_sql.py` |
| I6 | Year bounds (`MAX_YEAR`, `_CURRENT_MIN_YEAR`, FX spot year) freeze at import and go stale after 1 January until a restart. | VERIFIED | YES after a year change | no, owner decision |
| I7 | `_group_excess_return` keeps `"Reported Currency" = 'USD'`; a no-op on the USD warehouse, a filter on a legacy database. | VERIFIED | no | no (keep; legacy guard) |
| I8 | Quote, quotes and beta routes (B23, B25, B35) do not resolve aliases; individual routes do. | VERIFIED | YES for alias tickers | no, owner decision |
| I9 | Three FX-rate readers; `individualanalysis._FX_RATES_CACHE` opens a database path relative to the current folder. | VERIFIED | no | no |
| I10 | `rag/rarr.py` defaults `RAG_API_BASE` to port 8000 while the local site uses 8001; `rag/server.py` ignores `VAULT_DB`. | INFERRED | no | no (RAG server is protected) |
| I11 | `/api/economic` metric `number` values clash; "Unemployment Rate" appears twice. | INFERRED | no | no (copy is verbatim) |
| I12 | Docstring said "17 derived metrics"; the table has 10. | VERIFIED | no | DONE |

## b. Session speed

| ID | Finding | Status | Number | Done |
|---|---|---|---|---|
| S1 | Sector and industry pages built the 217-column aggregate twice per cold request and once more per new group name; the readers use about 21 columns. | VERIFIED, measured | no | DONE: `_group_averages_by_year` |
| S2 | `WHERE UPPER(ticker) = ?` on `tickers` cannot use the primary key: 17.9 ms per lookup against 0.02 ms. The ranking ran it twice per company. | VERIFIED, measured | no | DONE: `rows_for_ticker`, 7 sites |
| S3 | `WHERE UPPER(f.Ticker) = ?` on `financials` scans 565,197 rows: 620 ms warm. It ran on every individual-page build and every story, lab and worksheet call. | VERIFIED, measured | no | DONE: 3 sites, case-insensitive scan kept as fallback (one stored symbol is `True`) |
| S4 | A cold `/api/economic` fetched about 62 FRED series one after another. | VERIFIED, measured | no | DONE: `_prefetch_fred`, 8 at a time |
| S5 | `@cached` had no lock per key: callers that missed together each ran the full build. | VERIFIED | no | DONE: one build per key |
| S6 | The warm thread does not warm the group aggregate; `db` entries expire after 30 min. | VERIFIED | unknown (rates inside could be older) | no |
| S7 | `_sector_current_metrics` calls cached helpers per company-year (key format + global lock each time). | INFERRED | no | no |
| S8 | `_location_inputs` was cached with a list of `sqlite3.Row` in the key: it never hit and added one entry per call forever. | VERIFIED | no | DONE: decorator removed |
| S9 | Live Yahoo caps are fetched one ticker at a time (B4, B5, B32, B35). | INFERRED | no | no |
| S10 | The individual page reads `financials` twice and `tickers` three times. | VERIFIED | no | no (each read is now an index lookup) |
| S11 | RAG: `search` holds `_db_lock` across the Ollama embed call; `/define` and `/health` take the lock on the event loop. | lock VERIFIED, effect INFERRED | no | no (RAG server is protected) |
| S12 | `db.get_forward` (Yahoo) has no cache. | VERIFIED | no | no |
| S13 | `compute_cape` (16 s) and `compute_dcf` (8 s) run inside every cold `_group_valuation`. | measured | no | no (outside the approved plan) |

## c. Simplicity

| ID | Finding | Status | Done |
|---|---|---|---|
| C1 | `api.py` (8,120 lines) and `individualanalysis.py` (8,008 lines) hold every stage. | VERIFIED | no (another session edits `api.py`; a split blocks the merge) |
| C2 | About 650 lines of economic metrics repeat one shape. | INFERRED | no (the text is owner copy) |
| C3 | The reported-years filter was written twice. | VERIFIED | DONE: `_reported_years` |
| C4 | Four database connection styles (`db_conn`, raw connect in `industry_averages`, `md_connect`, `FinancialDB`). | VERIFIED | no |
| C5 | Comparative copy-paste: dominant-sector SQL 3x, history loop 3x. | VERIFIED in part | no |
| C6 | Story, lab and worksheet routes repeat one guard 9 times. | INFERRED | no |
| C7 | Six launch scripts copy the Python lookup, and the copies pick different matches. | INFERRED | no (outside the backend code) |
| C8 | The RAG route list lives in 4 places. | INFERRED | no (RAG server is protected) |
| C9 | `_norms_with_location(...) if _loc else _industry_growth_norms(...)`: the first already falls back. | VERIFIED | DONE |
| C10 | Five month-join helpers are one pattern. | INFERRED | no |

## d. Bugs and security

| ID | Finding | Status | Done |
|---|---|---|---|
| B1 | `fred_fetch` returns `[]` on any error and the cache keeps it 6 h; the economic payload is then cached 6 h more. Seen three times during this review. | VERIFIED, observed | DONE 2026-12-06: a failed FRED or Yahoo fetch is a marked fallback (`_Degraded`), kept 60 s; the economic and credit payloads built during a FRED failure are kept 60 s |
| B2 | Exception text reaches the client (`analysis_error = str(exc)`, `_guarded_block`). | VERIFIED | no |
| B3 | GET requests write the live database (PEG with a bare `except`, `edgar_events`, `xbrl_financials`). | VERIFIED in part | no |
| B4 | `/learn/unique` has no nginx location: 404 in production, hidden by the frontend. | VERIFIED | no (production configuration) |
| B5 | The local site starts both scheduler threads against the live databases. | INFERRED | no (launch script) |
| B6 | Silent fallbacks: a failed rate fetch gives rf 4.5% and ERP 4.5%; five group functions return `{}`; the page shows no sign. Observed: a FRED rate limit shifted every cost of equity by +0.58 points. | VERIFIED, observed | PART 2026-12-06: fallback rates and the three empty group blocks are kept 60 s, not 6 h or 30 min. Pages built from them still stay up to 30 min, and the page still shows no sign |
| B7 | `_FX_RATES_CACHE` swallows every error and can open an empty stub database. | VERIFIED | no |
| B8 | BulkSweep writes its success marker when every stage failed. | INFERRED | no |
| B9 | Scheduled tasks fail: the three `ValuationData` tasks point at a missing folder; MarketWeekly's sweep has not completed since 2026-08-17. | INFERRED | no |
| B10 | `ai_proxy` sends HTTP 200 before the upstream answers. | INFERRED | no |
| B11 | `/ask`, `/explain`, `/define` parse JSON with no guard. | INFERRED | no (RAG server is protected) |
| B12 | `_start_ranking_warm` has no running guard. | VERIFIED | no |

## Rejected after examination

- SQL injection: every SQL fragment built from a string is a code constant; request values are bound parameters.
- Secrets in code: none found.
- Blocking calls inside async backend routes: none.
- A new index for the latest-year query: the primary key covers it.
