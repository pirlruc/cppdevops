#!/bin/sh
# Fail if vendored C++ thresholds drift from the pinned guardrails submodule.
# POSIX sh: common-threshold-drift.yml runs this script with sh.
set -eu
ROOT="$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)"
VENDED="${ROOT}/scripts/cpp.profile.thresholds.yml"
UPSTREAM="${ROOT}/docs/guardrails/cpp/profile.thresholds.yml"
if [ ! -f "${VENDED}" ]; then
	echo "error: missing ${VENDED}" >&2
	exit 1
fi
if [ ! -f "${UPSTREAM}" ]; then
	echo "error: guardrails submodule missing at ${UPSTREAM} (CI-022 / CI-035)" >&2
	exit 1
fi
work="$(mktemp -d)"
trap 'rm -rf "${work}"' EXIT
# Every line counts, list items included. Comments and blank lines do not.
extract() {
	sed -e 's/^#.*//' -e 's/[[:space:]]#.*//' -e 's/[[:space:]]*$//' -e '/^$/d' "$1"
}
extract "${UPSTREAM}" >"${work}/upstream"
extract "${VENDED}" >"${work}/vendored"
if ! diff -u "${work}/upstream" "${work}/vendored" >&2; then
	echo "error: scripts/cpp.profile.thresholds.yml drifted from docs/guardrails/cpp/profile.thresholds.yml" >&2
	exit 1
fi
echo "Thresholds in sync with docs/guardrails/cpp/profile.thresholds.yml"
