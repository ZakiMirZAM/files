# IntrinsicFinEd backend: functionality inventory (2026-12-06)

This inventory is the contract for the backend review. Every item must still work after the work.
Line numbers are from the tree at 11:00 on 2026-12-06. A route `/api/filing-pdf` (file `backend/filing_pdf.py`) was added to `backend/api.py` during the review and is not in the tables.

---

# Part 1: backend/api.py lines 1 to 5000

# Functionality inventory: backend/api.py lines 1 to 5000

Scope: `C:\Users\Zaki_Mir\Downloads\files\backend\api.py` lines 1 to 5000, read on 2026-12-06. This is a read-only map. No file in the repo changed.
This file is the contract for later refactors. A refactor must keep every route, input, output key, cache prefix, env var and startup behavior listed here, unless the owner approves a change.

Abbreviations:
- FDB = `financials.db` (path from `FINANCIALS_DB`, default `<repo>/financials.db`).
- MDB = `backend/market_data.db` (path from `MARKET_DATA_DB`).
- "cached(p, t)" = the `@cached` decorator, key prefix `p`, TTL `t`.
- Default limit = slowapi `default_limits=["120/minute"]` per IP (api.py:350), applied by `SlowAPIMiddleware` to routes with no own `@limiter.limit`.

---

## 1. ROUTES

12 routes are in this range. The next route, `GET /api/sector-metrics` (api.py:5016), belongs to part 2.

| ID | Method + path | Handler (api.py line) | Inputs | Output | DB + tables | Caches | External network | Auth / rate limit |
|---|---|---|---|---|---|---|---|---|
| A1 | GET `/api/filing-document` | `filing_document_endpoint` (1087) | query `url` (required, max_length 300) | `HTMLResponse` with header `Content-Security-Policy: default-src 'none'; img-src https://www.sec.gov data:; style-src 'unsafe-inline'`. 404 "Filing document not available" when the URL fails the allowlist or the fetch fails | None. `betas.edgar_client.fetch_filing_document` stores the document in its own disk cache (`max_age_days=36500`) | edgar_client disk cache (100 years) | www.sec.gov. Only URLs that match `_ARCHIVE_DOC_RE` (edgar_client.py:208) pass | none / 30/min |
| A2 | GET `/api/health` | `health` (1102) | none | `ok`, `db_exists`, `min_year` (2012), `max_year` (`MAX_YEAR`, frozen at import), `cache_entries` (`len(_cache)`) | None. Checks only `DB_PATH.exists()` | reads `_cache` size | none | none / default 120/min |
| A3 | POST `/api/cache/clear` | `clear_cache` (1114) | header `X-Admin-Token`; query `prefix` (default `""` = everything) | `dropped`, `remaining` | none | Drops `_cache` keys that start with `prefix`. Prefix `econ` also drops `db:connections_endpoint*`. Always runs `side_caches.clear_side_caches(prefix)` first | none | `require_admin` / 5/min |
| A4 | POST `/api/daily-update` | `trigger_daily_update` (1169) | header `X-Admin-Token`; query `ticker` (repeatable list, default None = all). Each ticker must match `TICKER_PATTERN`, else 422 | `{status:"started", tickers: [..] or "all"}` or `{status:"already_running", state}` | Writes FDB through subprocess `python data/daily_update.py --db <FDB> --quiet [--ticker ...]` (timeout 30 min) | After the run: `invalidate_cache("db")`; on a full run also `invalidate_cache("fx")` (this also drops `fxhist`). Then `_start_ranking_warm()` | Through the subprocess (yfinance, inferred, not traced) | `require_admin` / 5/min. Runs on a daemon thread. `_update_lock` guards `_update_state` |
| A5 | GET `/api/daily-update` | `daily_update_status` (1195) | header `X-Admin-Token` | `_update_state`: `running`, `started_at`, `finished_at`, `result{exit, stdout_tail, stderr_tail}`, `error` | none | none | none | `require_admin` / 5/min |
| A6 | GET `/api/economic` | `economic` (2055) | none (Request only) | `section:"economic"`, `scopeKey:"global"`, `title`, `subtitle`, `metrics` (list of Metric dicts), `recessionBands`, `commodities`, `treasuryYields`, `fedModel`, `sp500Valuation` | MDB: `shiller_sp500` (cape, earnings), `macro_series` (series `ERP_IMPLIED`, `GEPUCURRENT`, `USEPUINDXD`, `GPR`, `AAII_ALLOC_STOCKS/BONDS/CASH`), plus tables read inside `md_expected_returns` and `md_market_inputs.get_current_sp500_projection` (not traced). Damodaran workbooks in `MD_CACHE_DIR` (file cache) | cached(`econ`, 6h). Inner: `fred_fetch` cached(`fred`, 6h) per (series, start, end); `fetch_recession_bands` cached(`fred-rec`, 24h); `yahoo_monthly` cached(`yahoo`, 6h) | FRED observations API: about 60 distinct series on a cold build, called one after another (timeout 20 s each). Yahoo via `yfinance.download` for `GC=F`, `SI=F`. Damodaran downloads through `md_damodaran` (inferred; file-cached) | none / 30/min |
| A7 | GET `/api/credit-banks` | `credit_banks` (2570) | none | Same shape as A6: `section:"credit"`, `scopeKey`, `title`, `subtitle`, `metrics` (17), `recessionBands`, `commodities:[]`, `treasuryYields:[]`, `fedModel:null`, `sp500Valuation:null` | none | cached(`econ`, 6h). Inner `fred` 6h, `fred-rec` 24h | FRED: 17 series + `USREC` | none / 30/min |
| A8 | GET `/api/sector-etf/{sector}` | `sector_etf_endpoint` (2604) | path `sector` (`GROUP_PATTERN`) | `ticker`, `label`, `history` [{period, value}], `latest`, `asOf`. All null/empty when `MARKETDATA_OK` is False. 404 when no ETF maps to the sector | Not traced (`md_sector_etf.fetch_price_history`, `latest_price`) | cached(`etf`, 15 min) | Yahoo price history (per comment at 2596; not traced) | none / 30/min |
| A9 | GET `/api/industries` | `list_industries` (2783) | none | list of `{name, companies, sector}`, sorted by companies desc, then name. Only industries in `_servable_industries()` | FDB: `tickers`; `_servable_industries` (2813, uncached itself) reads `financials`, `tickers`, `fx_rates`, `security_map` | cached(`db`, 30 min) | none | none / default 120/min. Also called by `_warm_large_rankings` |
| A10 | GET `/api/sectors` | `list_sectors` (2846) | none | list of `{name, companies}` | FDB: `tickers` | cached(`db`, 30 min) | none | none / default 120/min. Also called by `_warm_benchmark_matrices` |
| A11 | GET `/api/industry/{industry}` | `industry_endpoint` (3893) -> `_group_section("industry", ...)` (3655) | path `industry` (`GROUP_PATTERN`), then `urllib.parse.unquote` | `section:"industry"`, `scopeKey`, `title`, `subtitle`, `metrics` (8 base + up to 10 derived + up to 5 equity tiles), `recessionBands:[]`, `valuation{cape, dcfIntrinsic, marginOfSafety, fcfGrowthUsed, valueScore}`, `lifecycle`, `scorecard{valueScore, rank, peers, integrity}` or null. 404 "No data for industry=..." | FDB: `financials`, `tickers`, `security_map`, `fx_rates`, `fx_rates_hist` (`_by_year_with_groups`); same tables via `industry_averages` (`compute_cape`, `compute_dcf`, `compute_industry_averages_by_year`, which open their own connections); `computed_betas` when `BETA_RESOLVER=on` (`_group_excess_return`). Scorecard via `_industry_scorecard` (part 2) | No route cache. Inner: `_by_year_with_groups`, `_group_valuation`, `_group_derived_metrics` (per group name), `_group_excess_return`, `_integrity_inputs`, all cached(`db`, 30 min); `get_live_wacc_params` cached(`macro`, 6h) | FRED `DGS10` through `get_live_wacc_params` (cached); MDB read for the implied ERP | none / default 120/min |
| A12 | GET `/api/sector/{sector}` | `sector_endpoint` (3898) -> `_group_section("sector", ...)` | path `sector` (`GROUP_PATTERN`), then `unquote` | Same keys as A11 with `section:"sector"`. Scorecard from `_sector_current_metrics()` | As A11 with `compute_sector_averages_by_year`. Scorecard matrix reads `financials`, `tickers`, `security_map`, `computed_betas` (opt.), `fx_rates`, `fx_rates_hist`, and `financials_quarterly` (only when `TTM_MODE=on`) | As A11, plus `_sector_current_metrics` cached(`db`, 30 min), `_fx_rates` cached(`fx`, 24h), `_fx_hist` cached(`fxhist`, 6h) | As A11 | none / default 120/min |

### Metric numbering contract for A6 (frontend matches by `name`, not `number`)

- Core list (2116-2386): numbers 1-29 and 62-65.
- `_extended_economic_metrics` (1726): 30-41, 42 (5Y breakeven), 43-61, 66, 67. Note: two metrics use number 56.
- `_marketdata_metrics` (1424): 51 (CAPE), 23 (S&P 500 Earnings Yield), 42 (ERP implied), 52/53/54 (GEPU, US EPU, GPR), 68 (expected return, optional), 69 (AAII, optional).
- `treasuryYields`: 80, 81, 82, 83.
- `commodities`: 8 specs (Copper, Gold, Silver, Wheat, WTI Crude, Brent Crude, Henry Hub NatGas, Heavy Trucks); each item `{label, ticker, source, unit, price, volatility12m}`. Items with no prices are skipped.
- `fedModel` (`_build_fed_model`, 1308): `earningsYieldTrend`, `forwardEarningsYieldTrend`, `treasuryYieldTrend`, `treasurySeries`, `snapshot`.
- `sp500Valuation` (`_sp500_valuation`, 1636): projection dict + `analystGrowth`, `projectedEarnings`, or null.

### Non-route helpers in range that part-2 routes depend on (keep their contracts)

`get_live_wacc_params` (967), `get_nominal_gdp_growth` (1039), `get_historical_wacc_params` (1066), `_location_inputs` (3056), `_norms_with_location` (3088), `_industry_growth_norms` (3100), `_industry_roic_aggregate` (3158), `_expected_inflation` (3212), `_industry_sales_to_capital` (3230), `_industry_roic` (3278), `_sector_current_metrics` (4950), `_company_metrics` (4343), `_metric_intermediates` (4315), `_mc_to_usd` (4239), `_live_cap_in_row_currency` (4145), `_RowWithMarketCap` (4124), `_SECTOR_LENS` / `_Lens` (4471-4722), `_aggregate_weighted_columns` (4747), `_per_year_columns` (4807), `_augment_matrix_scoring` (4871), `_FX_*_SQL` (2920-2951), `_cb_beta` / `_cb_join` (290, 298).

---

## 2. STARTUP

Import-time work (before any hook):
- Heavy imports in a try block (119-206): `financial_db` (pandas, yfinance), `valuation`, `individualanalysis`, `story_dcf`, `reverse_breakeven`, `dcf_lab*`, `dcf_worksheet`, `comparitivestockanalysis`, `industry_averages`. Comment says about 10 s. On failure, `ANALYSIS_MODULES_OK=False` and stubs replace `fetch_latest_market_cap_currency_yf`, `capm_discount_rate`, `MARGINAL_TAX_RATE`, `valuation_engine`.
- `marketdata` package import (226-238) -> `MARKETDATA_OK`.
- `betas` package import (245-254) -> `BETAS_OK`; logs `beta_engine.beta_mode()`.
- `group_scoring` import (261-269) -> `GROUP_SCORING_OK`.
- `_ensure_wal()` (544, called at 557-558): opens a WRITE connection to FDB and sets `PRAGMA journal_mode = WAL`. Blocks import for up to 30 s if the DB is locked. Failure only logs.
- Logs a warning when `FRED_API_KEY` is unset (594).

| Hook | Line | What it does | Warms | Blocks startup? | Threads |
|---|---|---|---|---|---|
| `_start_weekly_scheduler` | 1274 | Returns at once if `DISABLE_WEEKLY_PE=1`. Else starts `_weekly_market_pe_loop`: sleep 20 s; then every 6 h check `market_pe.last_attempt_date(FDB)`; when 7+ days old, run one batch of `market_pe.compute_market_pe_aggregate(FDB)`; mid-run batches repeat every 15 min. On a complete OK run it calls `invalidate_cache("econ")` | Market-PE aggregate rows in FDB (table `market_aggregates` per comment at 1203; not traced) | No | 1 daemon thread, runs forever. `_weekly_lock` + `_weekly_running` stop overlap |
| `_start_benchmark_warm` | 2709 | `_start_daemon(_warm_benchmark_matrices, "DISABLE_BENCHMARK_WARM")`. Builds `_sector_current_metrics()`, then `list_sectors()`, then `_industry_metrics_for_sector(name)` for each sector, then `_warm_large_rankings()` (`list_industries()`, then `_ranking_for_industry(name, False, None)` for each industry with 500+ companies) | `db:` cache entries for the sector matrix, each industry-in-sector matrix, sectors, industries, large rankings | No | 1 daemon thread, ends when done |
| `_start_connections_warm` | 2760 | `_start_daemon(_warm_connections_cache, "DISABLE_CONNECTIONS_WARM")`. Sleeps 5 s. For "Technology" and "Financial Services": query the 3 largest industries in `tickers`, call `connections.sector_cache.get_industry_panel`, then `preload_sector` for the first non-empty panel. Then `industry_structure.ranks.build_cross_industry_medians(conn, year)` for each warmed fiscal year | `connections.sector_cache` and `industry_structure.ranks` side caches | No | 1 daemon thread, ends when done |
| `_start_marketdata_scheduler` | 2765 | Returns if `MARKETDATA_OK` is False. Calls `marketdata.refresh.start_scheduler(invalidate_cache)`; that returns if `DISABLE_MARKETDATA_REFRESH=1`. Loop: sleep `_STARTUP_DELAY`, then `run_due(force=False)` every `_CHECK_INTERVAL`; when a refresh wrote data it calls `invalidate_cache("econ")` and `invalidate_cache("db:connections_endpoint")` | Writes MDB (CAPE, ERP, EPU, GPR, market inputs, Damodaran sets) | No (start failure only logs) | 1 daemon thread, runs forever. Module-level `_running` flag stops a second start |

Other thread starters in range:
- `trigger_daily_update` (A4) starts one daemon thread per accepted call.
- `_run_daily_update` calls `_start_ranking_warm()` (2669) after every run. It starts a new `_warm_large_rankings` daemon thread, gated by `DISABLE_BENCHMARK_WARM`. No lock stops two ranking warms at once.

---

## 3. CROSS-CUTTING

