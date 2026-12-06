"""Compare the JSON of every GET route between two code trees (old vs new).

Refactor guard: a structural change must leave each route's output identical.
Starts a backend for the old tree, records every route, stops it, waits, then
does the same for the new tree, and reports every JSON path whose value differs.
Exit code 1 on any difference.

The two backends never run together. Both read FRED with one API key, and two
cold backends at once pass FRED's rate limit: the second one then gets empty
series and the 4.5% fallback risk-free rate, which shifts every cost of equity.

    python remediation/compare_routes.py --old <tree> --new <tree> --db <financials copy>
        [--market-db <copy>] [--cache-dir <marketdata cache>] [--only <substring> ...]
        [--pause <seconds between the two backends, default 75>]

Both backends read the SAME database copy (never the live file) and run with the
schedulers and warm threads off. Routes that read live network data (quotes,
FRED) can differ for a reason that is not the code; rerun those to confirm.
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

T, I, S = "AAPL", "Semiconductors", "Technology"
ROUTES = [
    "/api/health", "/api/economic", "/api/credit-banks", "/api/industries", "/api/sectors",
    "/api/sector-metrics", "/api/fx-rates",
    f"/api/sector/{S}", f"/api/sector/{S}/industry-metrics", f"/api/sector-etf/{S}",
    f"/api/sector/{S}/profit-pool",
    f"/api/industry/{I}", f"/api/industry/{I}/scorecard", f"/api/industry/{I}/structure",
    f"/api/industry/{I}/group-map", f"/api/industry/{I}/value-system",
    f"/api/industry/{I}/strategic-groups",
    f"/api/comparative/{I}", f"/api/comparative/{I}/ranking", f"/api/comparative/{I}/company-metrics",
    f"/api/individual/{T}", f"/api/individual/{T}/benchmarks", f"/api/individual/{T}/story-context",
    f"/api/individual/{T}/reverse-dcf", f"/api/individual/{T}/dcf-lab",
    f"/api/individual/{T}/dcf-lab-equity", f"/api/individual/{T}/dcf-worksheet",
    f"/api/individual/{T}/rivals", f"/api/individual/{T}/relationship-map",
    f"/api/individual/{T}/value-chain", f"/api/individual/{T}/spreads",
    "/api/individual/TRUE", "/api/individual/TRUE/benchmarks",  # stored as "True"
    f"/api/quote/{T}", f"/api/beta/{T}", "/api/quotes?tickers=AAPL,MSFT,NVDA",
    "/api/tickers/search?q=app&limit=8", f"/api/connections?industry={I}",
]
PORT = 8012


def start(tree, port, args):
    env = dict(os.environ)
    env.update(
        FINANCIALS_DB=args.db, ENV="development",
        DISABLE_WEEKLY_PE="1", DISABLE_MARKETDATA_REFRESH="1",
        DISABLE_BENCHMARK_WARM="1", DISABLE_CONNECTIONS_WARM="1",
    )
    if args.market_db:
        env["MARKET_DATA_DB"] = args.market_db
    if args.cache_dir:
        env["MARKETDATA_CACHE"] = args.cache_dir
    env.pop("ALLOWED_ORIGINS", None)
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.api:app", "--host", "127.0.0.1",
         "--port", str(port), "--log-level", "warning"],
        cwd=tree, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    deadline = time.time() + 300
    while time.time() < deadline:
        if proc.poll() is not None:
            raise SystemExit(f"backend for {tree} exited with code {proc.returncode}")
        if fetch(port, "/api/health")[0] == 200:
            return proc
        time.sleep(0.2)
    proc.kill()
    raise SystemExit(f"backend for {tree} did not start")


def fetch(port, path):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=900) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception:  # noqa: BLE001 - server not up yet
        return 0, b""


def diff(old, new, path, out):
    """Append (json path, old, new) for every leaf that differs. Floats compare exactly."""
    if type(old) is not type(new):
        out.append((path, old, new))
    elif isinstance(old, dict):
        for key in sorted(set(old) | set(new)):
            if key not in old or key not in new:
                out.append((f"{path}.{key}", old.get(key, "<absent>"), new.get(key, "<absent>")))
            else:
                diff(old[key], new[key], f"{path}.{key}", out)
    elif isinstance(old, list):
        if len(old) != len(new):
            out.append((f"{path}[len]", len(old), len(new)))
        for i, (a, b) in enumerate(zip(old, new)):
            diff(a, b, f"{path}[{i}]", out)
    elif old != new:
        out.append((path, old, new))


def capture(tree, routes, args):
    """{route: (status, body)} from a fresh backend on `tree`."""
    proc = start(tree, PORT, args)
    try:
        return {route: fetch(PORT, route) for route in routes}
    finally:
        proc.kill()
        proc.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--market-db")
    ap.add_argument("--cache-dir")
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--pause", type=float, default=75)
    args = ap.parse_args()

    routes = [r for r in ROUTES if not args.only or any(s in r for s in args.only)]
    old = capture(args.old, routes, args)
    time.sleep(args.pause)
    new = capture(args.new, routes, args)

    failed = 0
    for route in routes:
        (code_a, body_a), (code_b, body_b) = old[route], new[route]
        diffs = []
        if code_a != code_b:
            diffs.append(("<status>", code_a, code_b))
        elif body_a != body_b:
            diff(json.loads(body_a), json.loads(body_b), "$", diffs)
        if route == "/api/health":  # cache_entries counts differ by design
            diffs = [d for d in diffs if not d[0].endswith("cache_entries")]
        print(f"{'SAME' if not diffs else 'DIFF'} {code_b} {len(body_b):>9} bytes  {route}", flush=True)
        for where, a, b in diffs[:8]:
            print(f"     {where}: {str(a)[:70]!r} -> {str(b)[:70]!r}")
        if len(diffs) > 8:
            print(f"     ... {len(diffs) - 8} more")
        failed += bool(diffs)
    print(f"{len(routes) - failed} of {len(routes)} routes identical")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
