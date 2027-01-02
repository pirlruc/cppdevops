#!/bin/sh
# Run each fixtures/<tool> pass and fail case inside a ci-cpp image.
#
# Usage: sh scripts/check-fixtures.sh --image IMAGE [tool...]
#   tool: tsan include-cleaner lint-units lint-modules header-only rapidcheck abi coverage
#         doc-coverage benchmark (default: all ten)
#
# A pass case must exit 0. A fail case must fail for its one known
# reason: the check exits non-zero and prints that tool's finding. A
# configure or build error, or a fail case that fails for another
# reason, counts as a wrong result. Exit 0 only when every case is right.
#
# Each case runs in its own container as uid 1000 with the repository at
# /work. The image is never pulled. rapidcheck and benchmark need vcpkg: the binary
# cache and downloads live in a host directory (CPPDEVOPS_VCPKG_CACHE,
# default ${HOME}/.cache/cppdevops-vcpkg) so the Docker disk stays small.
#
# Build output goes under fixtures/**/build*/, which .gitignore covers.
set -eu

ALL_TOOLS="tsan include-cleaner lint-units lint-modules header-only rapidcheck abi coverage doc-coverage benchmark"
CLANG_DOC_FLAGS="-Wdocumentation -Wdocumentation-unknown-command -Werror=documentation -Werror=documentation-unknown-command"

usage() {
	echo "usage: sh scripts/check-fixtures.sh --image IMAGE [tool...]" >&2
	echo "tools: ${ALL_TOOLS}" >&2
	exit 2
}

# ---------------------------------------------------------------------
# In-container side. Exit 0: the check passed. Exit 1: the check failed
# with the expected finding. Exit 2: anything else.
# ---------------------------------------------------------------------

LOG=""

result() {
	echo "fixture-result: $*"
}

# Run a setup step. A failure is never the expected finding.
step() {
	echo "+ $*" >>"${LOG}"
	if ! "$@" >>"${LOG}" 2>&1; then
		tail -n 40 "${LOG}"
		result "setup step failed: $1"
		exit 2
	fi
}

# Run the checked command. Sets MEASURED to its exit code.
measure() {
	echo "+ $*" >>"${LOG}"
	MEASURED=0
	"$@" >>"${LOG}" 2>&1 || MEASURED=$?
}

# Map MEASURED to 0, 1 or 2. $1 is the text a real finding prints.
verdict() {
	if [ "${MEASURED}" -eq 0 ]; then
		result "check exit 0"
		exit 0
	fi
	if grep -qF -- "$1" "${LOG}"; then
		result "check exit ${MEASURED}, found '$1'"
		exit 1
	fi
	tail -n 40 "${LOG}"
	result "check exit ${MEASURED} without '$1'"
	exit 2
}

fresh_build_dir() {
	rm -rf "$1"
	mkdir -p "$1"
	LOG="$1/check.log"
	: >"${LOG}"
}

# CPP-DYN-004: the fixture's ci-tsan preset (clang, libc++, Debug,
# -fsanitize=thread), halting on the first report.
case_tsan() {
	cd "/work/fixtures/tsan/$1"
	fresh_build_dir build-tsan
	step sh /work/scripts/cmake-ci.sh --preset ci-tsan \
		-DPIRLRUC_WITH_TESTS=ON \
		-DFX_BUILD_TESTS=ON
	step cmake --build build-tsan -j
	measure env TSAN_OPTIONS=halt_on_error=1 \
		ctest --test-dir build-tsan --output-on-failure --no-tests=error
	verdict "WARNING: ThreadSanitizer: data race"
}

