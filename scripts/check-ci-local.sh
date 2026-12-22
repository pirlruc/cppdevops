#!/bin/sh
# Local CI (CI-008). Runs the gates of cppdevops-ci.yml on this machine before a
# push. run-ops-local.sh runs the commondevops jobs with the version that the
# workflow pins, and names each job that only GitHub can run.
#
# Usage: sh scripts/check-ci-local.sh
set -eu
cd "$(dirname "$0")/.."

echo "==> agent instructions"
uv run --no-project --python 3.13 --with pyyaml==6.0.3 python \
	.github/scaffold/scripts/render-agent-instructions.py --check --budget
echo "==> one commondevops pin (CI-034)"
if [ "$(grep -rhoE 'pirlruc/commondevops/[^@]+@[0-9a-f]{40}' .github/workflows | sed 's/.*@//' | sort -u | wc -l)" -ne 1 ]; then
	echo "error: the workflows pin more than one commondevops version" >&2
	exit 1
fi
echo "==> submodule pins (SC-DEP-004)"
sh scripts/check-submodule-pins.sh
echo "==> vendored thresholds"
bash scripts/check-threshold-drift.sh

# threshold-drift ran above; the local runner has no token for the private
# guardrails.
sh scripts/run-ops-local.sh .github/workflows/cppdevops-ci.yml --skip threshold-drift
