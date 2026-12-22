#!/bin/sh
# Fail closed before the TSan job trusts a green test run (CPP-DYN-004, CI-035).
#
# 1. TSAN_OPTIONS must not turn reports off or hide them (CI-067).
# 2. The compiler must build a -fsanitize=thread program, and the runtime must
#    report a known data race on this runner. A runner whose address-space
#    layout TSan cannot map, or an image without the runtime, fails here
#    instead of passing an uninstrumented test run.
#
# Usage: probe-tsan.sh   (reads TSAN_OPTIONS and CXX, default clang++)
set -eu

opts="${TSAN_OPTIONS:-}"
for bad in suppressions= report_bugs=0 exitcode=0 ignore_noninstrumented_modules=1; do
  case ":${opts}:" in
    *":${bad}"*)
      echo "::error::tsan_options contains '${bad}', which hides TSan reports (CI-067)." >&2
      exit 1
      ;;
  esac
done

cxx="${CXX:-clang++}"
work="$(mktemp -d)"
trap 'rm -rf "${work}"' EXIT

cat > "${work}/race.cpp" <<'CPP'
#include <thread>

int counter = 0;

int main() {
  std::thread first([] { for (int i = 0; i < 100000; ++i) { ++counter; } });
  std::thread second([] { for (int i = 0; i < 100000; ++i) { ++counter; } });
  first.join();
  second.join();
  return counter > 0 ? 0 : 1;
}
CPP

if ! "${cxx}" -std=c++20 -stdlib=libc++ -fsanitize=thread -g -O1 \
  -o "${work}/race" "${work}/race.cpp" -pthread; then
  echo "::error::${cxx} cannot build with -fsanitize=thread. The image lacks the TSan runtime (CPP-DYN-004)." >&2
  exit 1
fi

set +e
TSAN_OPTIONS="halt_on_error=1" "${work}/race" > "${work}/out.txt" 2>&1
rc=$?
set -e

if [ "${rc}" -eq 0 ] || ! grep -q 'ThreadSanitizer: data race' "${work}/out.txt"; then
  cat "${work}/out.txt" >&2
  echo "::error::The TSan probe did not report its known race (exit ${rc}). TSan cannot be trusted on this runner (CI-035)." >&2
  exit 1
fi
echo "TSan probe reported the known race (exit ${rc}); the runtime works."