# The blocking cpp-quality.yml steps, which both cases must pass.
quality_gates() {
	# The same lists as cpp-quality.yml (CPPD-TOOLS-001-T9, CPPD-MODLINT-001).
	step bash -c 'bash /work/scripts/lint-units.sh list >build/units'
	step bash -c 'bash /work/scripts/lint-units.sh dirs >build/dirs'
	cp build/units build/cppcheck-units
	bash /work/scripts/lint-units.sh templates >>build/cppcheck-units
	grep -E '\.(cpp|hpp)$' build/units >build/cpplint-units || true
	step xargs -a build/units -d '\n' clang-format --dry-run --Werror
	filter="-build/include_subdir,-build/namespaces,-runtime/references,-legal/copyright,-build/header_guard,-build/include_order,-build/c++17,-whitespace/comments,-whitespace/indent_namespace"
	length=120
	if [ -f .cpplint ]; then
		line="$(grep -m1 '^filter=' .cpplint || true)"
		if [ -n "${line}" ]; then
			filter="${line#filter=},${filter}"
		fi
		line="$(grep -m1 '^linelength=' .cpplint || true)"
		if [ -n "${line}" ]; then
			length="${line#linelength=}"
		fi
	fi
	step xargs -a build/cpplint-units -d '\n' cpplint "--linelength=${length}" "--filter=${filter}"
	step xargs -a build/units -d '\n' clang-tidy -p build
	step xargs -a build/cppcheck-units -d '\n' cppcheck --enable=warning,style,performance,portability \
		--error-exitcode=1 --inline-suppr --std=c++20
	ccn="$(bash /work/scripts/read-thresholds.sh max_cyclomatic_complexity)"
	# One run per folder: the limit applies to each function, so this is the
	# same check as one run over all folders.
	while IFS= read -r dir; do
		step lizard "${dir}" -l cpp -C "${ccn}" -w
	done <build/dirs
	step bash /work/scripts/run-metrixpp.sh .
}

# CPP-LINT-005: the cpp-quality.yml configure and clang-tidy run, plus
# misc-include-cleaner on the command line.
case_include_cleaner() {
	cd "/work/fixtures/include-cleaner/$1"
	fresh_build_dir build
	step sh /work/scripts/cmake-ci.sh --preset ci-linux \
		-DPIRLRUC_WITH_TESTS=OFF \
		-DFX_BUILD_TESTS=OFF \
		-DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
		"-DCMAKE_CXX_FLAGS=-stdlib=libc++ ${CLANG_DOC_FLAGS}"
	step cmake --build build -j
	quality_gates
	measure find include src -type f \( -name '*.cpp' -o -name '*.hpp' \) \
		-exec clang-tidy -p build \
		--checks=misc-include-cleaner \
		--warnings-as-errors=misc-include-cleaner {} +
	verdict "not used directly [misc-include-cleaner"
}

# CPP-LINT-002: clang-tidy reports on a *.tpp only through the header that
# includes it, so the header filter of .clang-tidy must match its path.
case_lint_units() {
	cd "/work/fixtures/lint-units/$1"
	fresh_build_dir build
	step sh /work/scripts/cmake-ci.sh --preset ci-linux \
		-DPIRLRUC_WITH_TESTS=OFF \
		-DFX_BUILD_TESTS=OFF \
		-DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
		"-DCMAKE_CXX_FLAGS=-stdlib=libc++ ${CLANG_DOC_FLAGS}"
	step cmake --build build -j
	quality_gates
	measure bash /work/scripts/lint-units.sh check-templates
	verdict "does not match it"
}

# CPPD-MODLINT-001: a library whose sources are in modules/*/include and
# modules/*/src. pass runs every quality gate on that layout; both measure
# clang-tidy over the list that cpp-quality.yml reads.
case_lint_modules() {
	cd "/work/fixtures/lint-modules/$1"
	fresh_build_dir build
	step sh /work/scripts/cmake-ci.sh --preset ci-linux \
		-DPIRLRUC_WITH_TESTS=OFF \
		-DFX_BUILD_TESTS=OFF \
		-DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
		"-DCMAKE_CXX_FLAGS=-stdlib=libc++ ${CLANG_DOC_FLAGS}"
	step cmake --build build -j
	if [ "$1" = pass ]; then
		quality_gates
	fi
	step bash -c 'bash /work/scripts/lint-units.sh list >build/units'
	measure xargs -a build/units -d '\n' clang-tidy -p build
	verdict "magic-numbers"
}

