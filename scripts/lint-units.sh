#!/usr/bin/env bash
# The folders and files that the static checks of cpp-quality.yml read, so
# that every tool sees the same ones (CPP-LINT-005, CPPD-TOOLS-001-T9).
#
# Usage, in the project root:
#   bash lint-units.sh dirs             the source folders, one per line
#   bash lint-units.sh list             *.cpp, *.hpp and *.h in those folders
#   bash lint-units.sh templates        *.tpp in those folders
#   bash lint-units.sh check-templates  fail when clang-tidy would not report on a *.tpp
#
# The folders are include/ and src/, and include/ and src/ of each modules/*/
# (CPPD-MODLINT-001). find does not follow a symbolic link, so an include/
# whose entries link into modules/ does not list a file twice. dirs and list
# fail when they find nothing (CI-035): a C++ library with no source is
# misconfigured, not clean.
#
# A *.tpp is a template body that a header includes, so it does not compile on
# its own. clang-tidy checks it only through that header, and only when the
# HeaderFilterRegex of .clang-tidy matches its path. cppcheck reads it directly.
# check-templates needs clang-tidy on PATH, and reads the effective
# configuration of each *.tpp with --dump-config.
set -euo pipefail

dirs=()
shopt -s nullglob
for dir in include src modules/*/include modules/*/src; do
	if [[ -d "${dir}" && ! -L "${dir}" ]]; then
		dirs+=("${dir}")
	fi
done
shopt -u nullglob

nothing_found() {
	echo "::error::CI-035: no $1 under include/, src/ or modules/*/include and modules/*/src, so nothing would be checked." >&2
	exit 1
}

list_dirs() {
	if [[ ${#dirs[@]} -eq 0 ]]; then
		nothing_found "source folder"
	fi
	printf '%s\n' "${dirs[@]}"
}

list_units() {
	local units
	units="$(find_named -name '*.cpp' -o -name '*.hpp' -o -name '*.h')"
	if [[ -z "${units}" ]]; then
		nothing_found "*.cpp, *.hpp or *.h"
	fi
	printf '%s\n' "${units}"
}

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
dirs) list_dirs ;;
list) list_units ;;
templates) find_named -name '*.tpp' ;;
check-templates) check_templates ;;
*)
	echo "usage: bash lint-units.sh dirs|list|templates|check-templates" >&2
	exit 2
	;;
esac