### App and middleware
- `FastAPI(title="IntrinsicFinEd API", version="0.5.0")` (106). In production (`ENV=production`) `/docs`, `/redoc`, `/openapi.json` are off.
- Middleware order of `add_middleware` calls: `CORSMiddleware` (313), then `SlowAPIMiddleware` (353). Starlette runs the last-added middleware outermost, so SlowAPI wraps CORS.
- CORS (310-323): `ALLOWED_ORIGINS` (comma list). When unset: origins `http://localhost:5173`, `http://127.0.0.1:5173`, `http://localhost:3000`, plus regex `https?://(localhost|127\.0\.0\.1)(:\d+)?`. Methods GET, POST. All headers. No credentials flag.
- Exception handler (335): every unhandled `Exception` -> log with stack -> `JSONResponse(500, {"detail": "internal server error"})`. Purpose: keep CORS headers on 500s. `HTTPException` keeps its own handler.
- `RateLimitExceeded` handler: slowapi `_rate_limit_exceeded_handler` (352).

### Rate limiter
- `Limiter(key_func=get_remote_address, default_limits=["120/minute"])` (350). In-memory storage (no storage URI given), so limits are per process.
- Route limits in range: 30/min (A1, A6, A7, A8), 5/min (A3, A4, A5), default 120/min (A2, A9-A12).
- Real client IP needs uvicorn `--proxy-headers --forwarded-allow-ips=127.0.0.1` (comment at 342).

### Admin auth
- `require_admin` (361): reads header `X-Admin-Token`; compares with `ADMIN_TOKEN` env by `secrets.compare_digest`. Fail-closed: unset token -> always 403. Reads the env var on every call.
- Used by A3, A4, A5 through `dependencies=[Depends(require_admin)]`.

### Input validation
- `TICKER_PATTERN = ^[A-Za-z0-9][A-Za-z0-9.\-]{0,11}$` (374), `_TICKER_RE` compiled (376).
- `GROUP_PATTERN = ^[A-Za-z0-9 &,\-\./()']{1,80}$` (375).

### DB connection helpers
- `db_conn(read_only=True)` (561), a context manager. Raises `HTTPException(503)` when FDB is missing. Read-only opens `file:<path>?mode=ro` (URI). Write opens a plain path. Every connection sets `row_factory=sqlite3.Row`, `PRAGMA busy_timeout = 30000`, `PRAGMA mmap_size = 268435456`, `PRAGMA cache_size = -16384`. `timeout=30`. No pooling: one new connection per `with`. Closed in `finally`.
- `get_db()` (211): lazy module singleton `FinancialDB(str(DB_PATH))`. No lock. Used by `_group_valuation`, `_integrity_inputs`, `_group_derived_metrics`, `_fx_rates`.
- `industry_averages` opens its own `sqlite3.connect(db.db_path)` (industry_averages.py:288, 336, 427, 511): read-write mode, no pragmas, default 5 s timeout.
- `md_connect()` = `marketdata.connect()` (marketdata/__init__.py:44): plain `sqlite3.connect(MDB)`, runs `ensure_external_schema(conn)` on EVERY open, no pragmas. Callers in range: `_live_implied_erp`, `_shiller_monthly_eps`, `_marketdata_metrics`, `_sp500_valuation`, `_expected_inflation`.
- `_use_resolver_sql()` (274): probes `SELECT 1 FROM computed_betas` once per process; result kept in `_COMPUTED_BETAS_EXISTS` and never reset.

### Cache helpers
- `_cache: dict[str, tuple[float, Any]]` (382) with `_cache_lock` (383, `threading.Lock`).
- `cached(ttl_seconds, key_prefix)` (391): key = `f"{prefix}:{fn.__name__}:{args!r}:{sorted kwargs!r}"`, `Request` objects removed. Lock held only for lookup and store; the function runs outside the lock (no single-flight). Dict results with `analysis_error` expire after 60 s (`_DEGRADED_TTL_SECONDS`). No size cap. No eviction: an expired entry stays until the same key is rewritten or a clear runs.
- `invalidate_cache(prefix)` (441): runs `_clear_side_caches(prefix)`, then drops matching keys; `""` clears all; `"econ"` also drops `db:connections_endpoint*`.
- `_clear_side_caches` (422) -> `side_caches.clear_side_caches` (side_caches.py:76): imports `connections.sector_cache`, `connections.economy`, `industry_structure.ranks`, then calls each registered clear whose prefix set holds `prefix`.

Every `@cached` use in range:

| Function | Line | Prefix | TTL |
|---|---|---|---|
| `fred_fetch` | 599 | fred | 6 h |
| `fetch_recession_bands` | 753 | fred-rec | 24 h |
| `yahoo_monthly` | 891 | yahoo | 6 h |
| `get_live_wacc_params` | 966 | macro | 6 h |
| `get_nominal_gdp_growth` | 1038 | macro | 24 h |
| `get_historical_wacc_params` | 1065 | macro-hist | 24 h |
| `economic` (A6) | 2054 | econ | 6 h |
| `credit_banks` (A7) | 2569 | econ | 6 h |
| `sector_etf_endpoint` (A8) | 2603 | etf | 15 min |
| `list_industries` (A9) | 2782 | db | 30 min |
| `list_sectors` (A10) | 2845 | db | 30 min |
| `_by_year_with_groups` | 2954 | db | 30 min |
| `_location_inputs` | 3055 | db | 30 min |
| `_industry_roic_aggregate` | 3157 | db | 30 min |
| `_expected_inflation` | 3211 | macro | 24 h |
| `_industry_sales_to_capital` | 3229 | db | 30 min |
| `_industry_roic` | 3277 | db | 30 min |
| `_group_valuation` | 3350 | db | 30 min |
| `_integrity_inputs` | 3409 | db | 30 min |
| `_group_excess_return` | 3433 | db | 30 min |
| `_group_derived_metrics` | 3563 | db | 30 min |
| `_fx_rates` | 4210 | fx | 24 h |
| `_fx_hist` | 4222 | fxhist | 6 h |
| `_sector_current_metrics` | 4949 | db | 30 min |

Other process state (not in `_cache`): `_db_instance` (208), `_COMPUTED_BETAS_EXISTS` (271), `_update_state` + `_update_lock` (1121, 1128), `_weekly_running` + `_weekly_lock` (1207-1208).

### Env vars read (in range, plus modules it starts)

| Var | Default | Where |
|---|---|---|
| `FINANCIALS_DB` | `<repo>/financials.db` | api.py:43 |
| `ENV` | `development` | 95 (`IS_PRODUCTION`) |
| `TTM_MODE` | `off` | 102 |
| `VALUATION_ENGINE` | `damodaran` | 205 (import-failure stub only; real reader is `valuation.valuation_engine`) |
| `ALLOWED_ORIGINS` | empty | 311 |
| `ADMIN_TOKEN` | empty (fail-closed) | 362 |
| `FRED_API_KEY` | empty (FRED series empty) | 593 |
| `DISABLE_WEEKLY_PE` | unset | 1276 |
| `DISABLE_BENCHMARK_WARM` | unset | 2670, 2711 (gates benchmark warm AND ranking warm) |
| `DISABLE_CONNECTIONS_WARM` | unset | 2762 |
| `DISABLE_MARKETDATA_REFRESH` | unset | marketdata/refresh.py:279 |
| `MARKET_DATA_DB` | `backend/market_data.db` | marketdata/__init__.py:36 |
| `MARKETDATA_CACHE` | `backend/data_cache` | marketdata/__init__.py:41 |
| `BETA_RESOLVER` | per betas package (CLAUDE.md says `on`) | via `beta_engine.beta_mode()` (250, 278) |

Constants that act as config: `MIN_YEAR=2012`, `SCORECARD_HISTORY_START=2016`, `MAX_YEAR` and `_CURRENT_MIN_YEAR` and `_FX_SPOT_FROM_YEAR` (frozen at import), `MIN_TICKERS_PER_GROUP_YEAR=3`, `FIXED_EQUITY_RISK_PREMIUM=0.045`, `_SECTOR_RF=_SECTOR_ERP=0.045`, `_SECTOR_MC_FLOOR=1e9`, `_AVG_MC_FLOOR_USD=1e8`, `_RANKING_WARM_MIN_COMPANIES=500`, `_SQLITE_TIMEOUT_SECONDS=30`.

---

## 4. OBSERVATIONS

Only what I saw while reading. Labels: (measured) = I read the code path; (inferred) = likely from the code, not run.

### (a) Inconsistencies, duplicate logic, dead code, config that disagrees

1. `_by_year_with_groups` filters `t.{group_col} IS NOT NULL` (api.py:2984), not `named_group_sql`. Every other group query uses the shared guard (group_sql.py:22). A blank-string sector or industry can enter this aggregate, and so the "Rank among N peers" counts in `_group_section` (3705-3724). (inferred)
2. `_FX_SPOT_FROM_YEAR`, `_FX_JOIN_SQL`, `_FX_WEIGHT_SQL` exist twice: api.py:2920-2938 and industry_averages.py:207-215. Two copies of the weighting contract.
3. Frozen year bounds: `MAX_YEAR` (79), `_CURRENT_MIN_YEAR` (83), `_FX_SPOT_FROM_YEAR` (2920) and `_group_excess_return`'s window (`MAX_YEAR - 5`, 3459) freeze at import. `_max_year()` (87) exists to fix this, but only `_by_year_with_groups` uses it. `/api/health` reports the frozen `MAX_YEAR` (1107).
4. The "valid years" filter (ticker count >= 3 and >= 60% of prior year) is copy-pasted in `_group_derived_metrics` (3577-3589) and `_group_section` (3666-3678).
5. The lender NIM gate (interest income / revenue, expense / income, assets / equity) is written twice: `_group_excess_return` (3498-3505) and `_company_metrics` (4401-4408).
6. Three industry helpers repeat the same "latest filing per ticker" subquery: `_industry_roic_aggregate` (3178), `_industry_sales_to_capital` (3245), `_industry_roic` (3296). Each runs its own query over the same rows.
7. Peer predicates disagree: `_by_year_with_groups` and `_sector_current_metrics` require `COALESCE(s.is_primary,1)=1`; `_group_excess_return` (3450-3458) and the three industry helpers in item 6 do not, so secondary listings count twice there. (inferred)
8. `_group_excess_return` keeps only `"Reported Currency" = 'USD'` (3455). After the USD ingest every row is USD, so the filter is now a no-op on the live DB but still drops rows on a legacy DB, unlike the FX-weighted paths.
9. `_industry_roic_aggregate` uses an INNER `JOIN fx_rates` (3177). A row whose currency has no `fx_rates` entry drops; the other helpers use LEFT JOIN + USD fallback. Behavior depends on whether `fx_rates` holds a `USD` row (not checked).
10. Metric `number` clashes in `/api/economic`: 42 (ERP implied 1472 vs 5Y breakeven 1835), 51 (CAPE 1441 vs Fed balance sheet 1915), 52/53/54 (EPU/GPR 1493 vs TGA/VIX/Copper-Gold), 56 (Bank Loans 1888 vs Gold/Silver 1952), 23 (Earnings Yield 1462 vs Real M1 YoY 2323). The frontend keys by `name`, so this is harmless now, but `number` is not a usable ID.
11. "Unemployment Rate" appears twice in A6: number 2 (2130) and number 61 (1744), with different definition text, same FRED series.
12. Dead or no-op code: `urllib.parse.unquote` in `industry_endpoint`/`sector_endpoint` (3894, 3899) can never change a value, because `GROUP_PATTERN` forbids `%`. `BANK_LEVERAGE_THRESHOLD_API` is defined after its use (3560 vs 3544). `_RANKING_TTL_SECONDS` (2630) is not used in this range. The `first` variable in marketdata/refresh.py:259-271 is dead.
13. Docstring drift: `_group_derived_metrics` says "17 derived metrics" (3565, 3742); the list has 10.
14. The `econ -> db:connections_endpoint` coupling lives in two places: `invalidate_cache` (450-456) and `marketdata/refresh.py:254` (`INVALIDATE_PREFIXES`). The scheduler path drops it twice.
15. `credit_banks` shades recessions from `MIN_YEAR-1` (2573); `economic` shades from `_ECON_BANDS_START` 1987 (2114). That makes two different `USREC` fetches and two `fred-rec` entries.

### (b) Speed

1. Cold `/api/economic` makes about 60 FRED calls one after another (2061-2085, 1730-2038, 2416-2422), each with a 20 s timeout (610), plus 2 `yf.download` calls. Worst case runs for many minutes. Nothing runs them in parallel. (measured: call sites; time inferred)
2. No single-flight in `cached` (404-417). Two cold requests for the same key both compute. This hits the warm threads too: `_warm_benchmark_matrices` and a user request can build `_sector_current_metrics` at the same time. The economic route also has a 6 h expiry edge where every request during the rebuild re-fetches. (inferred)
3. `_group_derived_metrics` is cached per `(group_col, group_name)` (3563), but each call runs `compute_industry_averages_by_year(db)` (3572) over the WHOLE universe with all `METRIC_COLS`. So the first view of each distinct industry or sector re-runs the full-universe GROUP BY. One cached all-groups result would serve every group. (measured)
4. `_location_inputs` is `@cached` with `rows` (a list of `sqlite3.Row`) in the key (3056). `sqlite3.Row` repr holds the object address, so the key is unique per call: the cache never hits, and every call adds an entry that is never removed. Callers at 5775 and 6515 (part 2). (measured: `load_ticker_rows` returns `list[sqlite3.Row]`, individualanalysis.py:891)
5. `build_yoy_series` (627) scans from index 0 for each point. It is O(n²) on daily series (SP500, DTWEXBGS, TOTLL weekly, etc.) over 14 years. (measured)
6. Per-company hot loops call cached functions per row: `_company_metrics` -> `_sector_capm` -> `_sector_wacc_params` -> `get_live_wacc_params`, plus `_live_rf` -> `get_live_wacc_params`, plus `_mc_to_usd` -> `_fx_rates`/`_fx_hist`. Each call formats a key string and takes the global lock. That is 4+ lock round-trips per company-year inside `_per_year_columns` (4825), which runs for every company in every year. (measured path; cost inferred)
7. `md_connect()` runs `ensure_external_schema` on every open (marketdata/__init__.py:53). `/api/economic` opens MDB at least 3 times per cold build. (measured)
8. `_latest_or_ttm` opens one DB connection per ticker when `TTM_MODE=on` (4310 -> `_ttm_row` 4291). That is an N+1 in `_sector_current_metrics`. Default `off`, so it is dormant. (measured)
9. `_ensure_wal` opens a write connection at import with a 30 s timeout (548). A locked DB delays app import. (measured)
10. `_cache` has no size bound and no sweep of expired keys (382). Together with item 4 it grows for the life of the process. (measured)
11. No `async def` route in range, so no blocking call runs inside the event loop. All routes run on the threadpool. Only the exception handler is async, and it does no I/O. (measured)

### (c) Simplicity