# CPPD-HDRTIDY-001: a header-only library has no compile command, so
# header-tidy.sh checks its headers through generated translation units. pass
# also shows that a library with no header fails (CI-035) instead of passing.
case_header_only() {
	cd "/work/fixtures/header-only/$1"
	fresh_build_dir build
	step sh /work/scripts/cmake-ci.sh --preset ci-linux \
		-DPIRLRUC_WITH_TESTS=OFF \
		-DFX_BUILD_TESTS=OFF \
		-DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
		"-DCMAKE_CXX_FLAGS=-stdlib=libc++ ${CLANG_DOC_FLAGS}"
	step cmake --build build -j
	if [ "$1" = pass ]; then
		mkdir -p build/empty/include
		measure sh -c 'cd build/empty && bash /work/scripts/header-tidy.sh build'
		if [ "${MEASURED}" -eq 0 ] || ! grep -qF "CI-035" "${LOG}"; then
			tail -n 40 "${LOG}"
			result "header-tidy.sh on a library with no header did not fail with CI-035"
			exit 2
		fi
		: >"${LOG}"
	fi
	measure bash /work/scripts/header-tidy.sh build
	verdict "magic-numbers"
}

# CPP-TEST-009 and CPP-TEST-008: the cpp-tests.yml configure with vcpkg,
# then the ctest label property. The fixed seed comes from the test's
# ENVIRONMENT property.
case_rapidcheck() {
	cd "/work/fixtures/rapidcheck/$1"
	fresh_build_dir build
	mkdir -p /vcpkg-cache/downloads
	step env USE_VCPKG=true VCPKG_DOWNLOADS=/vcpkg-cache/downloads \
		sh /work/scripts/cmake-ci.sh --preset ci-linux \
		-DPIRLRUC_WITH_TESTS=ON \
		-DFX_BUILD_TESTS=ON \
		-DPIRLRUC_WITH_COVERAGE=ON \
		"-DCMAKE_CXX_FLAGS=-stdlib=libc++ --coverage ${CLANG_DOC_FLAGS}"
	step cmake --build build -j
	# The cpp-tests check: the label exists and each test is seeded.
	step python3 /work/scripts/check-property-tests.py build property
	measure ctest --test-dir build -L '^property$' --no-tests=error --output-on-failure -V
	if ! grep -qF "Using configuration: seed=20261222" "${LOG}"; then
		tail -n 40 "${LOG}"
		result "property test ran without the fixed seed"
		exit 2
	fi
	verdict "Falsifiable"
}

abi_install() {
	src="/work/fixtures/abi/$1"
	rm -rf "${src}/build-abi"
	step sh /work/scripts/cmake-ci.sh -S "${src}" -B "${src}/build-abi" -G Ninja \
		-DCMAKE_CXX_COMPILER=clang++ \
		-DCMAKE_BUILD_TYPE=Debug \
		-DBUILD_SHARED_LIBS=ON \
		-DPIRLRUC_WITH_TESTS=OFF \
		-DFX_BUILD_TESTS=OFF \
		-DCMAKE_INSTALL_LIBDIR=lib \
		"-DCMAKE_CXX_FLAGS=-stdlib=libc++ -g -O0"
	step cmake --build "${src}/build-abi" -j
	step cmake --install "${src}/build-abi" --prefix "${src}/build-abi/prefix"
}

# CPP-API-011: scripts/run-abidiff.sh on the base install and the case
# install. No --library, so the single-library glob is exercised too.
case_abi() {
	mkdir -p "/work/fixtures/abi/build-check"
	LOG="/work/fixtures/abi/build-check/$1.log"
	: >"${LOG}"
	abi_install base
	abi_install "$1"
	old=/work/fixtures/abi/base/build-abi/prefix
	new="/work/fixtures/abi/$1/build-abi/prefix"
	measure sh /work/scripts/run-abidiff.sh --old "${old}" --new "${new}"
	if [ "${MEASURED}" -eq 2 ]; then
		tail -n 40 "${LOG}"
		result "run-abidiff exit 2: tool or input error"
		exit 2
	fi
	verdict "abi-result: ABI break"
}

