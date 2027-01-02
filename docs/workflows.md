# Reusable workflows

All workflows support `workflow_call` (and `workflow_dispatch` where noted).
Top-level `permissions` is the union of the job permissions (CI-025). A job
cannot request a scope the workflow omitted, or the run dies at startup with
zero jobs. Secret-using
jobs skip when `github.event.pull_request.user.login == 'dependabot[bot]'`
(CI-024). Do not compare `github.actor`. Nested script checkout uses
`actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` (v7.0.1) with
`persist-credentials: false` and `ref: scripts_ref` (CI-034). Cross-repo
callers must pass `scripts_ref` equal to the `uses:` pin.

Shared inputs:

| Input | Type | Default | Notes |
|-------|------|---------|-------|
| `library_path` | string | (required on most) | Library root relative to the caller checkout |
| `blocking` | bool | `false` | `false` → collect-then-fail stays advisory (`ADVISORY=true`); missing tools/thresholds always fail |
| `scripts_ref` | string | `""` | Commit SHA matching the `uses:` pin. Required for cross-repo callers (CI-034). |
| `container_image` | string | ci-cpp digest | quality, tests, codeql, dynamic. Debian and Alpine `ci-cpp` include vcpkg from 6.8.0. Callers still on 6.3.0 pass `ci-cpp-vcpkg`. |
| `use_vcpkg` | bool | `false` | Manifest mode plus a files binary cache. The image must set `VCPKG_ROOT`. Private ports need `checkout_token`. |
| `vcpkg_triplet` | string | `""` | Sets `VCPKG_DEFAULT_TRIPLET` when non-empty. `ci-cpp` and `ci-cpp-opencv` ship `x64-linux-libcxx`. Docs accepts the input and does not install ports. |
| `run_ios` | bool | `true` | Mobile matrix only. `false` skips the macOS iOS smoke job. |
| `checkout_token` (secret) | string | — | PAT with `contents:read` on `pirlruc/cppdevops` for quality/tests/docs/codeql/dynamic/mobile/fuzz, on `commondevops` for security/infra, and on private library repos when `use_vcpkg` clones them. |

Consumers pin `pirlruc/cppdevops/.github/workflows/<name>.yml@<sha-or-tag>`
(`CI-018`). Prefer `@<sha>` or an annotated release tag over `@main`.

Thresholds for C++ gates come from
`docs/guardrails/cpp/profile.thresholds.yml`, vendored as
`scripts/cpp.profile.thresholds.yml` for sparse-checkout CI (CPPD-WF-001).

---

## `cpp-quality.yml`

clang-format, cpplint, clang-tidy, cppcheck, lizard, Metrix++.

Every check reads the folders that `scripts/lint-units.sh dirs` prints:
`include/`, `src/`, and `include/` and `src/` of each `modules/*/`. Links are
not followed, so a modular library whose `include/` links into `modules/` is
checked once, from `modules/`. A library with no `*.cpp`, `*.hpp` or `*.h` in
those folders fails (CI-035). Metrix++ reads the `paths` of `.metrixpp.yml`
when it names any.

| Input | Default | Notes |
|-------|---------|-------|
| `library_path` | required | |
| `blocking` | `false` | |
| `include_cleaner` | `false` | Adds `misc-include-cleaner` as an error to the clang-tidy run (CPP-LINT-005). Fails closed without the check or without `compile_commands.json` |
| `abi_check` | `false` | Builds the previous release and the current checkout as shared libraries and compares them with abidiff (CPP-API-011). Fetches the full history |
| `abi_baseline_ref` | `""` | Tag or commit to compare with. Empty uses the tag before `HEAD` |
| `abi_library` | `""` | Library file name under `lib/`, for example `libfoo.so`. Empty requires exactly one `lib/lib*.so` |

`abi_check` needs a library with a previous release tag, so a first release has
no baseline: leave it off until that tag exists. A changed or removed symbol or
type fails the check, added symbols pass, and the report lists both SONAMEs. A deliberate break is released with
`abi_check` off, or with `abi_baseline_ref` pointing at the new baseline. Set
`blocking: true` with it, because the check is advisory otherwise.

Numeric gates (CCN, coverage) come from `scripts/cpp.profile.thresholds.yml`
(CI-021/022). Job runs in
`container: ghcr.io/pirlruc/ci-cpp@sha256:39bc0f3b22c7c8fc36f81b16d9e1b5bce2a45e42db9eb4ea7ed38b27ec5e8b78`
(same digest on `cpp-tests`, `cpp-docs`, `cpp-dynamic`, `cpp-codeql`,
`cpp-fuzz`, and the published rescan). The package is private, so those
jobs set `packages: read` and `container.credentials`.

