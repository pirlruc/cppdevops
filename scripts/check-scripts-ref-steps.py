#!/usr/bin/env python3
"""Check the scripts_ref guard of the reusable workflows (CI-034).

Each job that checks out this repository at ``inputs.scripts_ref`` must run the
step "Check scripts_ref (CI-034)" before that checkout. Every copy of the step
must have the same shell body, and the body must accept an empty ref only in
this repository, a full commit SHA and a release tag, and refuse anything else.
The step runs before the scripts exist, so it cannot call a script; this file
keeps the copies equal instead.

Standard library only, so the token-free ``pins`` job can run it.

Usage: python3 scripts/check-scripts-ref-steps.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

STEP_NAME = "- name: Check scripts_ref (CI-034)"
STEP_START = re.compile(r"^ {6}- ")
JOB_START = re.compile(r"^ {2}[A-Za-z0-9_-]+:\s*$")
SCRIPTS_CHECKOUT = re.compile(r"^ {10}ref: \$\{\{ inputs\.scripts_ref\b")
THIS_REPO = "NjordLabs/cppdevops"
SHA = "a5bc3b63445b605201ca2e37f906f81575ba8291"

# What toJSON(job) gives a step: it names the repository of the workflow file.
# The owner here is not the present one, so no copy can name it (CPPD-NJORD-001).
JOB = json.dumps({"status": "success", "workflow_repository": THIS_REPO}, indent=2)

# (ref, repository, expected exit code)
CASES: tuple[tuple[str, str, int], ...] = (
    ("", THIS_REPO, 0),
    ("", "someone/caller", 1),
    (SHA, "someone/caller", 0),
    ("v6.13.0", "someone/caller", 0),
    ("main", "someone/caller", 1),
    ("feature-x", THIS_REPO, 1),
    (SHA[:39], "someone/caller", 1),
    (SHA.upper(), "someone/caller", 1),
    (SHA + "0", "someone/caller", 1),
    ("v6.13.0-rc1", "someone/caller", 1),
    ("6.13.0", "someone/caller", 1),
    ("refs/heads/main", "someone/caller", 1),
)


def run_body(lines: list[str], start: int) -> str:
    """Return the dedented ``run: |`` body of the step that starts at ``start``."""
    i = start + 1
    while i < len(lines) and lines[i].strip() != "run: |":
        if STEP_START.match(lines[i]):
            raise ValueError(f"line {start + 1}: step has no 'run: |' body")
        i += 1
    body: list[str] = []
    for line in lines[i + 1 :]:
        if line.strip() and not line.startswith(" " * 10):
            break
        body.append(line[10:])
    return "\n".join(body).strip() + "\n"


def scan(path: Path, bodies: dict[str, list[str]]) -> list[str]:
    """Collect step bodies of one workflow and return ordering errors."""
    errors: list[str] = []
    lines = path.read_text(encoding="utf-8").split("\n")
    guarded = False
    for number, line in enumerate(lines):
        if JOB_START.match(line):
            guarded = False
        elif line.strip() == STEP_NAME:
            guarded = True
            body = run_body(lines, number)
            bodies.setdefault(body, []).append(f"{path}:{number + 1}")
        elif SCRIPTS_CHECKOUT.match(line) and not guarded:
            errors.append(f"{path}:{number + 1}: scripts_ref checkout without an earlier check step")
    return errors


def run_cases(body: str) -> list[str]:
    """Run the body under sh for each case and return mismatches."""
    errors: list[str] = []
    for ref, repo, want in CASES:
        result = subprocess.run(
            ["sh", "-eu", "-c", body],
            env={
                "PATH": "/usr/bin:/bin",
                "SCRIPTS_REF": ref,
                "REPO": repo,
                "JOB": JOB,
            },
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != want:
            errors.append(f"ref {ref!r} in {repo}: exit {result.returncode}, expected {want}")
    return errors


def main() -> int:
    """Scan every workflow and report each fault."""
    bodies: dict[str, list[str]] = {}
    errors: list[str] = []
    for path in sorted(Path(".github/workflows").glob("*.yml")):
        errors += scan(path, bodies)
    if not bodies:
        errors.append(f"no step named {STEP_NAME!r} found")
    elif len(bodies) > 1:
        for places in bodies.values():
            errors.append("copies differ; one variant is at " + ", ".join(places))
    else:
        errors += run_cases(next(iter(bodies)))
    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    if errors:
        return 1
    count = sum(len(v) for v in bodies.values())
    print(f"scripts_ref check: {count} steps, {len(CASES)} cases ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
