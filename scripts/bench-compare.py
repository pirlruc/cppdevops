#!/usr/bin/env python3
"""Compare Google Benchmark medians with a recorded baseline (CPP-PERF-004).

Runs each ``--run`` executable with repeated runs and reads its JSON, or reads
JSON files that Google Benchmark wrote, and takes the median of each benchmark.
A benchmark fails when its median moves from the record by more than the
tolerance, faster or slower, when it has no record, or when a recorded
benchmark did not run. Nothing measured fails (CI-035).

The tolerance is ``benchmark_median_tolerance_percent``. It comes from
``--tolerance`` (a recorded deviation of the caller), else from the first
``--profile`` file that exists, else from ``cpp.profile.thresholds.yml`` beside
this script: the value at the guardrails pin of cppdevops, which the threshold
drift check keeps equal to it (CI-022). The log says which one applies.

The record is a Google Benchmark JSON document with the median entries.
``--write-record`` writes that document for this run, so a maintainer can take
it as the new record when a change moves a benchmark on purpose. The record is
taken on the runner class of the check: a record whose ``num_cpus`` differs from
the run fails.

Exit 0 when every benchmark is within the tolerance, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

SCRIPTS = Path(__file__).resolve().parent
KEY = "benchmark_median_tolerance_percent"
BUILT_IN = SCRIPTS / "cpp.profile.thresholds.yml"
MIN_REPETITIONS = 3
NS_PER_UNIT = {"ns": 1.0, "us": 1e3, "ms": 1e6, "s": 1e9}
METRICS = ("real_time", "cpu_time")

Document = dict[str, Any]


class InputError(Exception):
    """An input that the comparison cannot use."""


def read_threshold(path: Path) -> float:
    """Read the tolerance with read-thresholds.sh, which fails closed."""
    result = subprocess.run(
        ["bash", str(SCRIPTS / "read-thresholds.sh"), KEY, str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise InputError(result.stderr.strip())
    value = float(result.stdout)
    if value < 0:
        raise InputError(f"{KEY} in {path} is negative: {value}")
    return value


def tolerance(given: float | None, profiles: list[Path]) -> float:
    """Return the tolerance in percent and say where it comes from."""
    if given is not None:
        if given < 0:
            raise InputError(f"--tolerance is negative: {given}")
        print(f"tolerance: {given}% from the caller input (a recorded deviation)")
        return given
    for profile in profiles:
        if profile.is_file():
            value = read_threshold(profile)
            print(f"tolerance: {value}% from {profile}")
            return value
    value = read_threshold(BUILT_IN)
    tried = ", ".join(str(p) for p in profiles) or "none given"
    print(
        f"tolerance: {value}% built in: no caller profile ({tried}), so the value "
        "at the guardrails pin of cppdevops applies (CI-022)"
    )
    return value


def load(path: Path) -> Document:
    """Read one Google Benchmark JSON document."""
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise InputError(f"no file at {path}") from error
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise InputError(f"{path} is not a Google Benchmark JSON document: {error}") from error
    if not isinstance(document, dict) or not isinstance(document.get("benchmarks"), list):
        raise InputError(f"{path} has no benchmarks list")
    return document


def median_entries(document: Document) -> list[Document]:
    """Return the median aggregates of the time of each benchmark."""
    return [
        entry
        for entry in document["benchmarks"]
        if entry.get("run_type") == "aggregate"
        and entry.get("aggregate_name") == "median"
        and entry.get("aggregate_unit", "time") == "time"
    ]


def entry_name(entry: Document) -> str:
    """Return the benchmark name of a median entry."""
    name = entry.get("run_name") or str(entry.get("name", "")).removesuffix("_median")
    if not name:
        raise InputError(f"a median entry has no name: {entry}")
    return name


def nanoseconds(entry: Document, metric: str) -> float:
    """Return the metric of a median entry in nanoseconds."""
    name = entry_name(entry)
    repetitions = entry.get("repetitions", 0)
    if repetitions < MIN_REPETITIONS:
        raise InputError(f"{name}: a median of {repetitions} runs; run {MIN_REPETITIONS} or more")
    scale = NS_PER_UNIT.get(entry.get("time_unit", "ns"))
    if scale is None or metric not in entry:
        raise InputError(f"{name}: no {metric} in a known time unit")
    return float(entry[metric]) * scale


def medians(entries: list[Document], metric: str, source: str) -> dict[str, float]:
    """Map each benchmark name to its median in nanoseconds."""
    found: dict[str, float] = {}
    for entry in entries:
        name = entry_name(entry)
        if name in found:
            raise InputError(f"{name}: two medians in {source}")
        found[name] = nanoseconds(entry, metric)
    return found


def run_benchmarks(executables: list[Path], repetitions: int, out: Path) -> list[Path]:
    """Run each executable with repeated runs and return its JSON files."""
    files: list[Path] = []
    for number, executable in enumerate(executables):
        if not executable.is_file():
            raise InputError(f"no benchmark executable at {executable}")
        result = out / f"{number}-{executable.name}.json"
        command = [
            str(executable),
            f"--benchmark_repetitions={repetitions}",
            "--benchmark_report_aggregates_only=true",
            f"--benchmark_out={result}",
            "--benchmark_out_format=json",
        ]
        print("+ " + " ".join(command), flush=True)
        code = subprocess.run(command, check=False).returncode
        if code != 0:
            raise InputError(f"{executable} exited {code}")
        files.append(result)
    return files


def check_runner(record: Document, runs: list[Document]) -> None:
    """Fail when the record was taken on a runner with another CPU count."""
    want = record.get("context", {}).get("num_cpus")
    for run in runs:
        got = run.get("context", {}).get("num_cpus")
        if want and got and want != got:
            raise InputError(
                f"the record was taken with {want} CPUs and this runner has {got}: "
                "take the record on the runner class of the check (CPP-PERF-004)"
            )


def compare(record: dict[str, float], now: dict[str, float], limit: float) -> list[str]:
    """Print each benchmark and return the ones that fail."""
    failures: list[str] = []
    for name in sorted(record.keys() | now.keys()):
        if name not in now:
            failures.append(f"{name} is in the record and did not run")
            continue
        if name not in record:
            failures.append(f"{name} has no record")
            continue
        base = record[name]
        if base <= 0:
            raise InputError(f"{name}: the record is {base} ns")
        change = 100.0 * (now[name] - base) / base
        verdict = "ok" if abs(change) <= limit + 1e-9 else "moved"
        print(
            f"benchmark {name}: record {base:.1f} ns, median {now[name]:.1f} ns, "
            f"{change:+.1f}% (tolerance {limit}%): {verdict}"
        )
        if verdict != "ok":
            failures.append(f"{name} moved {change:+.1f}%, more than {limit}%")
    return failures


def write_record(path: Path, runs: list[Document], entries: list[Document]) -> None:
    """Write the medians of this run as a record document."""
    document = {
        "context": runs[0].get("context", {}),
        "benchmarks": sorted(entries, key=entry_name),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    print(f"record of this run: {path}")


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Parse the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    parser.add_argument("--record", required=True, type=Path, help="the recorded baseline")
    parser.add_argument("--run", action="append", default=[], type=Path, help="an executable")
    parser.add_argument("--repetitions", type=int, default=10, help="runs per benchmark")
    parser.add_argument("--profile", action="append", default=[], type=Path)
    parser.add_argument("--tolerance", type=float, help="a recorded deviation, in percent")
    parser.add_argument("--metric", choices=METRICS, default="real_time")
    parser.add_argument("--write-record", type=Path, help="where to write this run's record")
    parser.add_argument("results", nargs="*", type=Path, help="Google Benchmark JSON files")
    return parser.parse_args(argv)


def measure(args: argparse.Namespace, scratch: Path) -> tuple[list[str], int]:
    """Run or read the benchmarks, compare them with the record, and count them."""
    limit = tolerance(args.tolerance, args.profile)
    if args.repetitions < MIN_REPETITIONS:
        raise InputError(f"--repetitions {args.repetitions}: run {MIN_REPETITIONS} or more")
    files = list(args.results) + run_benchmarks(args.run, args.repetitions, scratch)
    runs = [load(path) for path in files]
    entries = [entry for run in runs for entry in median_entries(run)]
    if not entries:
        raise InputError("no benchmark median was measured (CI-035)")
    now = medians(entries, args.metric, "this run")
    if args.write_record:
        write_record(args.write_record, runs, entries)
    if not args.record.is_file():
        raise InputError(f"no record at {args.record}: commit the record of a run (CPP-PERF-004)")
    record = load(args.record)
    check_runner(record, runs)
    failures = compare(medians(median_entries(record), args.metric, str(args.record)), now, limit)
    return failures, len(now)


def main(argv: list[str] | None = None) -> int:
    """Return 0 when every benchmark is within the tolerance of its record."""
    args = parse_args(argv)
    try:
        with tempfile.TemporaryDirectory() as scratch:
            failures, count = measure(args, Path(scratch))
    except InputError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    for failure in failures:
        print(f"CPP-PERF-004: {failure}", file=sys.stderr)
    if failures:
        print(
            "A change that moves a benchmark on purpose updates the record in the "
            "same change, from the record this job writes.",
            file=sys.stderr,
        )
        return 1
    print(f"benchmarks: {count} within the tolerance of the record")
    return 0


if __name__ == "__main__":
    sys.exit(main())