---

## `cpp-tests.yml`

CMake configure/build, CTest, coverage gate (`scripts/check-coverage.sh`). The
gate applies the thresholds to each `modules/*` folder and to the whole library
(CPP-TEST-003). With `benchmark_record` set, the job also compares Google
Benchmark medians with a record (CPP-PERF-004).

| Input | Default |
|-------|---------|
| `library_path` | required |
| `cmake_preset` | `ci-linux` |
| `blocking` | `false` |
| `run_ubuntu_compile` | `false`. Deprecated: the input stays so old callers validate. The job only warns and does not compile; `ci-cpp-ubuntu` stopped at 6.3.0 |
| `property_test_label` | `""`. When set, the job fails before ctest runs unless at least one test carries this CTest label and each such test sets `RC_PARAMS` with an integer `seed=` (CPP-TEST-008, CPP-TEST-009) |
| `benchmark_record` | `""`. The Google Benchmark record, relative to `library_path`. When set, the job runs the benchmarks and compares them with it (CPP-PERF-004, below) |
| `benchmark_executables` | `""`. One executable per line, relative to `build-bench`. Required with `benchmark_record`; an empty list fails (CI-035) |
| `benchmark_option` | `""`. CMake option set `ON` for the benchmark build, beside `PIRLRUC_WITH_BENCHMARKS=ON` |
| `benchmark_repetitions` | `10`. Runs of each benchmark; the median is compared. Fewer than 3 fails |
| `benchmark_metric` | `real_time`, or `cpu_time` |
| `benchmark_tolerance_percent` | `""`. Only for a recorded deviation. Empty reads `benchmark_median_tolerance_percent` from the caller's profile (CI-022) |

### Benchmarks (CPP-PERF-004)

With `benchmark_record` set, the `tests` job configures a Release build in
`build-bench` with `PIRLRUC_WITH_TESTS=OFF`, separate from the coverage build,
and runs `scripts/bench-compare.py`. The script runs each executable with
`--benchmark_repetitions`, reads the median of each benchmark from its JSON
output, and fails when a median moves from the record by more than the
tolerance, slower or faster. A benchmark with no record fails, and so does a
recorded benchmark that did not run. The build and the comparison are steps of
the `tests` job and its gate collects them, so `blocking: false` makes them
advisory like the rest of the job. They are not a job of their own, because a
new job with an image input would need its own zizmor exception.

The tolerance is `benchmark_median_tolerance_percent`: from
`benchmark_tolerance_percent` when a caller has a recorded deviation, else from
`docs/guardrails/cpp/profile.thresholds.yml` in `library_path` or the caller
root, else the value that this repository vendors in
`scripts/cpp.profile.thresholds.yml`, which the threshold drift check holds
equal to the guardrails pin. The log names the source (CI-022).

**The record.** It is a Google Benchmark JSON document with one `median`
entry per benchmark, committed in the library at `benchmark_record`. It comes
from the job itself: every run uploads the medians it measured as the
`benchmark-record-<library_path>-<concurrency_suffix>` artifact, kept for one
day, also when the comparison fails. To adopt the check, point
`benchmark_record` at a file that does not exist yet, let the run fail, and
commit the file from its artifact. A change that moves a benchmark on purpose
commits the record of its own run in the same change.

**Runner noise.** GitHub-hosted runners are shared virtual machines, and the
CPU model can differ from one run to the next. The check limits the noise in
four ways:

1. It compares the median of the repeated runs (10 by default), not the mean, so a
   few preempted runs do not move it.
2. The record is taken on the runner class of the check (CPP-PERF-004). A record
   is only valid for the `runs_on` that produced it, and the script fails when
   the record's `num_cpus` differs from the run's. A self-hosted runner with a
   fixed CPU, passed through `runs_on`, gives the stablest record.
3. The benchmark build is Release and has no coverage instrumentation.
4. `benchmark_metric: cpu_time` excludes time spent waiting for the CPU, for
   single-threaded code. `real_time` stays the default because it also counts
   the work of the threads that the benchmark starts.

A benchmark whose run-to-run spread on its runner class exceeds the tolerance
is not ready for this gate. Stabilise it with a fixed input and fewer
allocations in the timed loop, or run it on a fixed runner. A wider tolerance
is a deviation with an Epic, not an input default.

