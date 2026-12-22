#!/usr/bin/env bash
# The files that clang-tidy and cppcheck check in cpp-quality.yml, so that
# both tools see the same ones (CPP-LINT-005, CPPD-TOOLS-001-T9).
#
# Usage, in the project root:
#   bash lint-units.sh list             *.cpp, *.hpp and *.h under include/ and src/
#   bash lint-units.sh templates        *.tpp under include/ and src/
#   bash lint-units.sh check-templates  fail when clang-tidy would not report on a *.tpp
#
# A *.tpp is a template body that a header includes, so it does not compile on
# its own. clang-tidy checks it only through that header, and only when the
# HeaderFilterRegex of .clang-tidy matches its path. cppcheck reads it directly.
# check-templates needs clang-tidy on PATH, and reads the effective
# configuration of each *.tpp with --dump-config.
set -euo pipefail

dirs=()
[[ -d include ]] && dirs+=(include)
[[ -d src ]] && dirs+=(src)

find_named() {
	if [[ ${#dirs[@]} -gt 0 ]]; then
		find "${dirs[@]}" -type f \( "$@" \) | LC_ALL=C sort
	fi
}

# The value of HeaderFilterRegex in a --dump-config document, without the YAML quotes.
header_filter() {
	local line value
	line="$(grep -m1 '^HeaderFilterRegex:' || true)"
	value="${line#HeaderFilterRegex:}"
	value="${value#"${value%%[![:space:]]*}"}"
	case "${value}" in
	\'*\')
		value="${value:1:${#value}-2}"
		value="${value//\'\'/\'}"
		;;
	\"*\") value="${value:1:${#value}-2}" ;;
	esac
	printf '%s' "${value}"
}

check_templates() {
	local tpp regex status=0
	while IFS= read -r tpp; do
		# --dump-config warns on stderr that a *.tpp has no compile command; the
		# printed configuration is still complete. A failed run leaves the regex
		# empty, which fails below.
		regex="$(clang-tidy --dump-config "${tpp}" 2>/dev/null | header_filter)"
		if [[ -z "${regex}" ]] || ! grep -Eq -- "${regex}" <<<"${PWD}/${tpp}"; then
			echo "::error file=${tpp}::CPP-LINT-005: clang-tidy checks ${tpp} only through the header that includes it, and HeaderFilterRegex '${regex}' does not match it. Add tpp to the regex in .clang-tidy, for example '\\.(hpp|tpp)\$'."
			status=1
		fi
	done < <(find_named -name '*.tpp')
	return "${status}"
}

case "${1:-}" in
list) find_named -name '*.cpp' -o -name '*.hpp' -o -name '*.h' ;;
templates) find_named -name '*.tpp' ;;
check-templates) check_templates ;;
*)
	echo "usage: bash lint-units.sh list|templates|check-templates" >&2
	exit 2
	;;
esac
