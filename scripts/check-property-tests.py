#!/usr/bin/env python3
"""Fail closed unless a build registers seeded property tests (CPP-TEST-009).

Usage: check-property-tests.py BUILD_DIR LABEL

Reads ``ctest --test-dir BUILD_DIR -N -L ^LABEL$ --show-only=json-v1``. Every
test with the label must set ``RC_PARAMS`` with ``seed=<integer>`` in its
ENVIRONMENT property, so the property run is the same on every CI run
(CPP-TEST-008). No test with the label fails as well (CI-035). Exit 0 when
the tests are present and seeded, 1 otherwise.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys

_SEED = re.compile(r"(?:^|\s)seed=\d+(?:\s|$)")


def _property(test: dict, name: str) -> list[str]:
    """Return the values of one ctest property as a list of strings."""
    for prop in test.get("properties", []):
        if prop.get("name") == name:
            value = prop.get("value", [])
            return [str(v) for v in value] if isinstance(value, list) else [str(value)]
    return []


def unseeded(tests: list[dict]) -> list[str]:
    """Return the names of tests whose RC_PARAMS has no fixed integer seed."""
    missing = []
    for test in tests:
        params = [
            env.split("=", 1)[1]
            for env in _property(test, "ENVIRONMENT")
            if env.startswith("RC_PARAMS=")
        ]
        if not any(_SEED.search(value) for value in params):
            missing.append(str(test.get("name", "?")))
    return missing


def check(listing: dict, label: str) -> list[str]:
    """Return the errors for one ctest JSON listing; empty means it passes."""
    tests = listing.get("tests", [])
    if not tests:
        return [f"no ctest test has the label {label!r} (CPP-TEST-009, CI-035)"]
    return [
        f"{name}: RC_PARAMS has no seed=<integer> in ENVIRONMENT (CPP-TEST-008)"
        for name in unseeded(tests)
    ]


_USAGE_ARGS = 3


def _list_tests(build_dir: str, label: str) -> dict | None:
    """Return ctest's JSON listing of the labelled tests, or ``None`` when ctest fails."""
    result = subprocess.run(
        [
            "ctest",
            "--test-dir",
            build_dir,
            "-N",
            "-L",
            f"^{re.escape(label)}$",
            "--show-only=json-v1",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        print(result.stderr, file=sys.stderr)
        return None
    return json.loads(result.stdout)


def main(argv: list[str]) -> int:
    """List the labelled tests of BUILD_DIR and report what is missing."""
    if len(argv) != _USAGE_ARGS or not argv[2]:
        print("usage: check-property-tests.py BUILD_DIR LABEL", file=sys.stderr)
        return 2
    build_dir, label = argv[1], argv[2]
    listing = _list_tests(build_dir, label)
    if listing is None:
        print(
            f"::error::ctest could not list the tests in {build_dir} (CI-035)",
            file=sys.stderr,
        )
        return 1
    errors = check(listing, label)
    for error in errors:
        print(f"::error::{error}", file=sys.stderr)
    if errors:
        return 1
    print(f"{len(listing['tests'])} property test(s) with label {label!r}, each seeded")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
