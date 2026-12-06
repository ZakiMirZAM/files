"""Callers that miss the cache at the same time share one build.

A cold sector page takes tens of seconds to build. Without a lock per key, the
page request, the warm thread and a second visitor each ran the whole build.
``api.cached`` now lets one caller build an entry while the others wait for it.

Run:  cd backend && python -m pytest test_cached_single_build.py -q
"""

from __future__ import annotations

import os
import sys
import threading
import time

import pytest

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "data"))

import api  # noqa: E402

PREFIX = "test-single-build"


@pytest.fixture(autouse=True)
def _clean_cache():
    api.invalidate_cache(PREFIX)
    yield
    api.invalidate_cache(PREFIX)


def _call_from_threads(fn, args_per_thread):
    results: list = [None] * len(args_per_thread)
    start = threading.Barrier(len(args_per_thread))

    def run(i, args):
        start.wait()
        results[i] = fn(*args)

    threads = [threading.Thread(target=run, args=(i, a)) for i, a in enumerate(args_per_thread)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=10)
    return results


def test_concurrent_misses_on_one_key_build_once():
    builds = []

    @api.cached(ttl_seconds=60, key_prefix=PREFIX)
    def slow(name):
        builds.append(name)
        time.sleep(0.2)
        return {"name": name, "build": len(builds)}

    results = _call_from_threads(slow, [("tech",)] * 5)

    assert builds == ["tech"]
    assert results == [{"name": "tech", "build": 1}] * 5


def test_different_keys_build_in_parallel():
    together = threading.Barrier(3)

    @api.cached(ttl_seconds=60, key_prefix=PREFIX)
    def slow(name):
        together.wait(timeout=5)  # breaks unless all three builds run at once
        return name

    assert sorted(_call_from_threads(slow, [("a",), ("b",), ("c",)])) == ["a", "b", "c"]


def test_callers_that_waited_for_a_failed_build_do_not_queue():
    calls = []
    retry_together = threading.Barrier(2)

    @api.cached(ttl_seconds=60, key_prefix=PREFIX)
    def failing():
        calls.append(1)
        if len(calls) == 1:
            time.sleep(0.2)  # the two other callers queue behind this build
        else:
            retry_together.wait(timeout=5)  # breaks if the retries run one by one
        raise RuntimeError("source is down")

    errors = []

    def call():
        try:
            failing()
        except Exception as exc:  # noqa: BLE001 - the type is the assertion
            errors.append(type(exc))

    threads = [threading.Thread(target=call) for _ in range(3)]
    threads[0].start()
    time.sleep(0.05)
    for t in threads[1:]:
        t.start()
    for t in threads:
        t.join(timeout=10)

    assert errors == [RuntimeError] * 3
    assert len(calls) == 3


def test_failed_build_is_not_cached_and_the_next_caller_builds():
    calls = []

    @api.cached(ttl_seconds=60, key_prefix=PREFIX)
    def flaky():
        calls.append(1)
        if len(calls) == 1:
            raise RuntimeError("first build fails")
        return "ok"

    with pytest.raises(RuntimeError):
        flaky()
    assert flaky() == "ok"
    assert flaky() == "ok"
    assert len(calls) == 2

