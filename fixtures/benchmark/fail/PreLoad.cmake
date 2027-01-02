# Loaded before the vcpkg toolchain. The ci-cpp image exports
# VCPKG_DEFAULT_TRIPLET (x64-linux-libcxx) and prepare-vcpkg.sh writes the
# workflow triplet into it. vcpkg.cmake does not read that variable, so a
# manifest install would pick x64-linux and link libstdc++ into a libc++
# build (CPP-BUILD-038).
if(NOT DEFINED VCPKG_TARGET_TRIPLET AND DEFINED ENV{VCPKG_DEFAULT_TRIPLET} AND NOT "$ENV{VCPKG_DEFAULT_TRIPLET}" STREQUAL "")
  set(VCPKG_TARGET_TRIPLET "$ENV{VCPKG_DEFAULT_TRIPLET}" CACHE STRING "Vcpkg target triplet" FORCE)
endif()