1. `_extended_economic_metrics` (1726-2040), the core list in `economic` (2116-2386) and `_credit_bank_metrics` (2485-2563) are about 650 lines of one repeated shape: fetch series, maybe YoY, call `metric(...)`. `_credit_bank_metrics` already has `level` and `yoy_level` helpers; the other two do not use them. A table of specs would hold the same copy verbatim.
2. `_group_section` (3655-3889) does six jobs inline: year filter, base metrics, valuation, derived metrics, excess-return tiles, lifecycle, scorecard.
3. `_start_daemon` comments say three warms shared one copy. `_start_weekly_scheduler` (1274) still starts its own thread inline.
4. `_sf` and `_sf_opt` (4102, 4110) differ only in a missing-column guard.
5. `_by_month`, `_ratio_exact`, `_ratio_monthly`, `_product_exact`, `_diff_exact` (1669-1723) are one join pattern written five times.
6. `sector_metrics_endpoint` (5016) caches the already-cached `_sector_current_metrics` under a second `db` key. (Line just past range; listed because the helper is here.)

### (d) Bugs and security

1. `fred_fetch` returns `[]` on any error (612-614), and `cached` stores that `[]` for 6 h. A short FRED outage blanks a series for 6 h, and `/api/economic` then caches the blanked payload for another 6 h. The degraded-TTL rule only covers dicts with `analysis_error`. Same for `yahoo_monthly` (901-905). (measured)
2. Many silent fallbacks return neutral values with only a log line: `get_live_wacc_params` -> rf 4.5% / ERP 4.5% (980-1003, the payload does say `rfSource`/`erpMethod`); `_group_valuation` -> `{}` (3393); `_integrity_inputs` -> `{}`; `_group_excess_return` -> `{}`; `_industry_growth_norms` -> `{}`; `_location_inputs` -> US rates; `_augment_matrix_scoring` drops all scoring on any error (4945). A page then renders without those blocks and gives no sign to the user. (measured)
3. `_live_implied_erp` calls `md_connect()` outside its try (950). An MDB open error raises; `get_live_wacc_params` catches it (998), so it is safe today only because of the caller.
4. `get_db()` (211) has no lock. Warm threads and requests can race on first use and build two `FinancialDB` objects. Low harm, one is dropped. (inferred)
5. `_start_ranking_warm` has no running guard (2669). Back-to-back daily updates, or a daily update during the startup warm, run two full ranking warms at once. (inferred)
6. `_COMPUTED_BETAS_EXISTS` (271) is never reset, not even by `/api/cache/clear`. If `computed_betas` is created after startup, SQL betas ignore it until restart. (measured)
7. SQL built from strings: f-strings put `group_col`, column names, `_FX_*_SQL` fragments and numeric constants into SQL (2975-2996, 3450-3458, 4951-4960). Every value comes from code constants or the internal `"industry"`/`"sector"` literals, never from the request. Request values travel as `?` parameters. No injection path found. The PRAGMA at 576 is also built from a constant.
8. `GET /api/daily-update` returns subprocess stdout/stderr tails (1143-1147). It is admin-gated, as the comment says.
9. `/api/health` is unauthenticated and exposes `cache_entries` and `db_exists`. Low risk.
10. `FRED_API_KEY` goes into the query string (601-608). The failure log prints only the exception (613). A urllib error message normally holds no URL, so no leak was seen. No secret is hard-coded in range.
11. `/api/filing-document` passes the URL to an allowlist regex (edgar_client.py:208) before any fetch, so it is not an open proxy. The response carries a strict CSP.
12. `invalidate_cache` runs `_clear_side_caches` before it takes `_cache_lock` (443-444). A request between the two steps can rebuild a side cache from stale `_cache` entries. (inferred, narrow window)

---

# Part 2: backend/api.py lines 5000 to the end

# Functionality inventory: backend/api.py, lines 5000 to 8078

Scope: every route at api.py line 5000 or later. Total: 41 routes (B1 to B41).
All paths are relative to `C:\Users\Zaki_Mir\Downloads\files`.
Read-only review. No file in the repo was changed. The database was opened read-only (`mode=ro`) for three probes. The probe scripts are in the scratchpad.

Shared facts for every row:

- `financials.db` = the warehouse at the repo root. `db_conn()` (api.py:562) opens it read-only by default.
- `@cached` (api.py:391) is an in-process dict. The key is `prefix:funcname:repr(args):repr(kwargs)`. `Request` objects are left out of the key. There is no single-flight lock and no eviction of expired entries. `POST /api/cache/clear` or a daily update drops the `db` prefix.
- All handlers are sync `def` and run on the Starlette thread pool. The only exception is B40, which is `async def`.
- "TICKER_PATTERN" = `^[A-Za-z0-9][A-Za-z0-9.\-]{0,11}$`. "GROUP_PATTERN" = `^[A-Za-z0-9 &,\-\./()']{1,80}$` (api.py:374-375).
- `_resolve_symbol` (api.py:7159) reads two maps that load once per process: the alias map (`security_map` + `symbol_alias`) and the set of known tickers (`tickers`). Only a restart refreshes them.
- The route list comes from `grep -nE "^@app\.(get|post|put|delete|patch)" backend/api.py`.

## 1. ROUTES

