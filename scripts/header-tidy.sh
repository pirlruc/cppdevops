#!/usr/bin/env bash
# Run clang-tidy on the public headers of a library that has no translation
# unit of its own (CPPD-HDRTIDY-001, CPP-LINT-002).
#
# Usage, in the library root, after the "Configure compile_commands" step:
#   bash header-tidy.sh <build-dir> [clang-tidy argument...]
#
# A header-only library has an INTERFACE target, and an INTERFACE target
# writes no compile command. This script writes one translation unit per
# header (*.hpp and *.h under each folder of lint-units.sh dirs) that only
# includes it, builds a small CMake project that links every INTERFACE target
# of the library (found under the library root, or the ones named in
# HDRTIDY_TARGETS, separated by spaces), and runs clang-tidy over those
# translation units with the compiler, flags, standard, toolchain and prefix
# path of <build-dir>/CMakeCache.txt. The units sit between NOLINTBEGIN and
# NOLINTEND, so only the header is reported. A *.tpp is checked through the
# header that includes it. There is no exit 0 without a clang-tidy run on at
# least one unit (CI-035).
set -euo pipefail

if [[ $# -lt 1 ]]; then
	echo "usage: bash header-tidy.sh <build-dir> [clang-tidy argument...]" >&2
	exit 2
fi

here="$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
root="$(pwd -P)"
mkdir -p "$1"
B="$(CDPATH='' cd -- "$1" && pwd -P)"
shift

mapfile -t dirs < <(bash "${here}/lint-units.sh" dirs)

work="${B}/_hdrtidy"
rm -rf "${work}"
mkdir -p "${work}/tu"
: >"${work}/units"

n=0
for dir in "${dirs[@]}"; do
	while IFS= read -r header; do
		n=$((n + 1))
		printf '// NOLINTBEGIN\n#include <%s>\n// NOLINTEND\n' "${header#"${dir}"/}" >"${work}/tu/${n}.cpp"
		printf '%s\n' "${work}/tu/${n}.cpp" >>"${work}/units"
	done < <(find "${dir}" -type f \( -name '*.hpp' -o -name '*.h' \) | LC_ALL=C sort)
done

if [[ "${n}" -eq 0 ]]; then
	echo "::error::CI-035: no *.hpp or *.h under the include folders, so clang-tidy has no header to check." >&2
	exit 1
fi
if [[ "${n}" -gt 400 ]]; then
	echo "error: clang-tidy would truncate ${n} TUs to 400 (CI-035)" >&2
	exit 1
fi

cat >"${work}/CMakeLists.txt" <<CMAKE
cmake_minimum_required(VERSION 3.25)
project(hdrtidy LANGUAGES CXX)

set(PIRLRUC_WITH_TESTS OFF CACHE BOOL "" FORCE)
set(HDRTIDY_ROOT "${root}")
add_subdirectory("\${HDRTIDY_ROOT}" lib EXCLUDE_FROM_ALL)

# The INTERFACE targets with an include folder under the library root.
function(hdrtidy_collect dir)
  get_property(targets DIRECTORY "\${dir}" PROPERTY BUILDSYSTEM_TARGETS)
  get_property(imported DIRECTORY "\${dir}" PROPERTY IMPORTED_TARGETS)
  foreach(t IN LISTS targets imported)
    get_target_property(type "\${t}" TYPE)
    if(NOT type STREQUAL "INTERFACE_LIBRARY")
      continue()
    endif()
    get_target_property(incs "\${t}" INTERFACE_INCLUDE_DIRECTORIES)
    foreach(inc IN LISTS incs)
      string(REGEX REPLACE "^[$]<BUILD_INTERFACE:(.*)>\$" "\\\\1" inc "\${inc}")
      string(FIND "\${inc}/" "\${HDRTIDY_ROOT}/" at)
      if(at EQUAL 0)
        set_property(GLOBAL APPEND PROPERTY HDRTIDY_FOUND "\${t}")
        break()
      endif()
    endforeach()
  endforeach()
  get_property(subs DIRECTORY "\${dir}" PROPERTY SUBDIRECTORIES)
  foreach(s IN LISTS subs)
    hdrtidy_collect("\${s}")
  endforeach()
endfunction()

if(DEFINED ENV{HDRTIDY_TARGETS} AND NOT "\$ENV{HDRTIDY_TARGETS}" STREQUAL "")
  string(REPLACE " " ";" found "\$ENV{HDRTIDY_TARGETS}")
else()
  hdrtidy_collect("\${HDRTIDY_ROOT}")
  get_property(found GLOBAL PROPERTY HDRTIDY_FOUND)
  list(REMOVE_DUPLICATES found)
endif()
if(NOT found)
  message(FATAL_ERROR "CI-035: no INTERFACE target with an include folder under \${HDRTIDY_ROOT}; set HDRTIDY_TARGETS")
endif()
message(STATUS "hdrtidy targets: \${found}")

file(GLOB tus CONFIGURE_DEPENDS "\${CMAKE_CURRENT_SOURCE_DIR}/tu/*.cpp")
add_library(hdrtidy OBJECT \${tus})
target_link_libraries(hdrtidy PRIVATE \${found})
CMAKE

cache_value() {
	if [[ -f "${B}/CMakeCache.txt" ]]; then
		sed -n "s/^$1:[A-Z]*=//p" "${B}/CMakeCache.txt" | head -n 1
	fi
}

args=(-G Ninja -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -S "${work}" -B "${work}/b")
for var in CMAKE_CXX_COMPILER CMAKE_CXX_FLAGS CMAKE_CXX_STANDARD CMAKE_TOOLCHAIN_FILE CMAKE_PREFIX_PATH; do
	value="$(cache_value "${var}")"
	if [[ -n "${value}" ]]; then
		args+=("-D${var}=${value}")
	fi
done
if [[ ! -f "${B}/CMakeCache.txt" ]]; then
	args+=(-DCMAKE_CXX_COMPILER=clang++ "-DCMAKE_CXX_FLAGS=-stdlib=libc++")
fi
# A vcpkg manifest build resolves its ports against the library's vcpkg.json.
if [[ -f "${root}/vcpkg.json" && -n "$(cache_value CMAKE_TOOLCHAIN_FILE)" ]]; then
	args+=("-DVCPKG_MANIFEST_DIR=${root}")
	installed="$(cache_value VCPKG_INSTALLED_DIR)"
	if [[ -n "${installed}" ]]; then
		args+=("-DVCPKG_INSTALLED_DIR=${installed}")
	fi
	triplet="$(cache_value VCPKG_TARGET_TRIPLET)"
	if [[ -n "${triplet}" ]]; then
		args+=("-DVCPKG_TARGET_TRIPLET=${triplet}")
	fi
fi

sh "${here}/cmake-ci.sh" "${args[@]}"

# .clang-tidy is found by walking up from the unit; outside the library root
# it would not be found.
tidy_args=("$@")
if [[ "${work}" != "${root}"/* && -f "${root}/.clang-tidy" ]]; then
	tidy_args=("--config-file=${root}/.clang-tidy" "${tidy_args[@]}")
fi

mapfile -t units <"${work}/units"
echo "header-tidy: ${#units[@]} generated unit(s)"
clang-tidy -p "${work}/b" "${tidy_args[@]}" "${units[@]}"
