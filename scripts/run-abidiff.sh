#!/bin/sh
# CPP-API-011: compare the ABI of two installed prefixes with abidiff.
#
# Usage: sh scripts/run-abidiff.sh --old PREFIX --new PREFIX
#                                  [--library NAME] [--report FILE]
#
# Each prefix is a cmake install with include/ and lib/. Without
# --library, exactly one lib/lib*.so must exist in each prefix.
# A changed or removed symbol or type fails; added symbols pass
# (--no-added-syms). Both SONAMEs are printed for information.
#
# Exit 0: no ABI change. Exit 1: ABI break. Exit 2: usage, input or
# tool error. Exactly one "abi-result:" line is printed.
set -eu

old=""
new=""
library=""
report=""

fail() {
	echo "abi-result: $1"
	exit 2
}

while [ $# -gt 0 ]; do
	case "$1" in
	--old | --new | --library | --report)
		[ $# -ge 2 ] || fail "$1 needs a value"
		case "$1" in
		--old) old="$2" ;;
		--new) new="$2" ;;
		--library) library="$2" ;;
		--report) report="$2" ;;
		esac
		shift 2
		;;
	*) fail "unknown argument: $1" ;;
	esac
done

if [ -z "${old}" ] || [ -z "${new}" ]; then
	fail "--old and --new are required"
fi
for prefix in "${old}" "${new}"; do
	[ -d "${prefix}" ] || fail "install prefix ${prefix} is not a directory"
	# --drop-private-types without headers would pass without comparing.
	if [ ! -d "${prefix}/include" ] || [ -z "$(ls -A "${prefix}/include")" ]; then
		fail "${prefix}/include is missing or empty; the public headers must be installed"
	fi
done

# Print the one library file name under $1/lib.
resolve_library() {
	if [ -n "${library}" ]; then
		[ -e "$1/lib/${library}" ] || {
			echo "${library} is not in $1/lib; check abi_library" >&2
			return 1
		}
		echo "${library}"
		return 0
	fi
	found=""
	count=0
	for path in "$1"/lib/lib*.so; do
		[ -e "${path}" ] || continue
		found="${path##*/}"
		count=$((count + 1))
	done
	if [ "${count}" -ne 1 ]; then
		echo "found ${count} lib/lib*.so in $1, expected 1. CPP-API-011 applies to shared libraries; set abi_library to choose one" >&2
		return 1
	fi
	echo "${found}"
}

old_lib="$(resolve_library "${old}")" || fail "cannot resolve the library in ${old}"
new_lib="$(resolve_library "${new}")" || fail "cannot resolve the library in ${new}"

soname_of() {
	readelf -d "$1" 2>/dev/null | sed -n 's/.*(SONAME).*\[\(.*\)\]/\1/p' | head -n 1
}

old_soname="$(soname_of "${old}/lib/${old_lib}")"
new_soname="$(soname_of "${new}/lib/${new_lib}")"
[ -n "${old_soname}" ] || fail "${old}/lib/${old_lib} has no SONAME (CPP-BUILD-035)"
[ -n "${new_soname}" ] || fail "${new}/lib/${new_lib} has no SONAME (CPP-BUILD-035)"

[ -n "${report}" ] || report="$(mktemp)"
{
	echo "old SONAME: ${old_soname}"
	echo "new SONAME: ${new_soname}"
} >"${report}"
rc=0
abidiff --no-added-syms --drop-private-types --fail-no-debug-info \
	--headers-dir1 "${old}/include" --headers-dir2 "${new}/include" \
	"${old}/lib/${old_lib}" "${new}/lib/${new_lib}" >>"${report}" 2>&1 || rc=$?
cat "${report}"

# abidiff exit bits: 1 error, 2 usage, 4 ABI change, 8 incompatible.
if [ "${rc}" -eq 0 ]; then
	echo "abi-result: no ABI change"
	exit 0
fi
if [ $((rc & 3)) -ne 0 ]; then
	echo "abi-result: abidiff error (exit ${rc})"
	exit 2
fi
if [ $((rc & 4)) -ne 0 ]; then
	echo "abi-result: ABI break"
	exit 1
fi
echo "abi-result: abidiff error (exit ${rc})"
exit 2