# CPP-TEST-003: check-coverage.sh on a two-module library. The copy sits
# under a path with "+", which a filter built from the path cannot match.
case_coverage() {
	lib="/tmp/c++-lib"
	rm -rf "${lib}"
	mkdir -p "${lib}"
	cp -R "/work/fixtures/coverage/$1/modules" "/work/fixtures/coverage/$1/test" "${lib}/"
	mkdir -p "${lib}/build"
	LOG="${lib}/build/check.log"
	: >"${LOG}"
	cd "${lib}/build"
	for src in ../modules/a/src/a.cpp ../modules/b/src/b.cpp ../test/main.cpp; do
		step clang++ --coverage -O0 -c "${lib}/${src#../}"
	done
	step clang++ --coverage a.o b.o main.o -o fx
	step ./fx
	measure bash /work/scripts/check-coverage.sh "${lib}"
	cat "${LOG}"
	if [ "${MEASURED}" -eq 0 ] && ! grep -qF "coverage modules/b " "${LOG}"; then
		result "check-coverage.sh passed without measuring module b"
		exit 2
	fi
	verdict "FAIL: modules/b "
}

# CPP-DOC-001: check-doc-coverage.sh on a library with headers in include/
# and in a modules/*/include that no include/ entry links to. Both cases
# forward-declare the classes and reopen the namespace without a comment
# before the documented definitions. fail leaves the Gadget definition
# undocumented, and only Gadget may be reported.
case_doc_coverage() {
	cd "/work/fixtures/doc-coverage/$1"
	fresh_build_dir build
	measure bash /work/scripts/check-doc-coverage.sh .
	cat "${LOG}"
	if grep -qE '^undocumented: fx(::Widget)?( |$)' "${LOG}"; then
		result "check-doc-coverage.sh counted a documented declaration as undocumented"
		exit 2
	fi
	verdict "undocumented: fx::Gadget "
}

# The Release build of the cpp-tests.yml "Build the benchmarks" step.
bench_build() {
	cd "/work/fixtures/benchmark/$1"
	rm -rf build-bench
	mkdir -p /vcpkg-cache/downloads
	step env USE_VCPKG=true VCPKG_DOWNLOADS=/vcpkg-cache/downloads \
		sh /work/scripts/cmake-ci.sh --preset ci-linux -B build-bench \
		-DCMAKE_BUILD_TYPE=Release \
		-DPIRLRUC_WITH_TESTS=OFF \
		-DPIRLRUC_WITH_BENCHMARKS=ON \
		"-DCMAKE_CXX_FLAGS=-stdlib=libc++" \
		-DFX_BUILD_BENCHMARKS=ON
	step cmake --build build-bench -j
}

# CPP-PERF-004: the cpp-tests.yml benchmark steps. The record is a run of
# pass in the same container, so its num_cpus is the runner's, as the check
# requires. pass compares a second run of that build with it; fail blurs four
# times per iteration. The benchmark reports a modeled time per pass (manual
# time), so the medians are exact: 2^-15 s for pass, four times that for fail.
case_benchmark() {
	checks=/work/fixtures/benchmark/build-check
	mkdir -p "${checks}"
	LOG="${checks}/$1.log"
	: >"${LOG}"
	record="${checks}/record-$1.json"
	bench_build pass
	step build-bench/fx_blur_bench --benchmark_repetitions=10 \
		--benchmark_report_aggregates_only=true \
		"--benchmark_out=${record}" --benchmark_out_format=json
	# A record that is not the modeled time means the clock came back, and
	# with it the noise that the fixture must not depend on.
	step python3 -c 'import json, sys
medians = [b["real_time"] for b in json.load(open(sys.argv[1]))["benchmarks"]
           if b.get("aggregate_name") == "median"]
sys.exit(medians != [1e9 / 32768])' "${record}"
	if [ "$1" = fail ]; then
		bench_build fail
	fi
	cd "/work/fixtures/benchmark/$1"
	measure python3 /work/scripts/bench-compare.py \
		--record "${record}" \
		--profile docs/guardrails/cpp/profile.thresholds.yml \
		--repetitions 10 \
		--metric real_time \
		--write-record "${checks}/record-of-run-$1.json" \
		--run build-bench/fx_blur_bench
	grep -E '^(tolerance|benchmark)' "${LOG}"
	verdict "CPP-PERF-004: BM_BoxBlur/manual_time moved"
}

