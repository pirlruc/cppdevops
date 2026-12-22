#!/bin/sh
# Cases of scripts/gate-aggregate.sh (CI-035): a skipped step passes, while a
# failed or cancelled step fails the gate unless ADVISORY=true. Runs in the
# token-free pins job and in check-ci-local.sh.
#
# Usage: sh scripts/check-gate-aggregate.sh
set -eu
cd "$(dirname "$0")/.."

wrong=0
check() {
	want="$1"
	advisory="$2"
	shift 2
	if ADVISORY="${advisory}" bash scripts/gate-aggregate.sh "$@" >/dev/null 2>&1; then
		got=0
	else
		got=1
	fi
	if [ "${got}" -eq "${want}" ]; then
		echo "ok    exit ${got}: ADVISORY=${advisory} $*"
	else
		echo "WRONG exit ${got}, expected ${want}: ADVISORY=${advisory} $*" >&2
		wrong=1
	fi
}

check 0 false a=success b=success
check 0 false a=success b=skipped
check 1 false a=success b=failure
check 1 false a=success b=cancelled
check 0 true a=failure b=cancelled
check 1 false a
exit "${wrong}"
