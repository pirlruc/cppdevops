#!/usr/bin/env bash
# Coverage gate: compare gcovr/llvm-cov summary against guardrails thresholds,
# for the library and for each module (CPP-TEST-003).
set -euo pipefail

LIB="${1:?library path}"
ROOT="$(cd "${LIB}" && pwd)"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CPPDEVOPS_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

THRESH_FILE="${SCRIPT_DIR}/cpp.profile.thresholds.yml"
LIB_THRESH="${ROOT}/docs/guardrails/cpp/profile.thresholds.yml"
if [[ -f "${LIB_THRESH}" ]]; then
	THRESH_FILE="${LIB_THRESH}"
elif [[ -f "${CPPDEVOPS_ROOT}/docs/guardrails/cpp/profile.thresholds.yml" ]]; then
	THRESH_FILE="${CPPDEVOPS_ROOT}/docs/guardrails/cpp/profile.thresholds.yml"
fi

STMT_MIN="$(bash "${CPPDEVOPS_ROOT}/scripts/read-thresholds.sh" statement_coverage "${THRESH_FILE}")"
BRANCH_MIN="$(bash "${CPPDEVOPS_ROOT}/scripts/read-thresholds.sh" branch_coverage "${THRESH_FILE}")"

BUILD_DIR="${CPPDEVOPS_BUILD_DIR:-}"
if [[ -z "${BUILD_DIR}" ]]; then
	if [[ -d "${ROOT}/build-host" ]]; then
		BUILD_DIR="${ROOT}/build-host"
	else
		BUILD_DIR="${ROOT}/build"
	fi
fi
cd "${ROOT}"

if [[ ! -d "${BUILD_DIR}" ]]; then
	echo "error: build directory missing at ${BUILD_DIR}" >&2
	exit 1
fi

# Clang builds need llvm-cov as the gcov driver. The ci-cpp and ci-cpp-opencv
# images carry it; this script installs nothing and fails without a driver.
REPORT="${BUILD_DIR}/coverage.json"
GCOV_ARGS=()
if command -v llvm-cov >/dev/null 2>&1; then
	GCOV_ARGS=(--gcov-executable "llvm-cov gcov")
elif command -v llvm-cov-18 >/dev/null 2>&1; then
	GCOV_ARGS=(--gcov-executable "llvm-cov-18 gcov")
elif ! command -v gcov >/dev/null 2>&1; then
	echo "error: no gcov driver (llvm-cov, llvm-cov-18 or gcov) on PATH; use a current ci-cpp image (CI-035)" >&2
	exit 1
fi

if ! command -v gcovr >/dev/null 2>&1; then
	echo "error: gcovr not on PATH (install in ci-cpp image / local env)" >&2
	exit 1
fi

# Flat libraries live under include/ and src/. Module libraries live under
# modules/*/include and modules/*/src. The filters are relative to the root, so
# a path with regex characters, such as "+", cannot filter out every file.
if ! gcovr --root "${ROOT}" \
	--filter '^(include|src)/' \
	--filter '^modules/[^/]+/(include|src)/' \
	--json-summary "${REPORT}" \
	--exclude '^(.*/)?(test|external|build)/' \
	${GCOV_ARGS[@]+"${GCOV_ARGS[@]}"} \
	"${BUILD_DIR}"; then
	echo "error: gcovr failed to produce ${REPORT}" >&2
	exit 1
fi

if [[ ! -f "${REPORT}" ]]; then
	echo "error: coverage report missing at ${REPORT} after gcovr" >&2
	exit 1
fi

python3 - "${REPORT}" "${STMT_MIN}" "${BRANCH_MIN}" "${ROOT}" <<'PY'
import json, os, sys
from pathlib import Path

path, stmt_min, branch_min = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
root = Path(sys.argv[4]).resolve()
data = json.load(open(path))
files = data.get("files")
if not isinstance(files, list):
    print(f"error: could not parse the files of {path}", file=sys.stderr)
    sys.exit(1)


def group_of(name):
    """modules/<m> for a module file, "." for the top-level include and src."""
    real = Path(os.path.relpath((root / name).resolve(), root)).parts
    return "/".join(real[:2]) if len(real) > 2 and real[0] == "modules" else "."


# A folder with compiled sources must report lines: none means that the filters
# or the build missed them, not that there is nothing to cover.
def has_sources(folder):
    return any(p.suffix in (".cpp", ".cc", ".cxx") for p in folder.glob("src/**/*"))


groups = {}
for folder in [root, *sorted(root.glob("modules/*"))]:
    if has_sources(folder):
        groups["." if folder == root else f"modules/{folder.name}"] = []
for entry in files:
    groups.setdefault(group_of(entry["filename"]), []).append(entry)


def total(entries, key):
    return sum(int(e[key]) for e in entries)


ok = True


def check(label, entries, sources):
    global ok
    lines = total(entries, "line_total")
    if lines == 0:
        if sources:
            print(f"FAIL: {label} has .cpp files under src and no measured line", file=sys.stderr)
            ok = False
        else:
            print(f"coverage {label} has zero instrumentable lines (header-only / compile-time)")
        return
    stmt = 100.0 * total(entries, "line_covered") / lines
    branches = total(entries, "branch_total")
    branch = 100.0 * total(entries, "branch_covered") / branches if branches else None
    shown = "none" if branch is None else f"{branch:.1f}%"
    print(f"coverage {label} statement={stmt:.1f}% (min {stmt_min}) branch={shown} (min {branch_min})")
    if stmt < stmt_min:
        print(f"FAIL: {label} statement coverage {stmt:.1f} < {stmt_min}", file=sys.stderr)
        ok = False
    if branch is not None and branch < branch_min:
        print(f"FAIL: {label} branch coverage {branch:.1f} < {branch_min}", file=sys.stderr)
        ok = False


modules = sorted(g for g in groups if g != ".")
for name in modules:
    check(name, groups[name], has_sources(root / name))
if "." in groups and modules:
    check("include|src", groups["."], has_sources(root))
any_sources = any(has_sources(f) for f in [root, *root.glob("modules/*")])
check("total", files, any_sources)
sys.exit(0 if ok else 1)
PY
