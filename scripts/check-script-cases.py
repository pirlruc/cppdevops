#!/usr/bin/env python3
"""Cases of the repository scripts and of workflow rules (CI-035).

Standard library only, so the token-free ``pins`` job and check-ci-local.sh run
it. The coverage cases here use a stand-in for gcovr; the real tool runs in the
``coverage`` pair of fixtures/ through check-fixtures.sh.

Usage: python3 scripts/check-script-cases.py [unittest arguments]
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


def load(name: str) -> ModuleType:
    """Import a module of scripts/ by its file, without changing sys.path."""
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


doc_coverage_headers = load("doc_coverage_headers")
WORKFLOWS = ROOT / ".github" / "workflows"
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.invalid",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.invalid",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_COUNT": "1",
    "GIT_CONFIG_KEY_0": "protocol.file.allow",
    "GIT_CONFIG_VALUE_0": "always",
}


def run(
    args: list[str], cwd: Path, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    """Run a command and return its result without raising."""
    merged = {**os.environ, **GIT_ENV, **(env or {})}
    return subprocess.run(args, cwd=cwd, env=merged, capture_output=True, text=True, check=False)


def git(cwd: Path, *args: str) -> str:
    """Run git and fail the test on an error."""
    result = run(["git", *args], cwd)
    if result.returncode != 0:
        raise AssertionError(f"git {' '.join(args)}: {result.stderr}")
    return result.stdout.strip()


def write(path: Path, text: str, mode: int = 0o644) -> None:
    """Write a file and its parent folders."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    path.chmod(mode)


def jobs(path: Path) -> dict[str, str]:
    """Return the text of each job of one workflow."""
    text = path.read_text(encoding="utf-8").split("\njobs:\n", 1)[1]
    parts = re.split(r"^  ([A-Za-z0-9_-]+):\n", text, flags=re.MULTILINE)
    return dict(zip(parts[1::2], parts[2::2]))


def steps(job: str) -> list[str]:
    """Return the text of each step of one job."""
    return re.split(r"^      - ", job, flags=re.MULTILINE)[1:]


def step(path: Path, name: str) -> str:
    """Return the one step of a workflow that has this name."""
    found = [s for j in jobs(path).values() for s in steps(j) if s.startswith(f"name: {name}\n")]
    if len(found) != 1:
        raise AssertionError(f"{path.name}: {len(found)} steps named {name!r}")
    return found[0]


def run_block(text: str) -> str:
    """Return the dedented ``run: |`` body of a step."""
    body = text.split("        run: |\n", 1)[1]
    lines = []
    for line in body.split("\n"):
        if line and not line.startswith(" " * 10):
            break
        lines.append(line[10:])
    return "\n".join(lines)