in_container() {
	tool="$1"
	kase="$2"
	case "${tool}" in
	tsan) case_tsan "${kase}" ;;
	include-cleaner) case_include_cleaner "${kase}" ;;
	lint-units) case_lint_units "${kase}" ;;
	lint-modules) case_lint_modules "${kase}" ;;
	header-only) case_header_only "${kase}" ;;
	rapidcheck) case_rapidcheck "${kase}" ;;
	abi) case_abi "${kase}" ;;
	coverage) case_coverage "${kase}" ;;
	doc-coverage) case_doc_coverage "${kase}" ;;
	benchmark) case_benchmark "${kase}" ;;
	*)
		result "unknown tool ${tool}"
		exit 2
		;;
	esac
}

if [ "${1:-}" = "--in-container" ]; then
	[ $# -eq 3 ] || usage
	in_container "$2" "$3"
fi

# ---------------------------------------------------------------------
# Host side.
# ---------------------------------------------------------------------

image=""
tools=""
while [ $# -gt 0 ]; do
	case "$1" in
	--image)
		[ $# -ge 2 ] || usage
		image="$2"
		shift 2
		;;
	-h | --help) usage ;;
	tsan | include-cleaner | lint-units | lint-modules | header-only | rapidcheck | abi | coverage | doc-coverage | benchmark)
		tools="${tools} $1"
		shift
		;;
	*)
		echo "unknown argument: $1" >&2
		usage
		;;
	esac
done
[ -n "${image}" ] || usage
[ -n "${tools}" ] || tools="${ALL_TOOLS}"

if ! docker image inspect "${image}" >/dev/null 2>&1; then
	echo "image ${image} is not present locally; this script never pulls" >&2
	exit 2
fi

root="$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd -P)"
cache="${CPPDEVOPS_VCPKG_CACHE:-${HOME}/.cache/cppdevops-vcpkg}"
logs="${root}/fixtures/build-check"
mkdir -p "${logs}"

# Remove the running case container if the script stops early.
container=""
trap 'if [ -n "${container}" ]; then docker rm -f "${container}" >/dev/null 2>&1 || true; fi' EXIT
trap 'exit 130' INT TERM

# The image runs as uid 1000. A checkout that another uid owns, such as a
# CI runner's, would refuse the case's build directories, so open what
# this uid owns to it. Files a case wrote already belong to uid 1000 and
# this uid may not change them. A local checkout as uid 1000 is left alone.
open_to_cases() {
	if [ "$(id -u)" -ne 1000 ]; then
		find "$1" -user "$(id -u)" -exec chmod a+rwX {} +
	fi
}
for tool in ${tools}; do
	open_to_cases "${root}/fixtures/${tool}"
done

status=0
for tool in ${tools}; do
	for kase in pass fail; do
		container="fx-check-$$-${tool}-${kase}"
		log="${logs}/${tool}-${kase}.log"
		set -- docker run --rm --pull never --name "${container}" --network host \
			--user 1000:1000 -v "${root}:/work" -w /work
		if [ "${tool}" = "rapidcheck" ] || [ "${tool}" = "benchmark" ]; then
			mkdir -p "${cache}"
			# The same uid 1000 writes the binary cache and the downloads.
			open_to_cases "${cache}"
			set -- "$@" -v "${cache}:/vcpkg-cache"
		fi
		set -- "$@" "${image}" sh /work/scripts/check-fixtures.sh --in-container "${tool}" "${kase}"
		rc=0
		"$@" >"${log}" 2>&1 || rc=$?
		container=""
		want=0
		[ "${kase}" = "fail" ] && want=1
		reason="$(grep '^fixture-result: ' "${log}" | tail -n 1 | sed 's/^fixture-result: //')"
		# A case without its result line stopped before the check ran, so
		# its exit code says nothing about the tool, even when it matches.
		if [ "${rc}" -eq "${want}" ] && [ -n "${reason}" ]; then
			verdict_word="ok"
		else
			verdict_word="WRONG"
			status=1
			[ -n "${reason}" ] || reason="no result line"
			reason="${reason}; log ${log}"
			tail -n 40 "${log}" | sed 's/^/    /'
		fi
		printf '%-5s %-22s expect %-4s exit %s: %s\n' \
			"${verdict_word}" "${tool}/${kase}" "${kase}" "${rc}" "${reason}"
	done
done
exit "${status}"