**The fixture pair.** `fixtures/benchmark/` tests the steps and the script,
not a runner, so it must give the same result on every machine (CI-067). Its
benchmark runs a real box blur in a Google Benchmark executable built through
the same Release step, but reports a modeled time of 2^-15 s per blur pass
with `UseManualTime()` and `SetIterationTime()`, so the `real_time` median is
exact: `pass` matches its record at +0.0% and `fail`, with four passes, moves
+300.0% against the 10% tolerance. `check-fixtures.sh` fails the case when the
record is not that modeled time. The record is not committed: each case takes
it from a run of `pass` in its own container, so its `num_cpus` is that
runner's (18 on the local engine, 4 on `ubuntu-24.04`) and the `num_cpus`
check runs and passes on both. A committed record would have to carry one
machine's `num_cpus`, or drop it and skip the check. Manual time is for this
fixture only: a caller's benchmark measures the clock.

---

## `cpp-docs.yml`

Doxygen HTML, plus Clang AST coverage via `scripts/check-doc-coverage.sh` (reads `doc_coverage`
from vendored thresholds; does not mutate the tracked Doxyfile).

The coverage reads the public headers under `include/` and under each
`modules/*/include/`, the folders of `lint-units.sh` (CPPD-BUG-02). A header
that `include/` links to is read once. Each entity counts once, and it is
documented when any of its declarations is, so an uncommented forward
declaration or a reopened namespace does not hide the documented definition.
The log lists each undocumented entity with the header and line of its
definition.

| Input | Default |
|-------|---------|
| `library_path` | required |
| `blocking` | `false` |
| `extra_clang_args` | empty. Extra Clang arguments, such as `-I` paths, with no spaces in a path |

---

## `cpp-dynamic.yml`

ASan/UBSan (`cmake --preset ci-asan`), valgrind memcheck (`CPP-DYN-001`), and
an opt-in TSan job (`cmake --preset ci-tsan`, `CPP-DYN-004`). The library's
`CMakePresets.json` defines `ci-tsan` with binary dir `build-tsan` and
`-fsanitize=thread` in the compile and link flags. Before it builds, the TSan
job compiles a program with a known race and fails closed unless TSan reports
it, and it rejects `tsan_options` that hide reports (`CI-035`, `CI-067`).
The memcheck step runs valgrind on each discovered `*test*` binary and **fails
closed** when valgrind is missing or no test binary exists (`CI-035`) — it
must not pass green as a `ctest -T memcheck` no-op.

| Input | Default |
|-------|---------|
| `library_path` | required |
| `blocking` | `false` |
| `run_asan` | `true` |
| `run_valgrind` | `true` |
| `asan_options` | `detect_leaks=1:halt_on_error=1` |
| `run_tsan` | `false` |
| `tsan_options` | `halt_on_error=1:second_deadlock_stack=1` |

---

## `cpp-codeql.yml`

CodeQL for C++ using `.github/codeql/codeql-config.yml` (`CPP-SEC-002`).

| Input | Default |
|-------|---------|
| `library_path` | required |
| `blocking` | `false` |
| `cmake_preset` | `ci-linux` |

Skips Dependabot actor (`CI-024`).

---

## `cpp-security.yml`