class TempCase(unittest.TestCase):
    """A test with an empty folder."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)


class SubmodulePins(TempCase):
    """SC-DEP-004: both gitlinks are compared with the pins file."""

    PINS = {".github/scaffold": "1" * 40, "docs/guardrails": "2" * 40}

    def check(self, links: dict[str, str]) -> subprocess.CompletedProcess[str]:
        git(self.tmp, "init", "-q")
        modules, pins = "", ""
        for path, sha in self.PINS.items():
            modules += f'[submodule "{path}"]\n\tpath = {path}\n\turl = ./x\n'
            pins += f"{path} 1.0.0 {sha}\n"
        write(self.tmp / ".gitmodules", modules)
        write(self.tmp / ".github/submodule-pins.txt", pins)
        for path, sha in links.items():
            git(self.tmp, "update-index", "--add", "--cacheinfo", f"160000,{sha},{path}")
        git(self.tmp, "add", ".gitmodules", ".github/submodule-pins.txt")
        git(self.tmp, "commit", "-qm", "x")
        return run(["sh", str(SCRIPTS / "check-submodule-pins.sh")], self.tmp)

    def test_pinned_gitlinks_pass(self) -> None:
        self.assertEqual(self.check(self.PINS).returncode, 0)

    def test_moved_gitlink_fails(self) -> None:
        for path in self.PINS:
            with self.subTest(path=path):
                shutil.rmtree(self.tmp / ".git", ignore_errors=True)
                result = self.check({**self.PINS, path: "3" * 40})
                self.assertEqual(result.returncode, 1)
                self.assertIn(path, result.stderr)


class ReadThresholds(TempCase):
    """CPPD-BUG-05: comments and quotes are not part of a threshold."""

    def read(self, line: str) -> subprocess.CompletedProcess[str]:
        write(self.tmp / "t.yml", line + "\n")
        return run(["bash", str(SCRIPTS / "read-thresholds.sh"), "k", "t.yml"], self.tmp)

    def test_values(self) -> None:
        for line in ("k: 95", "k: 95  # CPP-TEST-003", 'k: "95"', "k: '95' # x", "k: 95\r"):
            with self.subTest(line=line):
                result = self.read(line)
                self.assertEqual((result.returncode, result.stdout), (0, "95\n"), result.stderr)
        self.assertEqual(self.read("k: 2.5").stdout, "2.5\n")

    def test_no_number_fails(self) -> None:
        for line in ("k:", "k:   # to be set", 'k: ""', 'k: "95', "k: high", "k: [1]", "k: -"):
            with self.subTest(line=line):
                result = self.read(line)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertEqual(result.stdout, "")


class ThresholdDrift(TempCase):
    """CPPD-BUG-05: common-threshold-drift runs the script with sh."""

    def drift(self, vended: str, upstream: str) -> subprocess.CompletedProcess[str]:
        write(self.tmp / "scripts/cpp.profile.thresholds.yml", vended)
        write(self.tmp / "docs/guardrails/cpp/profile.thresholds.yml", upstream)
        shutil.copy(SCRIPTS / "check-threshold-drift.sh", self.tmp / "scripts")
        return run(["sh", "scripts/check-threshold-drift.sh"], self.tmp)

    def test_same_values_pass_under_sh(self) -> None:
        result = self.drift("# a\nk: 1\nl:\n  - x\n", "# b\nk: 1  # ID\n\nl:\n  - x # y\n")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_changed_list_item_fails(self) -> None:
        result = self.drift("l:\n  - x\n", "l:\n  - y\n")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("drifted", result.stderr)

    def test_self_ci_uses_the_shared_drift_job(self) -> None:
        job = jobs(WORKFLOWS / "cppdevops-ci.yml")["threshold-drift"]
        self.assertRegex(job, r"uses: \S+/common-threshold-drift\.yml@[0-9a-f]{40}")


class Coverage(TempCase):
    """CPPD-BUG-03: per-module thresholds and no pass on a filter miss."""

    def coverage(
        self, files: list[tuple[str, int, int]], sources: list[str], driver: bool = True
    ) -> subprocess.CompletedProcess[str]:
        lib, tools = self.tmp / "lib", self.tmp / "bin"
        for source in sources:
            write(lib / source, "\n")
        (lib / "build").mkdir(parents=True, exist_ok=True)
        tools.mkdir(exist_ok=True)
        for name in ("bash", "sh", "dirname", "grep", "head", "awk", "tr", "id", "find", "python3"):
            link = tools / name
            if not link.exists():
                link.symlink_to(shutil.which(name))
        total = sum(f[1] for f in files)
        covered = sum(f[2] for f in files)
        report = {
            "line_total": total,
            "line_covered": covered,
            "line_percent": 100.0 * covered / total if total else 0.0,
            "branch_total": 0,
            "branch_covered": 0,
            "branch_percent": 0.0,
            "files": [
                {"filename": n, "line_total": t, "line_covered": c,
                 "branch_total": 0, "branch_covered": 0}
                for n, t, c in files
            ],
        }
        write(self.tmp / "report.json", json.dumps(report))
        write(
            tools / "gcovr",
            "#!/usr/bin/env python3\nimport shutil, sys\n"
            f"shutil.copy({str(self.tmp / 'report.json')!r}, "
            "sys.argv[sys.argv.index('--json-summary') + 1])\n",
            0o755,
        )
        if driver:
            write(tools / "llvm-cov", "#!/bin/sh\n", 0o755)
        return run(["bash", str(SCRIPTS / "check-coverage.sh"), str(lib)], self.tmp, {"PATH": str(tools)})

    def test_covered_library_passes(self) -> None:
        result = self.coverage([("src/a.cpp", 10, 10)], ["src/a.cpp"])
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_one_module_under_the_threshold_fails(self) -> None:
        result = self.coverage(
            [("modules/a/src/a.cpp", 990, 990), ("modules/b/src/b.cpp", 10, 0)],
            ["modules/a/src/a.cpp", "modules/b/src/b.cpp"],
        )
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("modules/b", result.stderr)

    def test_module_with_sources_and_no_lines_fails(self) -> None:
        result = self.coverage(
            [("modules/a/src/a.cpp", 10, 10)], ["modules/a/src/a.cpp", "modules/b/src/b.cpp"]
        )
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("modules/b", result.stderr)

    def test_no_lines_with_sources_fails(self) -> None:
        result = self.coverage([], ["src/a.cpp"])
        self.assertEqual(result.returncode, 1, result.stdout)

    def test_header_only_library_passes(self) -> None:
        result = self.coverage([], ["include/x/a.hpp"])
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_no_gcov_driver_fails(self) -> None:
        result = self.coverage([("src/a.cpp", 10, 10)], ["src/a.cpp"], driver=False)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("gcov", result.stderr)


class DocCoverageHeaders(TempCase):
    """CPPD-BUG-02: the doc coverage gate reads the folders of lint-units.sh.

    The counting itself needs libclang; the doc-coverage pair of fixtures/
    runs it in the ci-cpp image.
    """

    def headers(self) -> list[str]:
        roots = doc_coverage_headers.include_roots(self.tmp.resolve(), None)
        found = doc_coverage_headers.all_public_headers(roots)
        return [path.relative_to(self.tmp.resolve()).as_posix() for path in found]

    def test_module_headers_without_an_include_folder(self) -> None:
        write(self.tmp / "modules/a/include/a/a.hpp", "")
        write(self.tmp / "modules/b/include/b/b.hpp", "")
        write(self.tmp / "modules/b/src/b.hpp", "")
        self.assertEqual(self.headers(), ["modules/a/include/a/a.hpp", "modules/b/include/b/b.hpp"])

    def test_include_and_module_headers(self) -> None:
        write(self.tmp / "include/x/top.hpp", "")
        write(self.tmp / "modules/m/include/m/m.hpp", "")
        self.assertEqual(self.headers(), ["include/x/top.hpp", "modules/m/include/m/m.hpp"])

    def test_linked_module_header_is_listed_once_under_include(self) -> None:
        write(self.tmp / "modules/m/include/m/m.hpp", "")
        (self.tmp / "include").mkdir()
        (self.tmp / "include/m").symlink_to("../modules/m/include/m")
        self.assertEqual(self.headers(), ["include/m/m.hpp"])

    def test_detail_headers_are_private(self) -> None:
        write(self.tmp / "modules/m/include/m/m.hpp", "")
        write(self.tmp / "modules/m/include/m/detail/d.hpp", "")
        self.assertEqual(self.headers(), ["modules/m/include/m/m.hpp"])
        roots = doc_coverage_headers.include_roots(self.tmp.resolve(), None)
        detail = str(self.tmp.resolve() / "modules/m/include/m/detail/d.hpp")
        self.assertIsNone(doc_coverage_headers.public_header(detail, roots))

    def test_no_header_is_an_empty_list(self) -> None:
        write(self.tmp / "src/a.cpp", "")
        self.assertEqual(self.headers(), [])


def benchmark_document(times: dict[str, float], repetitions: int = 10, cpus: int = 4) -> str:
    """Return Google Benchmark JSON with a median (and a mean) per benchmark, in ns."""
    entries = []
    for name, value in times.items():
        for aggregate in ("mean", "median"):
            entries.append({
                "name": f"{name}_{aggregate}", "run_name": name, "run_type": "aggregate",
                "repetitions": repetitions, "aggregate_name": aggregate,
                "aggregate_unit": "time", "real_time": value / 1000.0,
                "cpu_time": value / 1000.0, "time_unit": "us",
            })
    return json.dumps({"context": {"num_cpus": cpus}, "benchmarks": entries})


class BenchCompare(TempCase):
    """CPP-PERF-004 and CI-022: scripts/bench-compare.py and the cpp-tests steps."""

    SCRIPT = SCRIPTS / "bench-compare.py"

    def compare(
        self, record: dict[str, float], now: dict[str, float], *extra: str, **kw: int
    ) -> subprocess.CompletedProcess[str]:
        write(self.tmp / "record.json", benchmark_document(record))
        write(self.tmp / "now.json", benchmark_document(now, **kw))
        args = ["python3", str(self.SCRIPT), "--record", "record.json", *extra, "now.json"]
        return run(args, self.tmp)

    def test_within_the_tolerance_both_ways_passes(self) -> None:
        result = self.compare({"BM_a": 1000.0, "BM_b": 1000.0}, {"BM_a": 1090.0, "BM_b": 910.0})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("benchmark BM_a: record 1000.0 ns, median 1090.0 ns, +9.0%", result.stdout)

    def test_slower_past_the_tolerance_fails(self) -> None:
        result = self.compare({"BM_a": 1000.0}, {"BM_a": 1110.0})
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("CPP-PERF-004: BM_a moved +11.0%", result.stderr)

    def test_faster_past_the_tolerance_fails(self) -> None:
        result = self.compare({"BM_a": 1000.0}, {"BM_a": 890.0})
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("CPP-PERF-004: BM_a moved -11.0%", result.stderr)

    def test_new_and_missing_benchmarks_fail(self) -> None:
        result = self.compare({"BM_a": 1000.0, "BM_gone": 5.0}, {"BM_a": 1000.0, "BM_new": 5.0})
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("BM_gone is in the record and did not run", result.stderr)
        self.assertIn("BM_new has no record", result.stderr)

    def test_a_median_of_fewer_than_three_runs_fails(self) -> None:
        result = self.compare({"BM_a": 1000.0}, {"BM_a": 1000.0}, repetitions=2)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("a median of 2 runs", result.stderr)

    def test_no_median_fails(self) -> None:
        write(self.tmp / "record.json", benchmark_document({"BM_a": 1000.0}))
        runs = {"benchmarks": [{"name": "BM_a", "run_type": "iteration"}]}
        write(self.tmp / "now.json", json.dumps(runs))
        result = run(["python3", str(self.SCRIPT), "--record", "record.json", "now.json"], self.tmp)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("CI-035", result.stderr)

    def test_record_of_another_runner_class_fails(self) -> None:
        result = self.compare({"BM_a": 1000.0}, {"BM_a": 1000.0}, cpus=2)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("runner class", result.stderr)

    def test_missing_record_fails_and_keeps_the_record_of_the_run(self) -> None:
        write(self.tmp / "now.json", benchmark_document({"BM_a": 1000.0}))
        args = ["--record", "none.json", "--write-record", "out/r.json", "now.json"]
        result = run(["python3", str(self.SCRIPT), *args], self.tmp)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("no record at none.json", result.stderr)
        written = json.loads((self.tmp / "out/r.json").read_text(encoding="utf-8"))
        self.assertEqual([e["name"] for e in written["benchmarks"]], ["BM_a_median"])

    def test_the_caller_profile_sets_the_tolerance(self) -> None:
        write(self.tmp / "p.yml", "benchmark_median_tolerance_percent: 50  # a deviation\n")
        profiles = ("--profile", "missing.yml", "--profile", "p.yml")
        result = self.compare({"BM_a": 1000.0}, {"BM_a": 1400.0}, *profiles)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("tolerance: 50.0% from p.yml", result.stdout)

    def test_the_tolerance_input_wins(self) -> None:
        write(self.tmp / "p.yml", "benchmark_median_tolerance_percent: 50\n")
        given = ("--profile", "p.yml", "--tolerance", "5")
        result = self.compare({"BM_a": 1000.0}, {"BM_a": 1400.0}, *given)
        self.assertEqual(result.returncode, 1, result.stdout)

    def test_an_empty_profile_key_fails_closed(self) -> None:
        write(self.tmp / "p.yml", "benchmark_median_tolerance_percent:   # to be set\n")
        result = self.compare({"BM_a": 1000.0}, {"BM_a": 1000.0}, "--profile", "p.yml")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("empty threshold key", result.stderr)

    def test_the_built_in_default_is_the_guardrails_value(self) -> None:
        """CI-022: without a caller profile the value at the guardrails pin applies."""
        profile = ROOT / "docs/guardrails/cpp/profile.thresholds.yml"
        if not profile.is_file():
            profile = SCRIPTS / "cpp.profile.thresholds.yml"
        key = "benchmark_median_tolerance_percent"
        want = run(["bash", str(SCRIPTS / "read-thresholds.sh"), key, str(profile)], self.tmp)
        self.assertEqual(want.returncode, 0, want.stderr)
        result = self.compare({"BM_a": 1000.0}, {"BM_a": 1000.0}, "--profile", "missing.yml")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"tolerance: {float(want.stdout)}% built in", result.stdout)
        self.assertIn("CI-022", result.stdout)

    def test_a_link_to_the_script_still_fails(self) -> None:
        """CI-035: a run through a symbolic link is still the gate."""
        (self.tmp / "link.py").symlink_to(self.SCRIPT)
        write(self.tmp / "record.json", benchmark_document({"BM_a": 1000.0}))
        write(self.tmp / "now.json", benchmark_document({"BM_a": 2000.0}))
        result = run(["python3", "link.py", "--record", "record.json", "now.json"], self.tmp)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("CPP-PERF-004: BM_a moved", result.stderr)

    def step_body(self, executables: str) -> subprocess.CompletedProcess[str]:
        """Run the compare step of cpp-tests.yml with stub benchmark executables."""
        lib, workspace = self.tmp / "lib", self.tmp / "ws"
        (workspace / "_cppdevops").mkdir(parents=True)
        (workspace / "_cppdevops/scripts").symlink_to(SCRIPTS)
        for name in ("a", "b"):
            write(lib / f"build-bench/{name}.json", benchmark_document({f"BM_{name}": 1000.0}))
            write(
                lib / f"build-bench/{name}",
                '#!/bin/sh\nfor arg; do case "${arg}" in --benchmark_out=*) '
                'cp "$0.json" "${arg#--benchmark_out=}" ;; esac; done\n',
                0o755,
            )
        write(lib / "record.json", benchmark_document({"BM_a": 1000.0, "BM_b": 1000.0}))
        env = {
            "GITHUB_WORKSPACE": str(workspace), "RUNNER_TEMP": str(self.tmp / "runner"),
            "GITHUB_OUTPUT": str(self.tmp / "output"), "BENCHMARK_RECORD": "record.json",
            "BENCHMARK_EXECUTABLES": executables, "BENCHMARK_REPETITIONS": "10",
            "BENCHMARK_METRIC": "real_time", "BENCHMARK_TOLERANCE": "",
            "LIBRARY_PATH": "libs/x", "SUFFIX": "",
        }
        (self.tmp / "output").touch()
        name = "Compare the benchmarks with the record"
        body = run_block(step(WORKFLOWS / "cpp-tests.yml", name))
        return run(["bash", "-eo", "pipefail", "-c", body], lib, env)

    def test_step_runs_every_executable_of_a_list(self) -> None:
        """CI-035: a list input on several lines is read whole."""
        result = self.step_body("a\n\n  b  \n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("BM_b: record 1000.0 ns", result.stdout)
        output = (self.tmp / "output").read_text(encoding="utf-8")
        self.assertEqual(output, "artifact=benchmark-record-libs-x-\n")

    def test_step_with_one_of_two_recorded_executables_fails(self) -> None:
        result = self.step_body("a\n")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("BM_b is in the record and did not run", result.stderr)
        self.assertIn("artifact=", (self.tmp / "output").read_text(encoding="utf-8"))

    def test_step_with_no_executable_fails(self) -> None:
        result = self.step_body("\n")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("CI-035", result.stderr)

    def test_the_gate_collects_both_benchmark_steps(self) -> None:
        gate = step(WORKFLOWS / "cpp-tests.yml", "Gate — tests")
        self.assertIn('bench_build="${BENCH_BUILD}"', gate)
        self.assertIn('bench="${BENCH}"', gate)


class AbiSteps(TempCase):
    """CPPD-BUG-04: the abi_check steps of cpp-quality.yml."""

    QUALITY = WORKFLOWS / "cpp-quality.yml"

    def test_upload_only_when_abidiff_ran(self) -> None:
        self.assertIn("steps.abi.outcome != 'skipped'", step(self.QUALITY, "Upload the ABI report"))

    def test_added_symbols_are_not_called_a_failure(self) -> None:
        for path in (self.QUALITY, SCRIPTS / "run-abidiff.sh"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Any ABI change fails", text)
            self.assertIn("added symbols pass", text.lower())

    def test_baseline_worktree_has_its_submodules(self) -> None:
        dep, repo = self.tmp / "dep", self.tmp / "repo"
        for folder in (dep, repo):
            folder.mkdir()
            git(folder, "init", "-q", "-b", "main")
        write(dep / "dep.txt", "x\n")
        git(dep, "add", ".")
        git(dep, "commit", "-qm", "dep")
        write(repo / "CMakeLists.txt", "\n")
        git(repo, "submodule", "add", "-q", str(dep), "third_party/dep")
        git(repo, "add", ".")
        git(repo, "commit", "-qm", "base")
        write(repo / "_cppdevops/scripts/cmake-ci.sh", "exit 0\n")
        write(self.tmp / "bin/cmake", "#!/bin/sh\n", 0o755)
        env = {
            "PATH": f"{self.tmp / 'bin'}:{os.environ['PATH']}",
            "RUNNER_TEMP": str(self.tmp / "runner"),
            "GITHUB_WORKSPACE": str(repo),
            "SHA": git(repo, "rev-parse", "HEAD"),
            "LIBRARY_PATH": ".",
            "TESTS_OPTION": "",
            "VCPKG_TRIPLET": "",
        }
        body = run_block(step(self.QUALITY, "Build the ABI baseline and candidate"))
        result = run(["bash", "-c", body], repo, env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.tmp / "runner/abi/old-src/third_party/dep/dep.txt").is_file())


class DockerHubGuard(TempCase):
    """REL-PUB-002: Docker Hub stays on while its secrets exist.

    It is left out without them, or when the variable DOCKERHUB_PUBLISH is
    false, with the meaning that containerdevops 6.28.0 gives it.
    """

    CALLERS = (("ci-cpp-image.yml", "DOCKERHUB_TOKEN"),
               ("hub-description.yml", "DOCKERHUB_DESCRIPTION_TOKEN"))
    IMAGES = ("ci-cpp", "ci-cpp-opencv")
    ON = "needs.settings.outputs.dockerhub == 'true'"
    # TURNED_OFF, HAS_USERNAME, HAS_TOKEN, and whether Docker Hub is used.
    CASES = (("false", "true", "true", "true"), ("true", "true", "true", "false"),
             ("false", "false", "true", "false"), ("false", "true", "false", "false"))

    def test_the_decision(self) -> None:
        """The step of the settings job, run as the workflow has it."""
        for workflow, token in self.CALLERS:
            decide = step(WORKFLOWS / workflow, "Decide whether Docker Hub is used")
            for line in ("TURNED_OFF: ${{ vars.DOCKERHUB_PUBLISH == 'false' }}",
                         "HAS_USERNAME: ${{ secrets.DOCKERHUB_USERNAME != '' }}",
                         "HAS_TOKEN: ${{ secrets." + token + " != '' }}"):
                self.assertIn(line, decide)
            for turned_off, username, has_token, expected in self.CASES:
                with self.subTest(workflow=workflow, case=(turned_off, username, has_token)):
                    output = self.tmp / "output"
                    output.write_text("", encoding="utf-8")
                    env = {"GITHUB_OUTPUT": str(output), "TURNED_OFF": turned_off,
                           "HAS_USERNAME": username, "HAS_TOKEN": has_token}
                    result = run(["bash", "-c", run_block(decide)], self.tmp, env)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(output.read_text(encoding="utf-8"), f"dockerhub={expected}\n")
                    skipped = "::notice::Docker Hub was skipped" in result.stdout
                    self.assertEqual(skipped, expected == "false")

    def test_the_publish_leaves_docker_hub_out(self) -> None:
        """An empty image name publishes to GHCR only; the run still happens."""
        found = jobs(WORKFLOWS / "ci-cpp-image.yml")
        for image in self.IMAGES:
            with self.subTest(image=image):
                self.assertIn("    needs: settings\n", found[image])
                value = f"${{{{ {self.ON} && 'pirlruc/{image}' || '' }}}}"
                self.assertIn(f"      dockerhub_image: {value}\n", found[image])

    def test_the_overview_push_is_skipped(self) -> None:
        """Without Docker Hub there is no Overview to push."""
        found = jobs(WORKFLOWS / "hub-description.yml")
        for image in self.IMAGES:
            with self.subTest(image=image):
                self.assertIn("    needs: settings\n", found[image])
                self.assertIn(f"    if: {self.ON}\n", found[image])


class WorkflowRules(unittest.TestCase):
    """Rules that hold for every workflow."""

    workflows = tuple(sorted(WORKFLOWS.glob("*.yml")))

    def test_top_level_permissions_are_empty(self) -> None:
        """CI-025: default deny; each job grants what it needs."""
        for path in self.workflows:
            with self.subTest(path=path.name):
                self.assertIn("\npermissions: {}\n", path.read_text(encoding="utf-8"))

    def test_unused_scripts_ref_is_marked_deprecated(self) -> None:
        text = (WORKFLOWS / "cpp-devcontainer.yml").read_text(encoding="utf-8")
        block = text.split("      scripts_ref:\n", 1)[1].split("      runner_image:\n", 1)[0]
        self.assertIn("Deprecated", block)

    def test_vcpkg_token_file_is_removed(self) -> None:
        """CPPD-SEC-01: a later always() step removes the file with the token."""
        seen = 0
        for path in self.workflows:
            for name, job in jobs(path).items():
                found = steps(job)
                made = [i for i, s in enumerate(found) if "scripts/prepare-vcpkg.sh" in s]
                if not made:
                    continue
                seen += 1
                with self.subTest(job=f"{path.name}:{name}"):
                    removed = [
                        s for s in found[made[0] + 1 :]
                        if 'rm -f "${RUNNER_TEMP}/vcpkg-gitconfig"' in s
                        and re.search(r"^        if: always\(\)", s, re.MULTILINE)
                    ]
                    self.assertEqual(len(removed), 1)
        self.assertGreater(seen, 0)

    def test_retired_ubuntu_compile_is_off_and_warns(self) -> None:
        """CPPD-DES-01."""
        path = WORKFLOWS / "cpp-tests.yml"
        block = path.read_text(encoding="utf-8").split("      run_ubuntu_compile:\n", 1)[1]
        self.assertIn("default: false", block.split("property_test_label:", 1)[0])
        self.assertIn("::warning::", jobs(path)["ubuntu-compile"])

    def test_reusable_linux_jobs_take_the_runner_label(self) -> None:
        """CPPD-NJORD-001: only macOS jobs name their runner."""
        for path in self.workflows:
            if "\n  workflow_call:\n" not in path.read_text(encoding="utf-8"):
                continue
            for name, job in jobs(path).items():
                for label in re.findall(r"^    runs-on: (.*)$", job, re.MULTILINE):
                    with self.subTest(job=f"{path.name}:{name}"):
                        self.assertRegex(label, r"fromJSON\(inputs\.runs_on|^macos-")
                if re.search(r"^    uses: ", job, re.MULTILINE):
                    with self.subTest(job=f"{path.name}:{name}"):
                        self.assertIn("runs_on: ${{ inputs.runs_on }}", job)

    def test_no_guard_names_the_owner(self) -> None:
        """CPPD-NJORD-001: a guard survives a move to another owner."""
        fixed = re.compile(
            r"""("\$\{REPO\}"|github\.repository)\s*(!=|==|=)\s*["'][\w.-]+/[\w.-]+["']"""
        )
        for path in self.workflows:
            with self.subTest(path=path.name):
                self.assertIsNone(fixed.search(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