| ID | Method + path | Handler (api.py line) | Inputs (defaults) | Output (top-level keys) | DB file + tables | Caches (name, TTL) | External network | Auth / rate limit |
|---|---|---|---|---|---|---|---|---|
| B1 | GET /api/sector-metrics | `sector_metrics_endpoint` 5016, which calls `_sector_current_metrics` 4950 | none | `asOf, universe, metrics, sectors, data` | financials.db: `financials`, `tickers`, `security_map`, plus the `_cb_join` beta join; `fx_rates`/`fx_rates_hist` through `_company_metrics` and `_mc_to_usd` | route `db:sector_metrics_endpoint` 30 min; inner `db:_sector_current_metrics` 30 min; `fx` 24 h; `fxhist` 6 h | none (inferred: `_company_metrics` reads live rf/ERP from cached macro, which can call FRED on a miss) | none, no rate limit |
| B2 | GET /api/sector/{sector}/industry-metrics | `sector_industry_metrics_endpoint` 5124, which calls `_industry_metrics_for_sector` 5029 | path `sector` (GROUP_PATTERN), matched to `_SECTOR_LENS` without case | `asOf, universe, metrics, sectors` (these are industry names), `data, sector, dropped`; 404 for an unknown sector or no industry with at least `MIN_TICKERS_PER_GROUP_YEAR` companies | same as B1, filtered by `t.sector = ?` | `db:_industry_metrics_for_sector` 30 min | same as B1 | none, no rate limit |
| B3 | GET /api/industry/{industry}/scorecard | `industry_scorecard_endpoint` 5256, which calls `_industry_scorecard` 5141 | path `industry` | `asOf, universe, scorePeers, metrics, sectors` (one industry), `data, sector` | `tickers` (dominant-sector lookup), `financials`, beta join; it also reads B2's matrix for the score | `db:_industry_scorecard` 30 min; B2 cache | same as B1 | 30/min |
| B4 | GET /api/comparative/{industry}/company-metrics | `comparative_company_metrics_endpoint` 5434, which calls `_company_metrics_for_industry` 5288 | path `industry`; query `limit`=8 (2..20) | `asOf, universe, metrics, sectors` (tickers), `data` (per ticker, with `_history`), `sector` | `tickers`, `financials`, `security_map`, `beta_history` (`_beta_history` 5260) | `db:_company_metrics_for_industry` 30 min; `financial_db._MARKETCAP_CACHE` 15 min per ticker | Yahoo: one `fast_info` call per top ticker, plus `.info` as a fallback (`_live_cap_in_row_currency` 4145, which calls `fetch_latest_market_cap_currency_yf` at data/financial_db.py:595) | 30/min |
| B5 | GET /api/industry/{industry}/strategic-groups | `strategic_groups_endpoint` 5563, which calls `_strategic_groups_for_industry` 5542 and then `_strategic_groups_from_metrics` 5466 | path `industry`; query `limit`=20 (8..100) | `applicable, axes, points, groups, unclassified, industry, asOf, limit, available, limitOptions`, or `{applicable:false, reason}` | as B4 | `db:_strategic_groups_for_industry` 30 min; B4 cache keyed by `(industry, limit)` | Yahoo: up to 100 live market-cap quotes on a cold call | 40/min |
| B6 | GET /api/comparative/{industry}/ranking | `comparative_ranking_endpoint` 5874, which calls `_ranking_for_industry` 5647 | path `industry`; query `developed`=false, `min_mcap`=None (>=0, in $B), `history`=true | `asOf, universe, metrics, sectors` (rank order), `data` (rank, score, marginOfSafety, dcfIntrinsic, scorecard columns, `_history`), `sector`. `history=0` drops every `_history` (`_without_cell_history` 5848) | `tickers`, `financials` (`f.*`), `fx_rates`, `security_map`, `beta_history`; `build_comparative_snapshot` reads more through `FinancialDB` | `db:_ranking_for_industry` 24 h (`_RANKING_TTL_SECONDS` 2630); pre-warmed for industries with at least 500 filers (`_warm_large_rankings` 2637); `macro` 6 h | FRED DGS10 on a macro-cache miss; `use_live_price=False`, so no Yahoo price; `_location_inputs` runs per ticker | 30/min |
| B7 | GET /api/comparative/{industry} | `comparative_endpoint` 5903 | path `industry`; query `limit`=8 (2..20) | SectionData: `section, scopeKey, title, subtitle, metrics` (7 cohort-average series), `recessionBands` (always []), `leaderboard` (always []), `rankedMetricColumns, displayMetricColumns` | `financials`, `tickers`, `fx_rates`, `security_map` | `db:comparative_endpoint` 30 min | none | 30/min |
| B8 | GET /api/individual/{ticker}/benchmarks | `individual_benchmarks_endpoint` 6450 | path `ticker` | `ticker, sector, industry, metrics{key:{label,unit,company,industry,sector}}` | `tickers` (with `UPPER(ticker)`), `financials` (`_company_metric_rows` 6409 with `UPPER(f.Ticker)`, a full scan), plus the B1 and B2 matrices | route 30 min; B1 and B2 inner caches | none on a warm cache | 20/min |
| B9 | GET /api/individual/{ticker} | `individual_endpoint` 6487, which calls `_individual_payload` 6497 | path `ticker` | SectionData: `section, scopeKey, title, subtitle, metrics` (16 annual series), `recessionBands` ([]), `analysis` (`_snapshot_to_dict` 6189, about 50 keys), `analysis_error` | see section 2 | `db:_individual_payload` 30 min, or 60 s when `analysis_error` is set; macro 6 h / 24 h; price/cap 15 min | Yahoo, FRED, SEC EDGAR, Damodaran histimpl; see section 2 | 30/min |
| B10 | POST /api/individual/{ticker}/story-dcf | `story_dcf_endpoint` 6663 | body `StoryDcfBody` 6637 (11 optional fields, strict, extra keys refused) | `build_story_forecast` output, or `{applicable:false, reason}` | B9 payload (cached), plus `load_ticker_rows` (`financials`+`tickers`, a full scan) on every call (`_story_base` 6629) | B9 cache; the result is never cached | none on a warm B9 | 30/min |
| B11 | GET /api/individual/{ticker}/story-context | `story_context_endpoint` 6692 | path `ticker` | `build_story_context` output | B9 payload, `load_ticker_rows`, `industry_ranges(conn, industry)`, `get_industry_panel` (connections/sector_cache) | route 30 min; sector_cache side cache | none on a warm B9 | 20/min |
| B12 | GET /api/individual/{ticker}/reverse-dcf | `reverse_dcf_endpoint` 6710 | path `ticker` | `build_reverse_breakeven` output | as B11 | route 30 min | none on a warm B9 | 20/min |
| B13 | GET /api/individual/{ticker}/dcf-lab | `dcf_lab_defaults_endpoint` 6778 | path `ticker` | `lab_defaults(...)` output | B9 payload, `load_ticker_rows` | route 30 min | none on a warm B9 | 60/min |
| B14 | POST /api/individual/{ticker}/dcf-lab | `dcf_lab_endpoint` 6795 | body `DcfLabBody` 6736 (28 optional fields, bounds from `dcf_lab.BOUNDS`) | `build_lab_forecast` output | B9 payload, plus `load_ticker_rows` on every call | none | none on a warm B9 | 120/min |
| B15 | POST /api/individual/{ticker}/dcf-lab/control | `dcf_lab_control_endpoint` 6818 | body `{improved: DcfLabBody, probability: 0..1}` | `lab_value_of_control` output | as B14 | none | none | 60/min |
| B16 | GET /api/individual/{ticker}/dcf-lab-equity | `dcf_lab_equity_defaults_endpoint` 6886 | path `ticker` | `equity_lab_defaults(analysis)` | B9 payload, plus `load_ticker_rows` (its rows are not used) | NOT cached (B13 is cached) | none | 60/min |
| B17 | POST .../dcf-lab-equity/dividend | `dcf_lab_equity_dividend_endpoint` 6910, which calls `_equity_lab` 6897 | body `DcfLabEquityDividendBody` (12 fields) | `build_equity_lab(analysis, "dividend", body)` | as B16 | none | none | 120/min |
| B18 | POST .../dcf-lab-equity/fcfe | `dcf_lab_equity_fcfe_endpoint` 6917 | body `DcfLabEquityFcfeBody` (9 fields) | `build_equity_lab(..., "fcfe", ...)` | as B16 | none | none | 120/min |
| B19 | POST .../dcf-lab-equity/excessReturn | `dcf_lab_equity_excess_endpoint` 6924 | body `DcfLabEquityExcessBody` (9 fields) | `build_equity_lab(..., "excessReturn", ...)` | as B16 | none | none | 120/min |
| B20 | GET /api/individual/{ticker}/dcf-worksheet | `dcf_worksheet_endpoint` 6958 | path `ticker` | `worksheet_payload(forecast, analysis, rows)` | B9 payload, `load_ticker_rows` | route 30 min | none | 30/min |
| B21 | POST .../dcf-worksheet/check | `dcf_worksheet_check_endpoint` 6973 | body `WorksheetCheckBody` (`template`, `assumptions` up to 20, `cells` up to `MAX_CELLS`); the ticker is ignored | `worksheet_check_cells` output | none | none | none | 60/min |
| B22 | POST .../dcf-worksheet/reveal | `dcf_worksheet_reveal_endpoint` 6982 | body `WorksheetRevealBody` (`template`, `assumptions`, `cell`); the ticker is ignored | `worksheet_reveal_cell` output | none | none | none | 60/min |
| B23 | GET /api/quote/{ticker} | `quote_endpoint` 6993, which calls `_quote_for` 7000 | path `ticker` (NOT resolved through `_resolve_symbol`) | `ticker, price, previousClose, dayChange, dayChangePct, dayHigh, dayLow, yearHigh, yearLow, marketCap, volume, currency, exchange, fetchedAt, cacheTtlSeconds`; 404/502/503 on errors | none | `quote:_quote_for` 15 min (successes only) | Yahoo `fast_info` | 60/min |
| B24 | GET /api/tickers/search | `search_tickers` 7194 | query `q`="" (max 64), `limit`=10 (1..50) | list of `{ticker, name, sector, industry}` | `tickers` (LIKE on ticker and name; one extra lookup when `q` is an alias) | alias map, known set (process lifetime) | none | 60/min |
| B25 | GET /api/beta/{ticker} | `beta_endpoint` 7264 | path `ticker` (not resolved); query `force`=false | `BetaResult.to_dict()` plus `ticker, mode`; 503 or 404 | financials.db beta tables through `betas` (`beta_engine.resolve_beta`) | uncached on purpose | inferred: `force=true` can refetch sources inside `betas/` | 10/min |
| B26 | GET /api/individual/{ticker}/rivals | `individual_rivals_endpoint` 7363, which calls `_rivals_payload` 7321 | path `ticker`; query `rivals`="" (CSV, max 60 chars), `group`="" or `map` | `{applicable, ticker, industry, sector, fiscalYear, peerCount, groupRivals}` or the capability table from `company_profile.rivals`; errors come back as `{applicable:false, reason}` (`_guarded_block` 7310) | `tickers`, peer set through `company_profile.common.industry_peer_set`; `relationship_maps.db` (`relationship_maps`) for `group=map` | `db:_rivals_payload` 30 min; the key holds the map version | none | 10/min |
| B27 | GET /api/individual/{ticker}/relationship-map | `relationship_map_get` 7429 | path `ticker` | store `view(...)`: `status` and others, plus `rebuildReason` when ready | `tickers`; `financials` (`latest_filing_year`); `relationship_maps.db` | none | none | 30/min |
| B28 | POST /api/individual/{ticker}/relationship-map | `relationship_map_post` 7446 | query `refresh`=0 (0..1) | store view, or `{status:"busy"}` | as B27; writes `relationship_maps` from a background thread | none | RAG server `RAG_URL` (default http://127.0.0.1:3001), which starts paid AI work (relationship_map/build.py:47,56) | 3/hour per IP, one build at a time in the process, cooldown in `decide_build` |
| B29 | GET /api/individual/{ticker}/value-chain | `value_chain_endpoint` 7482, which calls `_value_chain_payload` 7472 | path `ticker` | `build_value_chain` output, or `{applicable:false, reason}` | `relationship_maps.db`; `financials` for suppliers and customers | `db:_value_chain_payload` 30 min, keyed by map version | none | 30/min |
| B30 | POST /api/individual/{ticker}/relationship-map/suggest | `relationship_map_suggest_post` 7512 | body `{name (1..120), group (GROUP_KEYS)}`; Content-Length must be <= 1024 | `start_check` output | `tickers`; writes `relationship_suggestions` | none | RAG server (paid AI) | 5/hour, one check at a time, shared daily cap |
| B31 | GET .../relationship-map/suggest/{sid} | `relationship_map_suggest_get` 7534 | path `sid` (32 hex) | `suggestion_view`; 404 when the ticker does not match | `relationship_suggestions` | none | none | 30/min |
| B32 | GET /api/individual/{ticker}/spreads | `individual_spreads_endpoint` 7804, which calls `_spreads_payload` 7691 | path `ticker` | `build_spread_table` output plus `inputs, metricInputs, formulas, history, historyNote`, or `{applicable:false, reason}` | `tickers`, `financials` (`_company_metric_rows` runs twice, each a full scan), peer set, B4 (limit 20), B1 and B2 matrices | `db:_spreads_payload` 30 min; B4 cache | Yahoo: up to 20 market-cap quotes on a cold B4 | 10/min |
| B33 | GET /api/connections | `connections_endpoint` 7820 | query `sector`, `industry`, `ticker` (max 12, resolved), `scope` (only `economy`); at least one is required | `connections.bundle.build_connections` output (economy, credit, sector, industry, company, exposures) | financials.db (many tables through the connections package); macro reads market_data.db (inferred) | route 30 min; the `econ` invalidation also drops it; connections sector side cache | inferred: macro blocks can read FRED through the marketdata layer | 60/min |
| B34 | GET /api/fx-rates | `fx_rates_endpoint` 7852 | none | `rates{ccy:usd_per_unit}` (USD is always 1.0), `asof` | `fx_rates` (`SELECT MAX(asof)` on every call) | `fx:_fx_rates` 24 h; the `asof` query is not cached | none | none, no rate limit |
| B35 | GET /api/quotes | `quotes_batch_endpoint` 7870 | query `tickers` CSV (max 650 chars, deduplicated, capped at 50) | list of B23 quote dicts; failed symbols are dropped | none | `_quote_for` 15 min per symbol | Yahoo, one call per uncached symbol, run one after another | 60/min |
| B36 | GET /api/industry/{industry}/structure | `industry_structure_endpoint` 7904 | path `industry` | `industry_structure.structure.build_industry_structure` output; 404 for an unknown industry | `tickers` (existence check), plus tables read inside `industry_structure` | route 30 min | none | 60/min |
| B37 | GET /api/industry/{industry}/group-map | `group_map_endpoint` 7924 | path `industry`; query `x`="", `y`="" (keys of `AXIS_REGISTRY`, and they must differ), `limit`=20 (8..100) | `build_strategic_groups` output plus `shareReturn, limitOptions` | `tickers`; industry panel (`connections.sector_cache.get_industry_panel`) | route 30 min; panel side cache | none | 60/min |
| B38 | GET /api/industry/{industry}/value-system | `value_system_endpoint` 7967 | path `industry`; query `supplier`="", `buyer`="" | `build_value_system` output | `tickers`, plus tables inside `industry_structure.value_system` | route 30 min | none | 60/min |
| B39 | GET /api/sector/{sector}/profit-pool | `profit_pool_endpoint` 7992 | path `sector` | `build_profit_pool` output | `tickers`, plus tables inside `industry_structure.profit_pool` | route 30 min | none | 60/min |
| B40 | POST /api/learn/import | `learn_import_endpoint` 8020 (async) | multipart `file` (.apkg or .xlsx); body <= 25 MB + 64 KB; file <= 25 MB | `{cards}`; 400, 413 or 422 on errors | none; nothing is stored | none | none (the parse runs in a separate process with a timeout: `learn_import.parse_upload_isolated`) | 20/min; nginx allows a 26 MB body on this route only |
| B41 | GET /api/learn/local-books | `local_books_list` 8077 | none | `{books}` | filesystem only (the Books folder through `local_books.books_roots`) | none | none | no rate limit; 404 unless `ENV` is not production AND `LOCAL_BOOKS=1` AND the Host is loopback AND no forwarding header is present (`_local_books_root` 8061) |

## 2. MAIN PAGE TRACE: GET /api/individual/{ticker} (B9)

Entry: `individual_endpoint` (api.py:6487) runs the slowapi 30/min check. Then it calls `_individual_payload(_resolve_symbol(ticker))`.

Step 0. Resolve the symbol (api.py:7159). This is a dict lookup after the first call. The first call in a process runs 3 to 4 queries on `sqlite_master`, `security_map` (self-join), `symbol_alias` and `tickers`.

Step 1. Cache check. The key is `db:_individual_payload:('AAPL',):()` and the TTL is 30 min. A hit returns at once. There is no lock, so two cold requests (for example the page and the cross-stage AI block, as the comment at 6482 says) both run the full build.

Step 2. Cold build, in order (api.py:6504-6527, inside one `try` that sets `analysis_error` on any exception):

1. `get_db()` returns the `FinancialDB` singleton (api.py:211).
2. `load_ticker_rows(db, T)` (individualanalysis.py:891) opens a NEW sqlite connection and runs SQL #1: `financials` LEFT JOIN `tickers` `WHERE UPPER(f.Ticker) = ?`. This query does a full SCAN of `financials` (565,197 rows). Measured: about 620 ms warm and 15.4 s on a cold disk, against 0.4 ms for `f.Ticker = ?`, which uses the primary-key index. Rows come back ascending by year.
3. `get_live_wacc_params()` (api.py:967), cache `macro` 6 h. On a miss it calls FRED `DGS10` over HTTP and reads the implied ERP from `market_data.db` (`md_market_inputs.read_cached_params`). If either fails, it uses rf 4.5% and ERP 4.5%.
4. `get_historical_wacc_params()` (api.py:1066), cache `macro-hist` 24 h. It calls `md_damodaran.historical_erp_rf_by_year`, which reads Damodaran's histimpl.xls from the file cache (inferred: it downloads the file on a miss).
5. `get_nominal_gdp_growth()` (api.py:1039), cache `macro` 24 h. On a miss it calls FRED `GDP` over HTTP.
6. `_location_inputs(T, rows_full, rf, erp)` (api.py:3056) is `@cached` 30 min, BUT its key holds `repr(rows_full)`, a list of `sqlite3.Row` objects. The repr includes memory addresses (verified: `[<sqlite3.Row object at 0x...>]`), so the cache never hits. It runs SQL #2 (`tickers.country` with `UPPER(ticker)`, a scan of 45,949 rows) and `marketdata.country_rates.location_rates`.
7. Industry norms: `_norms_with_location` (3088) or `_industry_growth_norms` (3100). It runs SQL #3 (`tickers` sector and industry, `UPPER`). Then it calls `_industry_metrics_for_sector(sector)` (B2's builder, 30 min; a cold call scans the whole sector's `financials` since `SCORECARD_HISTORY_START`), then `_industry_sales_to_capital`, `_industry_roic`, `_industry_roic_aggregate` (each cached 30 min, each one industry query when cold) and `_expected_inflation`.
8. `build_individual_snapshot(...)` (individualanalysis.py:6935). Order of the steps that touch I/O:
   - `db.get_or_compute_peg` reads `tickers`. On a miss it calls Yahoo `.info` and WRITES the PEG (`set_peg`) inside a GET request (data/financial_db.py:824).
   - `db.get_or_compute_beta` reads `tickers.beta`.
   - `_beta_engine.resolve_beta(T, db)` reads the bottom-up beta tables (`betas/`).
   - `db.get_latest_price_currency` calls Yahoo `fast_info` (`_PRICE_CACHE`, 15 min).
   - `db.get_fx_rates()` reads `fx_rates` uncached (api.py caches `_fx_rates`, but this path does not use it).
   - `_edgar.get_financial_facts` opens a new connection. It reads `xbrl_financials` and fetches SEC XBRL only on a miss. It can CREATE the table (`_ensure_xbrl_table`). Gate: `EARNINGS_XBRL`.
   - `compute_forecast(...)` is pure.
   - `db.get_beta_history` reads `beta_history`. In `BETA_RESOLVER=on` mode, `_beta_engine.historical_bottom_up` reads `industry_beta_history` and related tables.
   - `metric_history`, `build_page_trees` and `_shenanigans` are pure. `build_growth_viability` is pure.
   - The residual-income, DDM, FCFE, bank, R&D, normalization, earnings-bridge, EPV and Tobin's Q blocks are pure.
   - `_us_inflation_by_year()` reads `market_data.db` (CPI).
   - `_esg_data.build_esg_block` opens a new connection and reads the cache only.
   - `_edgar.get_def14a` opens a new connection and calls `latest_def14a` (SEC submissions through a file cache).
   - `_edgar.recent_events` opens a new connection and reads SEC submissions (file cache, 7 days). It mirrors the events into the `edgar_events` table, which is a write.
   - The DuPont, leverage ROE, credit, uses-of-cash and capital-base blocks are pure.
   - Company profile: it opens a new connection with `busy_timeout` 5 s. `get_business_profile` reads the DB and, inferred, can call Yahoo `.info` (company_profile/profile.py:123). Then `_company_profile_peers` (the shared 30-min sector_cache panel), `build_cost_structure`, `build_generic_strategy`, `_pe_peers` (SQL on peers), and `get_industry_panel` with `build_growth_split` (more SQL).
   - `db.get_forward(T)` calls Yahoo `.info` plus `earningsTrend`. It has NO cache of its own; only B9's 30-min cache covers it (data/financial_db.py:838, 533).
   - `_pe_growth`, `_moat_direction`, `build_next_two_years` and `_build_verdict` are pure.
9. `_snapshot_to_dict` (api.py:6189) maps about 50 fields to camelCase. `_valuation_block` (6109) picks between the legacy, FCFF, DDM and not-applicable headlines.

Step 3. After the snapshot, api.py:6529-6554 opens one connection and runs:
- SQL #4: `tickers` name, sector and industry (`UPPER`, a scan). This duplicates data that `load_ticker_rows` already joined in.
- SQL #5: `financials` 17 columns `WHERE UPPER(Ticker) = ?` between `MIN_YEAR` and `_max_year()`. This is a second full scan of `financials`, and these rows are a subset of SQL #1.

Step 4. The 16 `_INDIVIDUAL_METRICS` series are built in Python (6567-6607). Each gets "% of Revenue" or "% of Total Assets", YoY, and a 5-year CAGR (only when both ends are positive). A 404 is raised only when SQL #5 returns nothing. If the snapshot failed, the payload still ships with `analysis: null` and `analysis_error: "<exception text>"`, cached for 60 s.

Counts for one cold build (inferred from the code, not measured end to end):
- Direct SQL in api.py and individualanalysis: 2 full `financials` scans (SQL #1 and #5), 3 or more `tickers` scans (`UPPER`), and about 15 to 30 more queries inside `FinancialDB`, `betas`, `edgar_client`, `company_profile`, `connections` and the industry-norm helpers. A cold sector matrix adds one large sector scan.
- At least 6 separate sqlite connections are opened: `db_conn`, `load_ticker_rows`, the edgar connections (x3), ESG, and the company-profile connection.
- External HTTP on a fully cold process: FRED (2 series), Yahoo (`fast_info` price, `.info` PEG on a miss, `.info` and `earningsTrend` for the forward estimates, profile `.info`, inferred), SEC EDGAR (XBRL on a miss, submissions for DEF 14A and events past the 7-day file cache), Damodaran histimpl (file cache).
- On a warm macro cache: about 2 Yahoo round trips still run on every 30-min miss of B9 (the price, and the forward estimates, which are uncached).

Downstream routes that reuse B9: B10 to B20 call `_story_base` (6629). It reads the cached B9 payload, then calls `load_ticker_rows` AGAIN on every request. That is one more full `financials` scan per call, including every POST of the DCF lab (limit 120/min).

## 3. OBSERVATIONS

### (a) Inconsistencies

1. Margin of safety has two units. The ranking stores percent: `s.margin_of_safety * 100` (api.py:5805). The individual page's `valuation.marginOfSafety` is a decimal (api.py:6136).
2. Peer-set filters differ between the three comparative queries.
   - B7 (api.py:5916-5931) takes years since `MIN_YEAR` and keeps preferred-share series. It has no `NOT GLOB '*-P[A-Z]'`.
   - B4 (5310-5326) and B6 (5678-5692) use `MAX_YEAR - 4` and exclude preferred series.
   - B4 ranks by the raw `"Market Cap"`. B6 and B7 use `_FX_SPOT_MC_SQL`.
3. B3 and B2 build the same industry cell from different rosters. `_industry_scorecard` (5153-5160) has no `COALESCE(s.is_primary,1)=1` filter and no `named_group_sql` filter. `_industry_metrics_for_sector` (5033-5041) has both. B3 then copies `valueScore`, `scoreRank` and `_integrity` from B2 (5211-5223). The score and the cell values can come from different company sets.
4. Some comments are stale for the USD warehouse. The B4 SQL filters `COALESCE(f."Reported Currency",'USD') = 'USD'` "USD filers only" (5303-5307, 5318, 5339). After the 2026-11-10 ingest every row is 'USD', so the filter is a no-op. The spreads comment still says that "TSM reports in TWD" is excluded (7700-7703). `_SPREAD_METRIC_INPUTS` says "reporting-currency amounts" (7607).
5. The metric definitions do not match the data. B4's "Market Cap" definition says "at the most recent fiscal year" (5409-5410), but the value is a live Yahoo cap (5365). B4 and B6 each have their own copy of the Market Cap and Beta definitions with different text (5408-5415 vs 5821-5826).
6. Tickers are resolved in some routes and not others. B23 `/api/quote`, B35 `/api/quotes` and B25 `/api/beta` use `ticker.strip().upper()` (7013, 7874, 7277). Every `/api/individual/*` route uses `_resolve_symbol`. A quote for BRK.B or an alias can point at a different symbol than the page.
7. There are two strategic-group implementations. B5 is the "legacy" median-quadrant map (5466). B37 says it is "Separate from the legacy strategic-groups endpoint" (7932). Both are live and both use `SG_LIMITS`.
8. Caching differs inside one feature. The B13 dcf-lab GET is cached for 30 min (6777). The B16 dcf-lab-equity GET is not cached (6884).
9. `_fx_rates` is cached for 24 h (api.py:4210), but `build_individual_snapshot` calls `db.get_fx_rates()` uncached (individualanalysis.py:7045). `/api/fx-rates` queries `MAX(asof)` on every call (7861).
10. `_valuation_block` keeps a legacy branch that echoes the module constants `DCF_WACC`, `DCF_TERMINAL_GROWTH` and `DCF_PROJECTION_YEARS` (6114-6124). It is live only under `VALUATION_ENGINE=legacy`.
11. Dead keys in the response shape: B7 `leaderboard: []` (6029) and `recessionBands: []` (6037, 6615).

### (b) Speed

1. MEASURED. `WHERE UPPER(f.Ticker) = ?` forces a full SCAN of `financials` (565,197 rows). It takes about 620 ms warm and 15.4 s on a cold disk, against 0.4 ms with `f.Ticker = ?` (EXPLAIN shows `SCAN financials` vs `SEARCH ... sqlite_autoindex_financials_1`). Hits:
   - `load_ticker_rows` (individualanalysis.py:896), which runs on every B9 build AND every B10 to B20 call through `_story_base` (api.py:6633).
   - api.py:6547 (a second scan in B9).
   - api.py:6419 (`_company_metric_rows`, run twice per B32 build and once per B8 build).
   - Caveat (measured): 14 `financials` rows and 1 `tickers` row are stored in mixed or lower case. A plain `Ticker = ?` would drop them. A safe fix needs an expression index on `UPPER(Ticker)` or a data fix first.
   - `tickers` has no index on `industry` or on `UPPER(ticker)` either (EXPLAIN: `SCAN tickers`, 45,949 rows).
2. MEASURED (the repr). `_location_inputs` is `@cached` with `rows` in the key (api.py:3055-3056). `repr(list[sqlite3.Row])` holds memory addresses, so it never hits. Each call also stores a new entry with a long key and never evicts it. B6 calls it once per company (561 times for Semiconductors), so this is a slow memory leak until the next cache clear.
3. B4 and B5 fetch live Yahoo market caps one ticker at a time, inside a sync route (api.py:5365, which calls financial_db.py:595). There is a `.info` fallback per miss. B5 allows `limit=100`, so a cold call can make up to 200 sequential Yahoo calls. B32 does the same for 20 peers.
4. B35 `/api/quotes` quotes up to 50 symbols one after another (7880-7887). Failures are not cached (`_quote_for` caches only successes), so a dead symbol hits Yahoo on every poll.
5. There is no single-flight protection in `@cached` (api.py:404-417). Cold B9 builds race between the page and the AI block (comment at 6482). The B1 and B2 matrices race between B8, B32, B9 (industry norms) and the sector pages. B6 can take 20 to 40 s per industry (5650-5652).
6. B9 repeats work. The `tickers` metadata is read 3 or more times (`_location_inputs` 3077, `_industry_growth_norms` 3109, 6530), even though `load_ticker_rows` already joined `t_name`, `t_sector` and `t_industry`. `financials` is read twice (SQL #1 and SQL #5).
7. `_story_base` (6629) reloads rows uncached on every story, lab and worksheet call, even though the payload it reads is cached. B11 and B12 each rebuild the same story context (6703, 6721).
8. `_spreads_payload` runs `_company_metric_rows` twice: once inside `_company_benchmark_metrics` (7704) and again at 7766.
9. `db.get_forward` (Yahoo `.info` and `earningsTrend`) has no cache of its own (financial_db.py:838), so every 30-min B9 miss pays for it again.
10. `@cached` never evicts expired keys (api.py:405-417; it only overwrites the same key). Per-ticker keys (B8 to B13, B20, B26, B29, B32, quotes) build up until a daily update or a manual clear.

### (c) Simplicity

1. The dominant-sector lookup SQL is copied 3 times (5143-5148, 5293-5298, 5663-5668).
2. The per-year `_company_metrics` history loop is copied 3 times (5381-5395, 5755-5769, 7594-7602). The column-building block (`col["marketCap"]`, `beta`, `_companies`, `_year`, `_marketCap`) is copied twice (5370-5376, 5747-5753).
3. The "industry column + sector column with two try/excepts" block is copied (6463-6475 vs 7729-7738).
4. The story, lab and worksheet routes repeat the same guard 9 times: `if not ANALYSIS_MODULES_OK ... _story_base ... if not analysis ...` (6665, 6696, 6714, 6783, 6797, 6821, 6889, 6900, 6961).
5. B36 to B39 repeat the same unquote, `SELECT 1 ... LIMIT 1`, 404 and builder pattern 4 times (7910-7918, 7933-7950, 7974-7981, 7997-8005).
6. The metric-dict comprehension `{"key","label","unit","group","definition"}` for lens metrics is repeated 4 times (5111-5113, 5239-5241, 5421-5423, 5833-5835).
7. `_individual_payload` picks `_norms_with_location(..., _loc)` or `_industry_growth_norms(...)` (6520-6521). `_norms_with_location` with `loc=None` already returns `_industry_growth_norms`, so the branch adds nothing.
8. B9 still builds the old 16-series `metrics` block from its own SQL beside the full `analysis` snapshot (6529-6607). That is a second data path for the same company rows.
9. `_relmap_company` and `_relmap_filing_year` each open their own connection (7414-7424). B27 and B28 open 2 to 3 connections per request.

### (d) Bugs and security

1. Internal exception text reaches the client. `analysis_error = str(exc)` ships in the B9 payload (6527, 6620). `_guarded_block` returns `reason: str(exc)` (7317) for B26, B29 and B32. This can expose SQL, file paths or library messages.
2. GET requests write to the database. `get_or_compute_peg` persists the PEG (financial_db.py:830-835, with a bare `except: pass`). `recent_events` writes `edgar_events`. `get_financial_facts` can create `xbrl_financials`. All three run during B9 against the live DB that the scheduled jobs also write. CLAUDE.md notes that SQLite has one writer.
3. Silent fallbacks:
   - `_quote_for` reports `currency: ... or "USD"` when Yahoo omits it (7055), which asserts a currency it does not know.
   - `volume` turns 0 into None (7054).
   - `get_live_wacc_params` falls back to rf 4.5% (labelled in `rfSource`, which is good).
   - The ranking skips any ticker without a stored beta, with no count reported (5738-5739).
   - B35 returns `[]` when every symbol fails, and logs the error only on the server (7888-7893).
4. The body-size checks are weak. B30 checks `Content-Length` only after FastAPI has already parsed the body (7517). B40 checks `Content-Length` before `request.form()`, but a chunked upload with no header passes as 0 (8021). Then the whole multipart body is spooled before the 25 MB read check. nginx limits (256 KB and 26 MB) are the real guard.
5. Some SQL is built from strings. No user input is interpolated in what I read: the column lists come from module constants (`_SECTOR_NEEDED_COLS`, `_COMP_METRIC_DEFS`, the `_INDIVIDUAL_METRICS` columns), and values are bound with `?`. `_filer_currency_sql` (5582) and `_FX_SPOT_MC_SQL` are constant fragments. This is low risk, but the pattern makes review harder.
6. Some routes have no rate limit: B1 `/api/sector-metrics`, B2 `/api/sector/{sector}/industry-metrics` (a cold build is a full-universe or full-sector scan), B34 `/api/fx-rates`, and B41 (it is local-only behind 4 guards).
7. B21 and B22 take a `{ticker}` path parameter and ignore it (6973-6986). This is harmless, but it is a misleading contract.
8. `_filer_currency_sql` caches the column probe in a module global with no lock (5588-5596). A failed probe is not cached, so later calls probe again. This is benign but unguarded.

---

# Part 3: RAG server, jobs, CLI scripts, start scripts, databases, tests

# IntrinsicFinEd functionality inventory: RAG, jobs, CLI, launchers, databases, tests

Scope: everything in `C:\Users\Zaki_Mir\Downloads\files` that is not a route in `backend/api.py`.
This is a contract. A later refactor must keep every item below working. It may remove an item only when the item is marked DEAD here and the owner agrees.
Method: read-only. Code read on 2026-12-06. DB counts come from `file:...?mode=ro` connections. Task data comes from `schtasks /query /xml`.
Labels: "measured" means I ran it. "read" means I saw it in code or config. "inferred" means a conclusion from code that I did not run.
Frozen: RAG prompts (all `*_SYSTEM` strings, `GUIDANCE`, user-message prompt text) and `rag/retrieval.py` constants. This file proposes no change to them.

---

## 1. RAG server routes (R)

### How routes register

- `rag/server.py` is an **aiohttp** app, not FastAPI. Routes register in `main()` with `app.router.add_post(...)` / `add_get(...)` (server.py:1294-1325). That is why an `@app.get` grep finds nothing.
- `rag/learn.py` and `rag/book_tools.py` export `make_handlers(...)`. `server.main()` injects `run_agent`, `pick_model`, the vault MCP server and the verifier, then registers the returned handlers (server.py:1303-1317). Injection exists because `server.py` runs as `__main__` (learn.py:607-612).
- One middleware: `cors_mw` sets `Access-Control-Allow-Origin: *` and answers `OPTIONS` with 204 (server.py:926-935). In production nginx strips that header and pins the origin (deploy/nginx.conf:162-166).
- Listen address: `127.0.0.1:${RAG_PORT:-3001}` (server.py:76, 1325).
- Auth to Claude: Claude Agent SDK with the Claude Code Max login. No API key. `rag/.env` is loaded if present for news keys only (server.py:67-72). `rag/.env` does not exist now (measured).
- Every agent call isolates config: `setting_sources=[]`, `strict_mcp_config=True`, `cwd=rag/` (server.py:818-823; book_tools.py:726-728).

### Shared agent machinery (used by R1-R10)

- `run_agent(prompt, model, system, max_turns, label, allow_web, budget_usd)` (server.py:833-868). It streams the SDK `query`, collects text and tool names, logs `[label] model= turns= tools= cost_usd=`, then calls `rewrite.polish` (no-op unless `RAG_REWRITE=on`). It returns `(answer, sources)`. `sources` are vault file paths that `search_vault` returned in this request (contextvar `_sources`).
- Effort per label: `EFFORT_BY_LABEL` merges server, learn and book_tools maps. Every value is `"medium"` (server.py:120-125; learn.py:133; book_tools.py:215).
- Model switch: `pick_model(data, default)` returns `claude-haiku-5-5` only when the body has `model: "haiku"`. Else it returns the route default (server.py:94-97).
- Tool set when `allow_web=True` (server.py:133-134): `mcp__vault__search_vault`, `WebSearch`, `WebFetch`, `company_news`, `social_reactions`, calculator tools (when `RAG_CALC=on`, default on), curated research tools (when `RAG_RESEARCH=on`, default on). When `allow_web=False`: vault search only. A permission guard denies every other tool (server.py:780-786).

### Agent tools (T, used inside R routes)

| ID | Tool | Source | External calls | DB |
|---|---|---|---|---|
| T1 | `search_vault(query, category)` | server.py:751-774 | Ollama `OLLAMA_URL` (default `http://localhost:11434`) embed `nomic-embed-text` (rag_embed.py:17-18) | vault.db `chunks`, `vec_chunks` (KNN), `chunks_fts`, `related_edges`, `books` via retrieval.py |
| T2 | `company_news(ticker, company)` | news_tools.py:242 | Yahoo RSS, GDELT, Finnhub (only with `FINNHUB_API_KEY`), Google News RSS (news_tools.py:62,88,112,133) | none |
| T3 | `social_reactions(ticker)` | social_tools.py:165 | StockTwits API (social_tools.py:51) | none |
| T4 | calculator | calc_tools.py (`RAG_CALC`, default on) | none | none; per-request ledger feeds Tier 0 |
| T5 | research: fetch, arxiv, papers | research_tools.py (`RAG_RESEARCH`, default on) | stdio MCP servers `mcp-server-fetch`, `arxiv-mcp-server`, `paper-search-mcp`; arxiv storage `rag/arxiv_papers` | none |
| T6 | `list_books`, `book_contents`, `read_pages`, `search_book` | book_tools.py:659-697 (local routes only) | none; reads PDFs with PyMuPDF from the Books folders (`backend/local_books.py`) | none |

Post-processing on answers:
- Tier 0 check `verify.tier0(answer, data_context, ledger)` on R1, R2, R3, R4 rows, R13. Mode from `RAG_VERIFY` (default `shadow`; launchers set `on`) (verify.py:42).
- Optional rewrite `rewrite.polish`: model `claude-opus-4-6`, effort low, budget 2.0 USD, no tools, only when `RAG_REWRITE=on` (rewrite.py:31-36). Only `start_local.ps1` sets it on.

### Route table

| ID | Method + path | Input (JSON body unless noted) | Output | Model / turns / budget | DB | External calls |
|---|---|---|---|---|---|---|
| R1 | POST `/ask` | `question` (required), `context`, `section`, `data`, `model` | `{answer, sources, verification?, verifyToken?}`; 400 when no question; 503 `{answer:"",sources:[],error}` on agent failure | `RAG_ASK_MODEL` default `claude-opus-5-5` (or Haiku 5.5), 28 turns, 4.0 USD (server.py:977-979) | vault.db via T1 | T1-T5, Claude SDK |
| R2 | POST `/explain` | `selection` (required), `context`, `subject`, `data`, `model` | `{explanation, sources, verification?}`; 400; 503 | `claude-opus-5-5` (or Haiku), 14 turns, 2.5 USD (server.py:1031-1033) | vault.db via T1 | T1-T5 |
| R3 | POST `/define` | `term` (required), `subject`, `data` | `{term, definition, cached, verification?}`; 400; 503 on failure or empty text | `claude-opus-5-5` (no Haiku switch), 10 turns, 1.0 USD | vault.db `glossary` read (key `term` or `term\|subject`), write `INSERT OR REPLACE` on success (server.py:1058-1099) | T1-T5 |
| R4 | POST `/story-inputs` | `ticker`, `company`, `answers`, `data` (validated by story_inputs.validate_request) | `{rows[10] each with verification {status, report}, riskFlags, weakestLink, counterStory}`; 400 bad JSON or input; 503 | `ASK_MODEL`, `STORY_MAX_TURNS`=12, 2.0 USD, `allow_web=False` | vault.db via T1 | T1, T4 not offered (vault only) |
| R5 | POST `/story-answer` | `ticker`, `company`, `questionId`, `question`, `userAnswer`, `data`, `otherAnswers?`, `readerNotes?` | `{answer, builtOnReader}`; 400; 503 | `ASK_MODEL`, 16 turns, 1.5 USD | vault.db via T1 | T1-T5 |
| R6 | POST `/verify` | `token` | `{status:"expired"}` or `{status:"partial", verification}` or Tier 1 result + `verification` | no Claude call. `rarr.tier1`, 45 s cap (server.py:1185-1189) | vault.db via `search` (max 3 queries) | backend `RAG_API_BASE` (default `http://localhost:8000`): `/api/individual/{t}/benchmarks`, `/api/beta/{t}` (rarr.py:87,153,177) |
| R7 | POST `/learn/cards` | `request` or source cards, `count` (1-25), `avoid[]`, `model` | `{cards:[{front, back, tags}]}`; 400; 503 | `pick_model`, 24 turns, 3.0 USD, web on (learn.py:135,640) | vault.db via T1 | T1-T5 |
| R8 | POST `/learn/quiz` | `request` or `cards[]`, `mcCount`, `shortCount` (sum 1-15), `avoid[]`, `model` | `{questions:[...]}`; 400; 503 | `pick_model`, 20 turns, 3.0 USD, web on | vault.db via T1 | T1-T5 |
| R9 | POST `/learn/grade` | `question`, `modelAnswer`, `userAnswer`, `selfScore` (0, 0.5, 1) | `{score, feedback}`; 400; 503 | `pick_model`, 3 turns, 0.5 USD, `allow_web=False` | vault.db via T1 (not expected) | none expected |
| R10 | POST `/learn/unique` | `questions[]` (max 1000, each max 600 chars) | `{drop:[indexes]}`; 400; 503 | `pick_model`, 3 turns, 2.0 USD, `allow_web=False` | none expected | none expected |
| R11 | GET `/local/status` | none | `{ok: bool}`; 404 unless `local_allowed` | none | none | filesystem (Books roots) |
| R12 | GET `/local/book-plan?id=&pages=` | query `id`, `pages` | `{first, last, slices}`; 400; 404; 503 | none | none | PyMuPDF on a book |
| R13 | POST `/local/ask` | `question` (max 12k; 40k in tutor), `book?`, `books?`, `page?`, `history?`, `model?`, `mode` (`"tutor"` uses LOCAL_TUTOR_SYSTEM, label `/local/tutor`) | `{answer, verification?}`; 400; 503 | `pick_model`, 30 turns, 4.0 USD (book_tools.py:216,791) | vault.db via T1 | T1, T6, WebSearch, WebFetch |
| R14 | POST `/local/learn/cards` | R7 body + `book {id, pages?}` + `slice?` | `{cards}`; 400; 503 | fast path (book text in prompt, 3 turns, no tools) else 30 turns; 4.0 USD | vault.db via T1 (slow path) | T6 or none |
| R15 | POST `/local/learn/quiz` | R8 body + `book?` (optional when `style:"socratic"`) + `slice?` | `{questions}`; 400; 503 | as R14 | as R14 | as R14 |
| R16 | GET `/local/sources?tags=a,b` | query `tags` (max `sources.MAX_TAGS`) | `{sources:[...]}`; 404 unless local | none | vault.db via `sources.label` | PDF title via PyMuPDF |
| R17 | GET `/local/source/{tag}` | path `tag` | passage detail + best PDF `page`; 404 | none | vault.db via `sources.detail` | PyMuPDF page search |
| R18 | GET `/health` | none | `{status, chunks, ask_model, define_model, ask_effort, retrieval, verify, calc, research}` | none | vault.db `SELECT COUNT(*) FROM chunks` | none |
| R19 | `*` `/{tail}` on **ai_proxy** :3002 | any | POST to the 9 `STREAM_PATHS`: HTTP 200 at once, a space every 8 s, then the upstream body. Other paths: pass-through | none | none | upstream `http://127.0.0.1:3001`, 600 s timeout (ai_proxy.py:26-31) |

Local guard for R11-R17: env `LOCAL_BOOKS=1`, `Host` is localhost or 127.0.0.1, and no forwarding header (book_tools.py:245-250). nginx and the tunnel always add a forwarding header, so these routes 404 in production.

Production exposure (nginx `ai.intrinsicfined.org`, deploy/nginx.conf:154-364): `/ask`, `/explain`, `/define`, `/verify`, `/story-inputs`, `/story-answer`, `/learn/cards`, `/learn/quiz`, `/learn/grade` go to ai_proxy :3002 with per-route rate limits. `/health` goes to :3001 directly. Everything else returns 404. **`/learn/unique` has no nginx location** (see OBSERVATIONS d1).

---

## 2. Scheduled tasks (J)

All four `\IntrinsicFinEd\` tasks run `cmd.exe /c "<python> -u <script> <repo>\financials.db >> remediation\jobs\logs\<Name>.log 2>&1"`, working dir = repo root, Logon mode "Interactive only", battery flags off, 12 h limit, StartWhenAvailable on. Python = `...\WindowsApps\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\python.exe` (hardcoded in the task). Every job writes a `job_runs` marker on success through `_jobslib.write_job_run` (upsert, legacy DELETE+INSERT fallback).

| ID | Task | Schedule (live) | Script | What it does | Tables written (financials.db) | Last run / result |
|---|---|---|---|---|---|---|
| J1 | `\IntrinsicFinEd\FilingsWatch` | daily 06:30 | remediation/jobs/filings_watch.py `<db> [--date] [--dry-run]` | EDGAR daily index -> filers -> `FinancialDB.update_ticker(fill_gaps=True)`, `save_quarters`, `save_ttm` | `financials`, `financials_quarterly` (via FinancialDB, USD conversion), `security_map` (status update, filings_watch.py:192), `job_runs('filings_watch')` | 2026-12-06 10:48, `-1073741510` (0xC000013A, process ended by Ctrl+C / console close). Marker 2026-12-05 |
| J2 | `\IntrinsicFinEd\UniverseSync` | weekly Mon 06:00 | remediation/jobs/universe_sync.py `<db> [--no-download]` | SEC company_tickers diff -> add registrants, renames as aliases, delist, reconcile primaries | `security_map` (INSERT OR IGNORE, UPDATE), `tickers` (upsert), `job_runs` | 2026-11-30, 0. Log: "ALERT: 3373 active is_primary=1 companies are not a subset of tickers" |
| J3 | `\IntrinsicFinEd\MarketWeekly` | weekly Sat 07:00 | remediation/jobs/market_weekly.py `<db> [--budget-seconds 10800] [--batch-size 40000]` | resumable market-cap sweep (`market_cap_refresh.refresh_market_caps_resumable`), then `FinancialDB.refresh_fx_rates()` | `financials."Market Cap"` and price fields, `market_cap_progress`, `fx_rates`, `job_runs('market_weekly')` only when the sweep completes | 2026-12-05, 0. Log: "cap sweep incomplete; job_runs marker withheld". Marker last written 2026-08-17 |
| J4 | `\IntrinsicFinEd\BulkSweep` | monthly day 15 of Feb, May, Aug, Nov 09:00 | remediation/jobs/bulk_sweep.py `<db>` | stage 1 `phase3_backfill --missing --frozen`, stage 2 `phase3_complete_rows --ratios` | `financials` (via FinancialDB), `job_runs` (`phase3_backfill`, `phase3_complete_rows`, `bulk_sweep`), checkpoint json | 2026-11-15, `-1073741510` (0xC000013A). Log ends at "stage 1/2". No `bulk_sweep` marker in `job_runs` |
| J5 | `\ValuationData\Daily` | daily 17:30 | `powershell -File C:\Users\Zaki_Mir\Downloads\valuation_debug\scheduled_refresh.ps1 -Cadence daily` | unknown: the script does not exist | none | 2026-12-06, `-2147024629` (0x8007010B, directory name is invalid). `valuation_debug` folder is missing (measured `Test-Path` False). DEAD |
| J6 | `\ValuationData\Weekly` | weekly Sat 06:00 | same script, `-Cadence weekly` | as J5 | none | 2026-12-05, 0x8007010B. DEAD |
| J7 | `\ValuationData\Quarterly` | every 13 weeks Sun 04:00 | same script, `-Cadence quarterly` | as J5 | none | 2026-09-20, 0x8007010B. DEAD. J5-J7 also have "Stop On Battery" set |

Not registered, run on demand:
- J8 `remediation/jobs/freshness_monitor.py <db>`: read-only staleness report -> `freshness_report.txt` + stdout. Reads `financials`, `financials_quarterly`, `fx_rates`, `job_runs`, phase3 checkpoints. register_tasks.ps1 prints that it is not a registered task.

In-process schedulers (threads inside the FastAPI backend; they run in every backend process):
- J9 marketdata scheduler: `marketdata.refresh.start_scheduler`, started from api.py:2776-2777. Sleeps 8 s, then checks every hour. Gates: FRED 1 d, Shiller 7 d, GPR/EPU 7 d, market_inputs 1 d, AAII on file mtime, Damodaran industry 30 d (marketdata/refresh.py:34-46). Writes `backend/market_data.db` (`macro_series`, `shiller_sp500`, `market_inputs`) and `financials.db` (`damodaran_industry`, `damodaran_industry_hist` via `betas.refresh.refresh_damodaran`). Cache files in `backend/data_cache`. Invalidates cache prefixes `econ`, `db:connections_endpoint`. Off with `DISABLE_MARKETDATA_REFRESH=1`.
- J10 weekly market-PE scheduler: api.py:1200-1290. Sleeps 20 s, then checks every 6 h (15 min while mid-walk). 7-day gate. Calls `data/market_pe.compute_market_pe_aggregate`. Writes `market_aggregates`, `market_pe_progress`, `market_pe_status`, `job_runs('market_pe')`. Off with `DISABLE_WEEKLY_PE`.
- J11 `register_tasks.ps1` + `run_job.cmd`: the registrar the docs describe. It is not what the live tasks run (see OBSERVATIONS a5).

---

## 3. CLI scripts (C)

One line each: purpose; args; tables written (W) or read only (R). Type: **REC** = recurring or operator tool kept in use, **ONE** = one-time migration or repair, **DEV** = dev/eval/diagnostic harness. Tables written through `FinancialDB` are marked "via FDB".

### backend/
| ID | File | Purpose | Args | Tables | Type |
|---|---|---|---|---|---|
| C1 | backend/betas/refresh.py | beta data warm-up; scheduler hook `refresh_damodaran` | `--damodaran`, `--damodaran-hist Y1 Y2`, `--edgar [--tickers]`, `--classify`, `--resolve [--force]` | W `damodaran_industry`, `damodaran_industry_hist`, `segment_revenue`, `segment_industry_map`, `computed_betas`, `edgar_events` (via betas modules) | REC (manual) |
| C2 | backend/betas/verify_betas.py | beta accuracy gates 2-6 | `--impact`, `--panel`, `--limit` | R `financials`, `tickers`, beta tables | DEV |
| C3 | backend/comparitivestockanalysis.py | per-industry company scoring to Excel | `--industry`, `--min-tickers`, `--no-excel`, `--output-dir`, `--db` | R `financials`, `tickers`, `security_map`; writes xlsx | DEV |
| C4 | backend/individualanalysis.py | one-ticker snapshot to Excel | `ticker`, `--no-excel`, `--output-dir`, `--db` | R many; writes xlsx | DEV |
| C5 | backend/industry_averages.py | sector/industry averages to Excel | `--industry`, `--sector`, `--metric`, `--min-tickers`, `--sectors-only`, `--industries-only`, `--no-excel`, `--no-cape`, `--no-dcf`, `--output-dir`, `--db` | R `financials`, `tickers` | DEV |

### data/ (not in the brief's folder list; included because jobs and launch docs call it)
| ID | File | Purpose | Args | Tables | Type |
|---|---|---|---|---|---|
| C6 | data/cap_check.py | check stored caps against Yahoo prices; refuses the live file name | `db_path`, `--dry-run`, `--limit`, `--only`, `--workers` | W `cap_check_audit`, `cap_check_progress`, `financials` (caps, EV, price ratios), `job_runs` | REC (on a copy) |
| C7 | data/compute_beta_history.py | rolling beta per ticker | `--limit`, `--tickers` | W `beta_history` | REC (manual) |
| C8 | data/compute_industry_beta.py | unlevered industry beta per year | none | W `industry_beta_history` | REC (manual) |
| C9 | data/daily_update.py | `FinancialDB.update_all` / one ticker | `--db` (default relative `financials.db`), `--ticker`, `--quiet` | W `financials` via FDB | REC (manual) |
| C10 | data/economicmetrics.py | FRED fetch demo | none | none | DEV |
| C11 | data/import_betas.py | import betas from CSV | `--csv`, `--db`, `--quiet` | W `tickers.beta` via FDB | ONE |
| C12 | data/market_pe.py | market PE aggregate (also J10) | `--db`, `--no-persist`, `--batch-size`, `--budget-seconds`, `--max-batches` | W `market_aggregates`, `market_pe_progress`, `market_pe_status` | REC |
| C13 | data/migrate_db_schema.py | migrate to the 207-column schema | none | W `financials`, `tickers` | ONE |
| C14 | data/usd_ingest.py | full USD warehouse reload from workbook CSVs; refuses the live name | `<COPY db> <staging csv dir>` (sys.argv) | W `financials`, `financials_quarterly`, `tickers`, `security_map`, `symbol_alias`, `duplicate_listing_audit`, `usd_ingest_rejects`, `usd_ingest_cap_quarantine`, `job_runs` | REC (rare, on a copy) |
| C15 | data/validate_beta_methods.py | beta method validation, read-only | `--total-return`, `--sample` | R `beta_history`, `financials`, `tickers` | DEV |

### remediation/
| ID | File | Purpose | Args | Tables | Type |
|---|---|---|---|---|---|
| C16 | remediation/jobs/_jobslib.py | writes `python_path.txt` | none | none | REC (setup) |
| C17 | remediation/jobs/filings_watch.py | J1 | see J1 | see J1 | REC |
| C18 | remediation/jobs/universe_sync.py | J2 | see J2 | see J2 | REC |
| C19 | remediation/jobs/market_weekly.py | J3 | see J3 | see J3 | REC |
| C20 | remediation/jobs/bulk_sweep.py | J4 | see J4 | see J4 | REC |
| C21 | remediation/jobs/freshness_monitor.py | J8 | `db_path` | R only | REC |
| C22 | remediation/phase3_backfill.py | resumable yfinance backfill (J4 stage 1) | `db_path`, `--missing`, `--frozen`, `--max-year`, `--limit`, `--tickers`, `--sleep`, `--reset` | W `financials` via FDB, `job_runs`, `phase3_checkpoint.json` | REC |
| C23 | remediation/phase3_complete_rows.py | derived-ratio NULL fill (J4 stage 2), caps, currency | `db_path`, `--ratios`, `--caps`, `--currency`, `--sleep`, `--limit`, `--quiet` | W `financials`, `job_runs` | REC |
| C24 | remediation/fx_history.py | year-end and monthly FX history | `db_path`, `--from`, `--to`, `--monthly` | W `fx_rates_hist`, `fx_rates_monthly`, `job_runs` | REC (manual) |
| C25 | remediation/phase6_damodaran_benchmark.py | Damodaran benchmark ingest | `db_path`, `--current`, `--hist`, `--force`, `-v` | W `damodaran_benchmark` (+ index), `job_runs` | REC (manual) |
| C26 | remediation/repair_market_cap_currency.py | repair caps stored in quote currency | `db_path`, `--apply`, `--verify-yf`, `--fit`, `--sep`, `--limit`, `--top`, `--out` | W `financials`, `market_cap_repair_audit` | ONE (repair) |
| C27 | remediation/phase1_quarantine.py | move junk rows to quarantine | sys.argv db | W `financials`, `financials_quarantine`, `tickers` | ONE |
| C28 | remediation/phase2_rekey.py | execute fold plan | sys.argv db | W `financials`, `financials_quarantine`, `rekey_audit` | ONE |
| C29 | remediation/phase2_security_map.py | build `security_map` | sys.argv db | W `security_map` | ONE |
| C30 | remediation/phase3b_delisted.py | stage delisted fundamentals (Stooq, yfinance) | sys.argv | writes jsonl staging files | ONE |
| C31 | remediation/phase3b_ingest.py | ingest staged delisted rows | sys.argv | W `financials`, `security_map`, `tickers`, `job_runs` | ONE |
| C32 | remediation/phase7_delisted_repair.py | repair delisted rows | sys.argv | W `financials`, `tickers`, `job_runs` | ONE |
| C33 | remediation/phase7_secmap_repair.py | repair `security_map` defects | sys.argv | W `security_map`, `rekey_audit` | ONE |
| C34 | remediation/phase7_run_repair5.py | apply only repair 5 | sys.argv | W `security_map` indexes `idx_secmap_symbol_fmp`, `idx_secmap_symbol_yf` | ONE |
| C35 | remediation/baseline.py | baseline/diff snapshot | sys.argv | R only | DEV |
| C36 | remediation/explain_score.py | read-only Value Score breakdown | sys.argv | R only | DEV |
| C37 | remediation/backtest/dcf_backtest.py | DCF stress test (env `FINANCIALS_DB`, `MARKET_DATA_DB`, ro URI) | `--repo`, `--out`, `--rf` | R only | DEV |
| C38 | remediation/backtest/dcf_snapshot.py | frozen-input DCF before/after; proves `VALUATION_ENGINE=legacy` byte-identical | `--save`, `--compare` | R only | DEV (kept: rollback proof) |
| C39 | remediation/country_rates/build_country_rates.py | builds backend/marketdata/country_rates.json | `--xlsx`, `--imf` | writes json | REC (manual, yearly) |

### rag/
| ID | File | Purpose | Args | Tables (vault.db) | Type |
|---|---|---|---|---|---|
| C40 | rag/server.py | RAG server (R1-R18) | env only | W `glossary` | REC (service) |
| C41 | rag/ai_proxy.py | heartbeat proxy (R19) | none | none | REC (service) |
| C42 | rag/index_vault.py | index the Obsidian vault; env `VAULT_PATH`, `VAULT_DB` | `--rebuild`, `--books`, `--metadata-only` | W `books`, `chunks`, `files`, `glossary`, `related_edges`, `vec_chunks` + indexes | REC (after vault changes) |
| C43 | rag/find_duplicate_books.py | report or delete duplicate imported books | `--delete` | filesystem in the vault | REC (manual) |
| C44 | rag/probe_mcp_tools.py | list research MCP tool names after an upgrade | none | none | REC (after upgrades) |
| C45 | rag/eval/build_set.py | build eval set from backend oracles (`API_BASE` :8000) | `--contexts`, `--definitions`, `--definition-limit`, `--integrity`, `--adversarial`, `--refresh` | none | DEV |
| C46 | rag/eval/run_eval.py | run golden items against live RAG (`AI_BASE` :3001) | `--limit`, `--family`, `--endpoint`, `--timeout`, `--fresh`, `--out` | W `glossary` (`--fresh` clears cached terms) | DEV |
| C47 | rag/eval/benchmark_ab.py | A/B full app vs bare model | none | none | DEV |
| C48 | rag/eval/review_flags.py | dump flagged claims for review | `--runs`, `--limit`, `--seed`, `--out` | none | DEV |
| C49 | rag/eval/verify_calibrate.py | sweep grader tolerances | `--runs`, `--review` | none | DEV |
| C50 | rag/eval/verify_isolation.py | prove SDK isolation (`setting_sources=[]`) | none | none | DEV (guard, kept) |

### Others
| ID | File | Purpose | Args | Tables | Type |
|---|---|---|---|---|---|
| C51 | scripts/rotation_backtest/build_fixture.py | offline fixture for Sector Rotation backtest | none | R market_data.db | DEV |
| C52 | make_excel_db.py | one CSV per year 2012-2025 into `~/Downloads/excelfilesdb` | none | none (CSV out) | ONE |

Count: 52 (5 backend, 10 data, 24 remediation, 11 rag, 1 scripts, 1 root). ONE = 12. REC = 23. DEV = 17.

---

## 4. Start and launch scripts (S)

| ID | File | Starts | Port | Env vars set | Python lookup |
|---|---|---|---|---|---|
| S1 | START_WEBSITE.bat | runs start_all.ps1 | n/a | none | n/a |
| S2 | start_all.ps1 (prod, Startup-folder shortcut) | Ollama (`C:\...\Ollama\ollama.exe serve`) -> backend via start_backend_prod.bat -> RAG `server.py` -> ai_proxy -> nginx (`C:\nginx\nginx.exe -c deploy\nginx.conf`) -> cloudflared tunnel (`deploy\cloudflared-config.yml`) -> warms `GET /api/economic` -> rag_watchdog.ps1 -> public check `https://api.intrinsicfined.org/api/health` | 11434, 8000, 3001, 3002, 8080 | `RAG_VERIFY=on`, `RAG_VERIFY_EXPOSE=0` (for RAG) | glob `PythonSoftwareFoundation.Python.3.*`, **First**; fallback hardcoded 3.11 path (start_all.ps1:16-20) |
| S3 | start_backend_prod.bat (used by S2) | uvicorn `backend.api:app --host 127.0.0.1 --port 8000 --workers 1 --proxy-headers --forwarded-allow-ips=127.0.0.1` | 8000 | `ENV=production`; expects `ADMIN_TOKEN`, `ALLOWED_ORIGINS`, `FRED_API_KEY` from machine env | loop over `PythonSoftwareFoundation.Python.*` (keeps **last** match), fallback `py -3`; port guard with `netstat` |
| S4 | start_backend_prod.ps1 | same uvicorn command as S3 | 8000 | `ENV=production`; warns when `ADMIN_TOKEN` / `ALLOWED_ORIGINS` missing | glob `Python.*`, **Sort, Last**, fallback `py` |
| S5 | start_backend.bat (dev) | `pip install -r backend\requirements.txt` on every start, then uvicorn `--reload --port 8000` | 8000 | none | same loop as S3 |
| S6 | start_backend.sh (dev, bash) | pip install, uvicorn `--reload` | 8000 | none | bare `python` (the broken alias on this PC) |
| S7 | START_LOCAL_SITE.bat / start_local.bat | both run start_local.ps1 (two wrappers for one script) | n/a | none | n/a |
| S8 | start_local.ps1 (local, one window) | kills the process tree from `.local_pids`, then Ollama -> backend dev `uvicorn backend.api:app --port 8001` -> RAG `-u server.py` -> ai_proxy -> `npm run dev` (Vite + Convex dev) | 11434, 8001, 3001, 3002, 5173 | `LOCAL_BOOKS=1`, `RAG_VERIFY=on`, `RAG_VERIFY_EXPOSE=0`, `RAG_REWRITE=on`, `ENV=development`, removes `ALLOWED_ORIGINS` | glob `Python.3.*`, First, fallback 3.11 path. Test-Port tries 127.0.0.1 and ::1 |
| S9 | rag_watchdog.ps1 (started by S2) | every 45 s: relaunch ai_proxy if :3002 is closed; GET `:3001/health` (12 s timeout); after 2 fails kill `python ... server.py` found by command line (CIM) and relaunch | 3001, 3002 | `RAG_VERIFY=on`, `RAG_VERIFY_EXPOSE=0` | glob `Python.3.*`, First, fallback 3.11 path |
| S10 | remediation/jobs/register_tasks.ps1 + run_job.cmd | registers J1-J4 (not used by the live tasks, see a5) | n/a | n/a | `python_path.txt` or `-PythonExe` |

Other config the launchers depend on: `frontend/.env.development.local` sets `VITE_API_BASE=http://localhost:8001` for the local site.

---

## 5. Databases (D)

Path configuration:
- `backend/api.py:43`: `DB_PATH = Path(os.environ.get("FINANCIALS_DB", ROOT / "financials.db"))`. ROOT = repo root. **The live DB is `<repo>\financials.db`.** `betas/refresh.py:27` uses the same rule.
- `backend/marketdata/__init__.py:35-37`: `MARKET_DATA_DB` env, default `backend/market_data.db`. Cache dir `MARKETDATA_CACHE`, default `backend/data_cache`.
- `backend/relationship_map/store.py:43`: `RELATIONSHIP_MAPS_DB` env, default `backend/relationship_maps.db`.
- `rag/server.py:75`: `rag/vault.db`, fixed (no env). `rag/index_vault.py:35`: `VAULT_DB` env, default `rag/vault.db`.
- Relative defaults that depend on the working directory: `individualanalysis.py:1633` (`FINANCIALS_DB` or `"financials.db"`), `data/daily_update.py:23`, `data/financial_db.py:712`.

| ID | File | Size (measured) | Journal | In use by | Tables: rows, indexes |
|---|---|---|---|---|---|
| D1 | `financials.db` (repo root) | 1,574.7 MB; WAL and SHM 0 MB | wal | backend API, J1-J4, J9 (betas tables), J10, most CLI | see D1 table below |
| D2 | `backend/financials.db` | 0.07 MB, dated 2026-09-20 | wal | nothing on purpose. Opened only when a relative `"financials.db"` path resolves from cwd `backend/` | `financials` 0 (206 cols), `financials_quarterly` 0, `fx_rates` 0, `fx_rates_hist` 0, `market_aggregates` 0, `tickers` 0. Each has only its PK autoindex. Empty stub. |
| D3 | `backend/market_data.db` | 8.7 MB | delete | backend reads, J9 writes | `macro_series` 60,949 (idx `idx_macro_series_id`, PK); `market_inputs` 127 (PK); `shiller_sp500` 1,871 (PK) |
| D4 | `backend/relationship_maps.db` | 0.07 MB | delete | backend relationship_map | `relationship_maps` 2 (PK); `relationship_suggestions` 0 (PK) |
| D5 | `rag/vault.db` | 1,220.2 MB | delete | RAG server (read; writes `glossary`), index_vault | `books` 252 (PK); `chunks` 196,702 (`idx_chunks_book`, `idx_chunks_category`, `idx_chunks_source`); `chunks_fts` FTS5 virtual (shadow tables: data 28,303, docsize 196,702, idx 14,403, config 1); `files` 5,184 (PK); `glossary` 16 (PK); `related_edges` 30,870 (`idx_edges_dst`, `idx_edges_src`, PK); `vec_chunks` sqlite-vec virtual (rowids 196,702, 193 vector chunks) |
| D6 | `financials_remediation.db` (repo root) | 667.0 MB, dated 2026-07-13 | delete | nothing in code paths I read (pre-swap remediation copy) | `financials` 357,681; `security_map` 34,971; `tickers` 32,513; plus beta, damodaran, segment tables. Superseded by D1 |
| D7 | `backend/data_cache/` | files, not SQLite | n/a | J9 and betas | Damodaran `.xls` per year 2013-2024 (betas, margin, pedata, psdata, roe, wacc, histimpl) and `fred_*.json` |

Backups at repo root (not in use, per CLAUDE.md): `financials.db.backup-20260526-*`, `.backup-20260921-pre-cap-repair` (+ wal, shm), `.backup-adr-*`, `.backup-remediation-20260713`, `.backup-secmap-primary-20260906`, `.backup-tickernorm-*`, `.pre-price-repair-20261111`, `.pre-review2-20261111`, `.pre-swap-20260713`, `.pre-usd-swap-20261110`; `rag/vault.db.pre-context-20260727`. I did not size them.

### D1 financials.db tables (measured; every count finished inside the 4 s cap)

| Table | Rows | Cols | Indexes |
|---|---|---|---|
| financials | 565,197 | 208 | PK (Ticker, Calendar Year) only |
| financials_quarterly | 213,078 | 208 | PK (Ticker, Calendar Year, Period) only |
| financials_quarantine | 14,925 | 208 | none |
| tickers | 45,949 | 10 | PK (ticker) only. No index on `industry` or `sector` |
| security_map | 36,952 | 11 | PK (symbol), `idx_secmap_symbol_fmp`, `idx_secmap_symbol_yf`. No index on `cik` |
| symbol_alias | 9,266 | 3 | PK (alias) |
| rekey_audit | 29,446 | 6 | none |
| cap_check_audit | 106,921 | 8 | PK |
| cap_check_progress | 7,737 | 3 | PK |
| market_cap_progress | 19,491 | 5 | PK |
| market_cap_repair_audit | 2,976 | 7 | none |
| beta_history | 64,300 | 3 | PK |
| computed_betas | 31,010 | 15 | PK |
| industry_beta_history | 1,413 | 4 | PK |
| damodaran_benchmark | 8,491 | 6 | PK, `idx_damodaran_benchmark_industry` |
| damodaran_industry | 564 | 6 | PK, `idx_betas_damodaran_industry` |
| damodaran_industry_hist | 6,785 | 7 | PK, `idx_betas_damodaran_hist` |
| segment_revenue | 449 | 9 | PK, `idx_segment_revenue_cik` |
| segment_industry_map | 512 | 7 | PK |
| edgar_events | 253 | 8 | PK |
| xbrl_financials | 80 | 7 | PK |
| business_profile | 58 | 7 | PK |
| esg_scores | 0 | 3 | PK |
| fx_rates | 56 | 3 | PK |
| fx_rates_hist | 675 | 4 | PK |
| fx_rates_monthly | 13,747 | 4 | PK |
| duplicate_listing_audit | 556 | 5 | PK |
| usd_ingest_cap_quarantine | 1,524 | 7 | PK |
| usd_ingest_rejects | 2,240 | 5 | none |
| market_aggregates | 10 | 7 | PK |
| market_pe_status | 10 | 6 | PK |
| market_pe_progress | 0 | 5 | PK |
| job_runs | 15 | 2 | PK (job) |

`job_runs` content (measured): `market_weekly` 2026-08-17, `filings_watch` 2026-12-05, `universe_sync` 2026-11-30, `market_pe` 2026-11-30, `usd_ingest`/`cap_check`/`price_side_repair`/`fx_monthly` 2026-11-11, phase markers 2026-07-13/14, `market_cap_currency_repair` 2026-09-21. No `bulk_sweep` row.

Query timing check (measured): the latest-year-per-industry query shape at api.py:3170-3185 ran in 0.18 s on D1 (plan: covering-index scan of the PK, then index lookups). The PK index covers it, so this shape needs no new index.

---

## 6. Tests

- No `pytest.ini`, `setup.cfg`, `pyproject.toml` or `tox.ini` in the repo root, `backend/` or `rag/` (measured). pytest runs with defaults.
- Documented command (CLAUDE.md): `cd backend && python -m pytest test_*.py betas/test_betas.py marketdata/test_marketdata.py -q`. It is network-free.
- conftest files:
  - `backend/industry_structure/conftest.py`: builds tiny SQLite fixtures with `fixture_db.create_schema`; fixtures `db_path`, `db_multi`, `conn`, `conn_multi`; adds `backend/` to `sys.path`.
  - `rag/conftest.py`: registers marker `live` (needs real vault.db and Ollama; skipped when absent).
- `backend/fixture_db.py`: one shared in-memory `financials.db` schema (`create_schema` for the four tables peer queries touch, `insert_row` with keyword overrides). It replaced five drifting copies.
- Test file counts (measured): backend 70 (54 in `backend/`, 8 `industry_structure/`, 3 `connections/`, 2 `marketdata/`, 1 each `betas/`, `company_profile/`, `relationship_map/`); rag 14 (all in `rag/`); remediation 1 (`test_phase7_cikless_primary.py`); data 0.
- Frontend: vitest (`npm test`), out of scope here.

---

## OBSERVATIONS

Only what I saw while reading. Each item gives file:line evidence and a label.

### (a) Inconsistencies, dead code, config that disagrees

1. **Three dead scheduled tasks.** `\ValuationData\Daily`, `Weekly`, `Quarterly` run `C:\Users\Zaki_Mir\Downloads\valuation_debug\scheduled_refresh.ps1`. That folder does not exist. Every run fails with 0x8007010B (last: 2026-12-06, 2026-12-05, 2026-09-20). Measured with `schtasks /xml` and `Test-Path`.
2. **Dev and prod backends both start the in-process schedulers.** start_local.ps1:89 starts a second backend on :8001 against the same `financials.db` and `market_data.db`. It does not set `DISABLE_MARKETDATA_REFRESH` or `DISABLE_WEEKLY_PE`. With the prod backend up, two copies of J9 and J10 write the same tables. start_backend_prod.bat:2-4 says one worker is mandatory for this reason. Inferred.
3. **Local Tier 1 calls the prod backend.** rarr.py:87 defaults `RAG_API_BASE` to `http://localhost:8000`. start_local.ps1 runs the backend on 8001 and does not set `RAG_API_BASE`. Local `/verify` reads :8000 (prod, if it runs) or fails to partial. Inferred.
4. **Vault DB path differs between writer and reader.** index_vault.py:35 honours `VAULT_DB`. server.py:75 hardcodes `rag/vault.db`. A side-built index cannot be served without a file swap. Read.
5. **Live tasks do not match the registrar.** register_tasks.ps1 registers `run_job.cmd` (log rotation, start/end header, exit code) at Mon 07:00, daily 07:30, Sat 08:00. The live tasks run an inline `cmd.exe ... >> log` at 06:00, 06:30, 07:00 with no rotation and no header. Measured (task XML) against register_tasks.ps1:160-170.
6. **Python interpreter choice differs per launcher.** start_all.ps1:16, start_local.ps1:15, rag_watchdog.ps1:23 take the **first** glob match. start_backend_prod.ps1:21-22 sorts and takes the **last**. start_backend_prod.bat:31-33 and start_backend.bat:17-19 keep the last loop match. The tasks hardcode 3.11. With two Python versions installed, services can run on different interpreters. Read.
7. **Port guard that cannot see listeners.** start_backend_prod.bat:11 uses `netstat` to refuse a second backend. Repo notes say netstat stopped listing these listeners on 2026-10-31 (start_all.ps1:22-23). The guard is blind. Read.
8. **WMI used where docs say WMI is dead.** start_all.ps1:116 (watchdog already running?), rag_watchdog.ps1:47 (find the frozen server), start_local.ps1:64 (process tree) use `Get-CimInstance`. CLAUDE.md "Restarting the live backend" says WMI is dead. If CIM fails, start_all starts a duplicate watchdog and the watchdog relaunch cannot free :3001. Inferred. watchdog.log shows 5 "watchdog started" lines between 2026-11-01 and 2026-11-11 with no stop line. Measured.
9. **Empty stub DB.** `backend/financials.db` has 0 rows in every table. individualanalysis.py:1633 opens `"financials.db"` relative to the cwd when `FINANCIALS_DB` is unset. From cwd `backend/` it opens the stub, and the FX map is silently empty. The launchers use the repo root as cwd, so production is not affected now. Read + measured.
10. **Stale model comments.** server.py:1028-1030 ("Opus 5 at high effort"), 1074-1075 ("Sonnet 5 at high effort"), ai_proxy.py:5 ("Sonnet answer") disagree with the code (Opus 5.5, effort medium). rewrite.py:32 uses `claude-opus-4-6`, which differs from the "all on Opus 5.5" rule; owner memory says the 4.6 rewrite is deliberate. Read.
11. **Test command misses tests.** The CLAUDE.md pytest command covers `backend/test_*.py`, `betas/test_betas.py`, `marketdata/test_marketdata.py`. It skips `industry_structure/` (8), `connections/` (3), `company_profile/` (1), `relationship_map/` (1), `marketdata/test_country_rates.py`, and `remediation/test_phase7_cikless_primary.py`. Measured counts.
12. **Dead variable.** marketdata/refresh.py:259 and 271 set `first`, which nothing reads (comment admits it). Read.
13. **`job_runs` timestamps use two formats.** Some rows hold `YYYY-MM-DD HH:MM:SS`, others ISO with `T` (`universe_sync`, `market_pe`, `filings_watch`, `phase6`, `market_cap_currency_repair`). Measured.
14. **Two wrappers for one local launcher** (START_LOCAL_SITE.bat and start_local.bat) and **two prod backend launchers** (start_backend_prod.bat used by start_all; start_backend_prod.ps1 unused by any script I read). start_backend.sh uses bare `python`, which is the broken alias on this PC. Read.
15. **667 MB `financials_remediation.db`** sits at the repo root with no code path that opens it by default. Read + measured.

### (b) Speed

1. **Ollama embed runs inside the global vault lock.** server.py:735-736 holds `_db_lock` for all of `retrieval.run`, which calls `embed_query` over HTTP (retrieval.py:319, 461). All vault searches from all concurrent requests run one at a time. Inferred.
2. **The event loop waits on that lock.** `handle_define` (server.py:1059-1060, 1096-1099) and `handle_health` (server.py:1285-1286) take `_db_lock` on the event-loop thread, not in `to_thread`. While another request's search holds the lock, the whole aiohttp server stalls. The watchdog then sees a slow `/health` (12 s timeout) and can restart a busy server. Inferred. The `COUNT(*)` itself is fast (8 ms, measured).
3. **Scheduled cap sweep never completes.** market_weekly.py:43 gives the sweep a 3 h budget. The docstring estimates ~32,000 tickers at ~1 s each. `market_weekly` marker is stuck at 2026-08-17 and the 2026-12-05 log says "incomplete". Measured (DB, log).
4. **BulkSweep did not finish.** 2026-11-15 run ended with 0xC000013A in stage 1. Logon mode "Interactive only" ties the job to the user session. Measured.
5. **New HTTP session per proxied request.** ai_proxy.py:43 builds a `ClientSession` for every request. Read.
6. **Cold caches after start.** start_all.ps1:104-112 warms only `/api/economic`. start_local.ps1 warms nothing. Every restart (and every watchdog restart) zeroes the backend TTL cache and the RAG `glossary` stays (on disk). Read.
7. **Rollback journal on files with a writer thread and readers.** `market_data.db` and `vault.db` use `journal_mode=delete`. J9 writes D3 while API requests read it; `/define` writes D5 while searches read it. WAL would let reads continue during writes. Measured mode; impact inferred.
8. **Missing indexes (low impact):** `tickers(industry)`, `tickers(sector)` are filtered at api.py:3184, 3251, 3302, 5038, 5157, 5316, 5684, 5923, 7914; the planner scans 45,949 rows. `security_map(cik)` has no index and EXPLAIN shows `SCAN security_map` for `WHERE cik=?` (used at data/usd_ingest.py:481-482). The heavy latest-year query took 0.18 s (measured), so the gain is small.
9. **Books folder rescan.** server.py:1236-1240 walks every Books root for each new unknown PDF name. Local only. Read.

### (c) Simplicity

1. **Python interpreter lookup is copied six times** (start_all.ps1:16-20, start_local.ps1:15-19, rag_watchdog.ps1:23-27, start_backend_prod.ps1:21-23, start_backend_prod.bat:31-38, start_backend.bat:17-24) plus `python_path.txt` and four task commands. The copies already disagree (a6). One resolver file read by all would remove this.
2. **`Test-Port` / `Wait-Port` copied three times** with different behaviour (start_all.ps1:24-38, start_local.ps1:24-40 adds ::1, rag_watchdog.ps1:36-41).
3. **RAG env pins copied three times**: `RAG_VERIFY=on`, `RAG_VERIFY_EXPOSE=0` at start_all.ps1:66-67, rag_watchdog.ps1:53-54, start_local.ps1:82-83. A watchdog relaunch does not set `LOCAL_BOOKS` or `RAG_REWRITE`, so it would drop local features if it ever restarted a local server.
4. **Second agent runner in book_tools.** book_tools.py:710-744 rebuilds `ClaudeAgentOptions`, the guard, the stream and the result loop that server.py:780-868 already has. Isolation flags are duplicated, so a change to one runner can miss the other.
5. **Route lists kept in four places that must agree:** server.main (server.py:1296-1321), `ai_proxy.STREAM_PATHS` (ai_proxy.py:30-31), nginx locations (deploy/nginx.conf:182-364), `rewrite.PROSE_LABELS`/`JSON_LABELS` (rewrite.py:38-41), plus three `EFFORT_BY_LABEL` maps that are all "medium". They already disagree on `/learn/unique` (d1, d2). One route table would hold path, label, effort, stream flag and public flag.
6. **Small handler helpers copied:** `_body` and `_fail` in learn.py:613-631 and book_tools.py:746-775; the try/`request.json()`/400 block in server.py:1108-1111, 1142-1145, 1175-1178.
7. **Jobs wrapper not used.** `run_job.cmd` and the `register_tasks.ps1` action builder exist but the live tasks bypass them (a5). Either re-register or delete one path.
8. **Dead DB files and tasks to retire** (owner call, no functionality lost): `backend/financials.db` stub, `financials_remediation.db`, `\ValuationData\*` tasks.

### (d) Bugs and security

1. **`/learn/unique` is 404 in production and the failure is silent.** nginx has no `location = /learn/unique` (deploy/nginx.conf:304-352 cover cards, quiz, grade only; `location /` returns 404). The frontend calls it (frontend/src/lib/learnApi.ts:338) and its `catch` returns `null` (learnApi.ts:342-344), so the repeat review is skipped with no message. Read.
2. **`/learn/unique` would also miss the heartbeat.** It is not in `ai_proxy.STREAM_PATHS` (ai_proxy.py:30-31). Once nginx routes it, a call longer than ~100 s will hit Cloudflare 524. Inferred.
3. **ai_proxy hides upstream status codes.** For stream paths it commits HTTP 200 before the upstream answers (ai_proxy.py:52-56) and ignores `status` (ai_proxy.py:63, 82). A 400 or 503 from server.py reaches the browser as 200 with an error body. Read.
4. **BulkSweep reports success after total failure.** bulk_sweep.py:45-58 catches each stage's exception, prints a WARN, then always writes the `bulk_sweep` marker and returns 0. Read.
5. **Bad JSON gives an HTML 500 on the three main routes.** `/ask`, `/explain`, `/define` call `await request.json()` with no try (server.py:939, 1003, 1049). The story, verify and learn routes return JSON 400 for the same input. Read.
6. **Silent FX fallback.** individualanalysis.py:1631-1638 swallows every error and caches an empty FX map for the process lifetime, so caps stay unconverted with no log line. Read.
7. **Interactive-only tasks get killed.** FilingsWatch (2026-12-06) and BulkSweep (2026-11-15) ended with 0xC000013A (Ctrl+C/console close). Logon mode "Interactive only". Measured.
8. **Universe gap alert.** UniverseSync log: "3373 active is_primary=1 companies are not a subset of tickers ... reconciliation incomplete". Measured (log).
9. **CORS `*` on the RAG server** (server.py:932). Safe in production only because nginx strips it (nginx.conf:164-166). A direct exposure of :3001 or :3002 would allow any origin. Read.
10. **Secrets:** no hardcoded key, token or password found in `.py`, `.ps1`, `.bat`, `.yml`, `.conf` files (grep for `API_KEY|TOKEN|SECRET|PASSWORD` with a literal value). `rag/.env`, `backend/.env` and root `.env` do not exist, so `FINNHUB_API_KEY` is unset and Finnhub news is off. `deploy/cloudflared-config.yml:22` names a credentials file outside the repo (`C:\Users\Zaki_Mir\.cloudflared\<id>.json`). `frontend/.env.local`, `.env.production`, `.env.development.local` exist; I did not read their values. Measured.
11. **Injection:** SQL in the files I read uses `?` parameters for user input. The f-string SQL I saw (`api.py` `named_group_sql`, `_cb_join`, `_FX_JOIN_SQL`) builds column and join text from code constants, not request input. No injection found. Read.