Thin forwarder to [commondevops](https://github.com/pirlruc/commondevops):

- `common-secrets-sast.yml` (gitleaks + semgrep)
- `common-supply-chain.yml` (Syft / Grype / Trivy) when `run_sbom: true`

| Input | Default | Notes |
|-------|---------|-------|
| `library_path` | required | Passed as `working_directory` |
| `blocking` | `false` | |
| `run_sbom` | `true` | SC-SBOM-001 / CPP-SEC-003 |

`uses:` and `scripts_ref` must stay in lockstep (`CI-018`).

---

## `cpp-infra.yml`

Thin forwarder to commondevops `common-infra-lint.yml` (actionlint, shellcheck,
hadolint, zizmor).

| Input | Default |
|-------|---------|
| `blocking` | `false` |
| `working_directory` | `.` |
| `shell_scripts` | `""` |
| `dockerfiles` | `""` |

---

## `cpp-fuzz.yml`

Builds one CMake target with `-fsanitize=fuzzer,address` and runs it for
`fuzz_seconds`. `run_fuzz` defaults to false, which skips the job when the
library has no fuzz target (CPPD-FUZZ-001).

| Input | Default |
|-------|---------|
| `library_path` | required |
| `fuzz_target` | `""` |
| `fuzz_seconds` | `30` |
| `run_fuzz` | `false` |
| `blocking` | `false` |
| `scripts_ref` | `""` |

---

## `cpp-mobile-matrix.yml`

Cross-compiles `scripts/mobile-smoke/smoke.cpp` on Android NDK (`min_ndk`) and
iOS Xcode (`min_xcode`) with clang + libc++ (MOBILE-MECH-001). This is C++/NDK
and Xcode only. Kotlin, Gradle, Compose, and Swift stay in the product
repository (CPPD-MOBILE-002, CPPD-PIN-002).

| Input | Default |
|-------|---------|
| `library_path` | required |
| `min_ndk` | `26.1.10909125` |
| `min_xcode` | `15.4` |
| `blocking` | `false` |

### Mobile toolchain pins (`CPP-BUILD-012`)

| Pin | Value | Review |
|-----|-------|--------|
| `MIN_ANDROID_NDK_VERSION` | 26.1.10909125 | 2027-01-01 |
| `MIN_XCODE_VERSION` | 15.4 | 2027-01-01 |

---

## `ci-cpp-image.yml` (caller)

Thin caller into containerdevops. One context per image name:
`docker/ci-cpp/` (Debian and Alpine, both with vcpkg) and
`docker/ci-cpp-opencv/`. `ci-cpp-ubuntu` and `ci-cpp-vcpkg` stopped at 6.3.0.
Hub pages are `docs/docker-hub-<image>.md`. Triggers (same shape as commondevops
`ci-lint-image.yml`):

| Trigger | Behaviour |
|---------|-----------|
| `release: published` | Build + publish |
| `schedule` (monthly, 20th 05:17 UTC) | Rebuild within `ci_image_max_age_days` (CI-027) |
| `pull_request` → `main` (paths: `docker/ci-cpp*/**`, workflow) | Lint/build/scan only |
| `workflow_dispatch` | Optional `blocking` / `publish` |

Secrets: `CONTAINERDEVOPS_READ_TOKEN`, `DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`.
Size gate `size_class: ci_toolchain` (DOCKER-PERF-002, `ci_image_max_size_mb` 2000).
Private repo: `sign` is false (SC-SIGN-001 / SC-PROV-001 deviations).

## `cppdevops-ci.yml` (self)

`push` / `pull_request` on `main` plus `workflow_dispatch`. Calls commondevops
`ops-repo-ci` and `common-threshold-drift.yml`, which runs
`scripts/check-threshold-drift.sh`. Secret-backed
jobs skip Dependabot (CI-024). The token-free `pins` job still runs.
`GUARDRAILS_READ_TOKEN` is also the `scaffold_token`, so it needs contents read
on github-scaffold.

On a push or manual run, `upload-scans` sends the gitleaks, semgrep and zizmor
reports to DefectDojo with commondevops `common-scan-upload.yml` (CI-071). It
runs only while the repository variable `DEFECTDOJO_URL` is set, and uploads
only from `main`. Behind Cloudflare Access it needs the secrets
`CF_ACCESS_CLIENT_ID` and `CF_ACCESS_CLIENT_SECRET`.

## `cppdevops-security.yml` (scheduled)

Weekly Wednesday 06:17 UTC (staggered vs commondevops Mon / containerdevops Tue)
plus `workflow_dispatch`. Secrets/SAST + supply-chain via commondevops; published
`ci-cpp` rescan via containerdevops at the same digest as reusable workflow
`container:` pins (`ghcr.io/pirlruc/ci-cpp@sha256:39bc0f3b…`, not `:latest`).
`upload-scans` sends the secrets, SAST, supply-chain and rescan reports to
DefectDojo under the same conditions as in the CI. The image builds of
`ci-cpp-image.yml` upload nothing; the rescans cover the published images.

---

## Thin caller example

```yaml
name: Quality
on:
  workflow_dispatch:
    inputs:
      blocking:
        type: boolean
        default: false
permissions: {}
jobs:
  quality:
    uses: pirlruc/cppdevops/.github/workflows/cpp-quality.yml@<sha>
    with:
      library_path: .
      blocking: ${{ inputs.blocking }}
```

Seeded by `scripts/sync-library-tooling.sh` as create-once
`.github/workflows/ci-quality.yml`.

## cpp-registry-verify.yml

`runs_on` is a JSON value for `runs-on`. The default is `"ubuntu-24.04"`.
A caller passes a JSON array of labels to select a self-hosted runner
(CPPD-RUN-001).
