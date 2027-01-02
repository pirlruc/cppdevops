# Changelog

All notable changes to this repository are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

## [6.20.1] - 2027-01-02

Workflow release: no image is republished.

### Changed

- The reusable workflows default to the ci-cpp 6.20.0 `linux/amd64` manifest (`sha256:39bc0f3b22c7c8fc36f81b16d9e1b5bce2a45e42db9eb4ea7ed38b27ec5e8b78`). The Hub and Packages pages list the 6.20.0 digests of ci-cpp and ci-cpp-opencv.

## [6.20.0] - 2027-01-02

### Added

- The image publish and the Hub Overview push leave Docker Hub out, with a notice, when its secrets are not set or the variable `DOCKERHUB_PUBLISH` is `false`. With the secrets set, Docker Hub is published as before (REL-PUB-002).
- The self CI and the weekly security run send their scan reports to DefectDojo through commondevops `common-scan-upload.yml` while the repository variable `DEFECTDOJO_URL` is set; `CF_ACCESS_CLIENT_ID` and `CF_ACCESS_CLIENT_SECRET` pass a Cloudflare Access service token (CI-071, CPPD-PIN-004).
- The self CI checks `.github/dependabot.yml` for ignore review dates, cooldowns and git registries, and reads the private scaffold in the doc lint and the vendored copies check (SC-DEP-006).
- `cpp-tests.yml` runs Google Benchmark executables and compares each median with a committed record, failing past `benchmark_median_tolerance_percent` in either direction (CPP-PERF-004, CPPD-TOOLS-001-T8). It is off until a caller sets `benchmark_record` and `benchmark_executables`, and it uploads the record of each run as an artifact. `scripts/bench-compare.py` reads the tolerance from the caller's profile, or uses the vendored value of the guardrails pin (CI-022). The `benchmark` fixture pair checks a run against a record made in the same container; its benchmark reports a modeled time (manual time), so its results do not depend on the machine.

### Changed

- Pins containerdevops 6.28.0 (`46242787982d0d0ada255945672c7884c1480dfc`) in the image pipeline, the Hub Overview push, `cpp-devcontainer.yml` and the registry sweep. A failed cosign signature, attestation, provenance or platform check now fails the image publish, and the image and devcontainer lint jobs run with ci-lint 6.36.0, whose newer linters can report new findings (CPPD-PIN-004-T2).
- Pins commondevops v6.36.1. `cpp-infra.yml` and `cpp-security.yml` run in the ci-lint and ci-supply-chain 6.36.0 images, whose newer linters and scanners can report new findings (CPPD-PIN-004).
- `cpp-codeql.yml` runs codeql-action 4.39.7, which fixes GHSA-r4rr-x8p7-qv2x. The pre-commit template moves semgrep to 1.190.0.
- `check-coverage.sh` checks the thresholds for each module and for the library, fails when a folder with `.cpp` files under `src` reports no line, and fails when the image has no gcov driver. It no longer installs `llvm-18`, so a caller that still passes the `ci-cpp-opencv` 6.3.0 image must move to a current image (CPPD-AUDIT22-001-T2).
- `cpp-tests.yml` `run_ubuntu_compile` defaults to `false`, and the job warns when a caller sets it (CPPD-DES-01). A ruleset that requires the `ubuntu-compile` check sees it skipped.
- Every workflow starts with `permissions: {}` (CPPD-BUG-06). `cpp-devcontainer.yml` marks its unused `scripts_ref` input deprecated.
- The `scripts_ref` guards read the repository of the workflow from the job context instead of a fixed name (CPPD-NJORD-001).
- The self CI runs the threshold drift check with commondevops `common-threshold-drift.yml`, the job that `cpp-threshold-drift.yml` calls.
- Dependabot also updates the Python locks of both images and the devcontainer template image, and each ignore carries a review date.

### Fixed

- Doc coverage (`cpp-docs.yml`) reads the headers under each `modules/*/include/` as well as `include/`, and lists every undocumented entity. A modular library whose module headers were not linked from `include/` now has them counted, so its coverage can drop; one with no `include/` no longer fails with `no public headers` (CPPD-BUG-02).
- Coverage under a path with `+` or another regex character no longer passes with zero lines (CPPD-BUG-03).
- Both Debian-family images build again. ci-cpp Debian pins curl 8.14.1-2+deb13u7+dhi8 and ci-cpp-opencv pins curl 8.5.0-2ubuntu10.18, both security updates (SC-DEP-006). The old DHI pin conflicted with the newer libcurl, and Ubuntu no longer serves the old version. The bases do not change; a release publishes the rebuilt images because `docker/ci-cpp/` and `docker/ci-cpp-opencv/` changed.
- `abi_check` initialises the submodules of the baseline, uploads the report only when abidiff ran, and says that added symbols pass (CPPD-BUG-04).
- `read-thresholds.sh` drops comments and quotes and fails on an empty or non-numeric value. `check-threshold-drift.sh` runs under `sh` and compares list items (CPPD-BUG-05).
- The vendored thresholds have `benchmark_median_tolerance_percent` from guardrails 1.25.3.
- The vcpkg git config that holds the token is removed at the end of each job that writes it (CPPD-SEC-01).

## [6.19.0] - 2026-12-23

Workflow release: no image is republished.

### Added

- The weekly security run opens an issue when the Debian, Alpine or Ubuntu release of an image base is within 90 days of its end of life (CPPD-EOLBASE-001).

### Changed

- The ABI report of `cpp-quality.yml` is kept for 1 day instead of 14, and the SARIF artifact of `cpp-codeql.yml` for 1 day instead of the repository default (CI-041, CPPD-RETAIN-001).
- Pins commondevops v6.33.0 and containerdevops 6.27.0. `check_vendored_copies` compares the vendored suppression checker with its source on each pull request.

## [6.18.1] - 2026-12-22

Workflow release: no image is republished.

### Changed

- The reusable workflows default to the ci-cpp 6.18.0 `linux/amd64` manifest (`sha256:d46488262b44a9b14b233c25c408a8f54c1a5c7aa26cc3f12472d7c6807c0571`). The Hub and Packages pages list the 6.18.0 digests of ci-cpp and ci-cpp-opencv, and the ci-cpp-opencv pages name the Ubuntu base digest that the Dockerfile pins.

## [6.18.0] - 2026-12-22

Image release: ci-cpp (Debian and Alpine) and ci-cpp-opencv are republished, because `docker/ci-cpp/` and `docker/ci-cpp-opencv/` changed. The bases are unchanged.

### Fixed

- The Dockerfiles created the ci user only when `id -u 1000` failed. BusyBox `id` reads 1000 as a name, so an Alpine base that already had uid 1000 would get a second passwd entry (dockle DKL-LI-0002). The Dockerfiles now look up uid and gid 1000 in `/etc/passwd` and `/etc/group`, and ci-cpp-opencv creates the group before the user. The images keep their user: `ci` in ci-cpp and `ubuntu` (uid 1000 of the Ubuntu base) in ci-cpp-opencv (CPPD-RESCANPARITY-001).

### Added

- Each structure test checks one passwd entry with uid 1000 and one group entry with gid 1000. An image with a second uid 1000 entry fails it.

## [6.17.0] - 2026-12-22

Workflow release: no image is republished. Two header-only callers have findings that the new clang-tidy run reports; each has an issue to fix them before it moves to this release.

### Changed (stricter)

- `scripts/gate-aggregate.sh`, which collects the steps of cpp-quality, cpp-codeql, cpp-dynamic, cpp-tests and cpp-fuzz, counted a cancelled step as passed. A step that did not finish is now a finding, as in commondevops (CI-035). `scripts/check-gate-aggregate.sh` holds the cases and runs in the `pins` job and in local CI.
- The self-CI runs commondevops `check_rescan_parity`: each weekly rescan must use the ignore file and dockle exemptions of its build (CI-047, CPPD-RESCANPARITY-001).
- A header-only library now gets clang-tidy: `scripts/header-tidy.sh` writes one translation unit per public header, configures a small project that links the library's INTERFACE targets, and runs clang-tidy on those units. The step used to print "skipping clang-tidy" and exit 0 (CPP-LINT-002, CPPD-HDRTIDY-001). A header-only caller sees new findings on its first run.
- A failed `Configure compile_commands` step now fails the clang-tidy step, instead of passing when the library has no `*.cpp` (CI-035).

### Changed

- Pins commondevops v6.31.0 and containerdevops 6.26.0 (its registry sweep lists with `packages: read`).
- The vendored suppression checker (`scripts/check_suppressions.py` and its six modules) moves from commondevops v6.20.1 to v6.31.0, so a local run judges a diff as the pinned CI check does.

### Removed

- `scripts/lint-doc-links.py`. Nothing ran it; `ops-repo-ci` runs the pinned link linter (`pinned_link_lint`).

## [6.16.0] - 2026-12-22

Workflow release: no image is republished.

### Fixed

- The template header-filter check of v6.15.0 cites CPP-LINT-002 (header-aware analysis through translation units). It cited CPP-LINT-005, which is the include-cleaner rule.

### Changed (stricter)

- `cpp-quality.yml`: clang-format, cpplint, clang-tidy, cppcheck and lizard read the folders of `scripts/lint-units.sh`, which are `include/`, `src/`, and `include/` and `src/` of each `modules/*/`. Before, they read only `include/` and `src/` and did not follow the links of a modular library's `include/`, so a library with its sources under `modules/` had none of them checked and the steps exited 0. A library with no C++ source now fails (CI-035). Metrix++ uses the same folders when `.metrixpp.yml` names no paths, and fails when none of its paths exists (CPPD-MODLINT-001).

### Added

- `fixtures/lint-modules`: a pass and a fail case for a library with its sources under `modules/`, run by `check-fixtures.sh`.
- `fixtures/harness/cases.yml`: the case file of the commondevops caller harness, with pass and fail calls of cpp-quality, cpp-dynamic, cpp-tests and cpp-security, and the reason for each other reusable (CPPD-REQUIRED-001-T2).

## [6.15.0] - 2026-12-22

Workflow release: no image is republished.

### Changed (stricter)

- `cpp-quality.yml`: clang-tidy and cppcheck read one list of files from `scripts/lint-units.sh` (`*.cpp`, `*.hpp` and `*.h` under `include/` and `src/`), and cppcheck also reads each `*.tpp`. A `*.tpp` is a template body that a header includes, so clang-tidy reports on it only through that header. The clang-tidy step now fails when the `HeaderFilterRegex` of `.clang-tidy` does not match a `*.tpp` path, for example `include/<lib>/[^/]+\.hpp$`: before, clang-tidy dropped every finding in that file. Add `tpp` to the regex, for example `\.(hpp|tpp)$` (CPP-LINT-005, CPPD-TOOLS-001-T9).

### Added

- `fixtures/lint-units`: a pass and a fail case for the header filter of a template body, run by `check-fixtures.sh`.
- `cppdevops-ci.yml` fails a Dependabot pull request that changes `docker/` through `common-image-guard`, and the required job needs it (CPPD-IMGGUARD-001).
- `cppdevops-security.yml` lists the old `ci-run-*` versions of `ci-cpp` and `ci-cpp-opencv` through containerdevops `container-registry-sweep`, weekly and without deleting.

### Changed

- Pins commondevops v6.30.0 and containerdevops 6.25.0.

## [6.14.0] - 2026-12-22

### Changed (stricter)

- Each reusable that checks out cppdevops scripts accepts `scripts_ref` only as a full commit SHA or a release tag such as `v6.13.0`, and checks it before the checkout. A branch name fails the job, because these jobs hold secrets (CI-034). An empty `scripts_ref` still fails for a cross-repo caller.

### Fixed

- `cpp-fuzz` passes the build and run outcomes to its gate through `env:` instead of expanding them inside the script (CI-037).

### Added

- `scripts/check-scripts-ref-steps.py` keeps the ten copies of the scripts_ref check equal, checks that each comes before its checkout, and runs it against good and bad refs. Self-CI (`pins`) and local CI run it.

## [6.13.0] - 2026-12-22

### Added

- `cpp-quality.yml` accepts `abi_check` (default `false`), `abi_baseline_ref` and `abi_library`. The job builds the previous release tag and the checkout as shared libraries and fails on any ABI change reported by abidiff (CPP-API-011, CI-035). `scripts/run-abidiff.sh` runs the comparison.
- Self-CI and local CI run the `abi` fixture pair: abidiff of a base install against an added function passes, and against a changed struct layout fails (CPP-API-011).

### Changed

- The reusables default to the ci-cpp 6.12.0 `linux/amd64` manifest `sha256:4cc3336e…`, which ships abidiff (CPPD-TOOLS-001-T6). The Hub and Packages pages list 6.12.0 and keep 6.11.0 as the previous release.

## [6.12.0] - 2026-12-22

### Added

- `cpp-dynamic.yml` accepts `run_tsan` (default `false`) and `tsan_options`. The dynamic job, shown as `tsan` (or `asan, tsan` with ASan), builds the library's `ci-tsan` preset and runs ctest under ThreadSanitizer (CPP-DYN-004). It fails closed when a probe program's known race is not reported, and when `tsan_options` would hide reports.
- `cpp-quality.yml` accepts `include_cleaner` (default `false`). It adds `misc-include-cleaner` to the existing clang-tidy run and treats its findings as errors (CPP-LINT-005). The job fails closed when clang-tidy lacks the check or the configure step wrote no `compile_commands.json`, so a header-only library cannot turn it on.
- `cpp-tests.yml` accepts `property_test_label` (default empty). The job fails closed when no test carries that CTest label, or when one of them does not fix its RapidCheck seed through `RC_PARAMS` (CPP-TEST-008, CPP-TEST-009).
- Self-CI runs each `fixtures/<tool>` pass and fail pair in the default ci-cpp image (`scripts/check-fixtures.sh`).
- ci-cpp Debian ships abidiff from libabigail 2.6, for the ABI check of CPP-API-011. Only the `abidiff` binary is copied from `abigail-tools`, without the Python modules its other tools need. The Alpine variant and ci-cpp-opencv do not have it (CPPD-TOOLS-001).

### Fixed

- The ci-cpp Debian build left the downloaded `libclang-rt-18-dev` package (3.5 MB) in `/`, because the cleanup removed it from `/tmp`. The download now runs in `/tmp`, and the structure test fails on any `.deb` left near the root.

## [6.11.1] - 2026-12-22

### Changed (stricter)

- The six scheduled rescans of ci-cpp, ci-cpp-alpine and ci-cpp-opencv verify the cosign signature of the published digest before they scan it. An unsigned or wrongly signed image fails (SC-SIGN-002, CPPD-WAVE6-001-T3).

### Changed

- The reusables default to the ci-cpp 6.11.0 `linux/amd64` manifest `sha256:c9d3e625…`. The Hub and Packages pages list 6.11.0 and 6.10.0.
- `cpp-security` and `cpp-infra` run in the ci-lint and ci-supply-chain digests that commondevops v6.29.0 uses.

## [6.11.0] - 2026-12-22

### Changed (stricter)

- A release publishes an image only after a blocking library scan with its `.trivyignore.yaml`, dockle (FATAL), dive and the structure test pass, and only when its folder (`docker/ci-cpp/` or `docker/ci-cpp-opencv/`) changed since the last tag that published it.

### Changed

- `ci-cpp-image.yml` calls the containerdevops image pipeline (6.24.1) once per image name. Each pipeline reads the repository visibility from the API, so a scheduled rebuild is signed too, and uses the 6.24.1 handoff cleanup, which keeps a manifest that a published tag points to (CPPD-PUBSAFE-001). The release keeps one "Image digests" section per image (CPPD-WAVE6-001-T2).
- `cpp-devcontainer.yml` and `hub-description.yml` call containerdevops 6.24.1. Every containerdevops pin is 6.24.1 (CPPD-WAVE6-001-T1). `cpp-devcontainer` passes its `concurrency_suffix` on.
- ci-cpp Debian pins curl 8.14.1-2+deb13u7+dhi5. The DHI repository replaced dhi4, and the base already ships the matching libcurl.
- ci-cpp-opencv pins dpkg 1.22.6ubuntu6.7, and login and passwd 1:4.13+dfsg1-4ubuntu3.4 through `docker/ci-cpp-opencv/apt-pins.txt`. The newest Ubuntu 24.04 base still ships the versions with fixes available (CPPD-BASE-001). The two shadow pins sit in a file because dockle reads `passwd=<version>` in a RUN line as a stored credential (CIS-DI-0010).

## [6.10.0] - 2026-12-22

### Changed (stricter)

- Each of the 15 `cpp-*.yml` reusables has a workflow-level concurrency group built from the caller workflow, the ref, `library_path` (or `working_directory`) and a new `concurrency_suffix` input (CI-058). The old job-level groups named only the library and the ref, so two caller workflows on one library waited on each other. A caller that calls one reusable twice for the same library in one run must now pass a distinct `concurrency_suffix`, or the second call cancels the first. `cpp-release` does not cancel.
- `cpp-codeql` cleans `library_path` and the suffix before it names the SARIF artifact, so a path with a slash no longer fails the upload. The category stays `/language:cpp` when the suffix is empty.

### Added

- `cpp-codeql` accepts `vcpkg_max_concurrency`. Empty keeps the machine default. A traced Ceres build on `ubuntu-24.04` was killed (exit 137) at the default.
- Self-CI calls commondevops `ops-repo-ci` (workflow and shell lint, docs, secrets, Scorecard, ignore horizon, schedule liveness, workflow policy), the suppression diff, scaffold verify and CodeQL for Python and Actions. One `required` job needs every other job (CI-032).
- `scripts/check-ci-local.sh` runs the same commondevops jobs in Docker through `scripts/run-ops-local.sh`.

### Fixed

- `ci-cpp-image.yml` jobs no longer run after a cancelled or failed need. `release-digests` and `cleanup` read every need result (CI-071).
- `cppdevops-security.yml` uses the commondevops security orchestrator. It reads the rescan digests from the newest release, and runs on its schedule and on dispatch only.
- `artifact-sweep.yml` calls the commondevops reusable instead of an inline copy with a `run_id` group.
- `cpp-quality` no longer pipes `find` or `head` into `grep -q`, which can fail under `pipefail` (SC2337).

### Changed

- `docs/guardrails` and `.github/scaffold` are 1.23.0. commondevops callers pin v6.29.0. `release-digests` drops the deprecated `scripts_ref`.
- `github/codeql-action` is 4.39.4. The C++ template pins semgrep v1.186.0.
- The ci-cpp and ci-cpp-opencv bases are the December 2026 digests, and the drifted apt pins follow them (DOCKER-BUILD-006). Publishing waits for the next image release.

### Removed

- `scripts/check-ci-docker.sh`, `scripts/ci-steps.sh` and `scripts/ci-tool-availability.sh`. `run-ops-local.sh` replaces them.
- The `blocking` dispatch input and the `lint-dependabot` job of self-CI. `ops-repo-ci` validates `.github/dependabot.yml`.

## [6.9.0] - 2026-11-24

### Fixed

- Hub description no longer updates `ci-cpp-ubuntu` or `ci-cpp-vcpkg`. Those Docker Hub repositories are gone (DOC-PUB-001).
- The blocking ci-cpp rescan uses `trivy-image-ci-cpp`, the same category the image workflow uploads.
- Self-CI job containers use the 6.8.0 Debian ci-lint and ci-supply-chain digests.

### Changed

- `docs/guardrails` is 1.17.1 and `.github/scaffold` is 1.14.2.

## [6.8.1] - 2026-11-24

### Fixed

- Alpine ci-cpp has an advisory `os,library` scan (DOCKER-SEC-001). The blocking scan stays `library`.
- The scheduled rescan reads the published 6.8.0 digests for ci-cpp, Alpine, and ci-cpp-opencv, and uploads the posture categories on the default branch.

### Changed

- Reusable defaults and the public image pages pin the 6.8.0 linux/amd64 manifests.
- Callers pin commondevops v6.9.0 and containerdevops 6.8.0.

## [6.8.0] - 2026-11-23

### Fixed

- `cpp-codeql` no longer requests `security-events: write`. The analyze step sets `upload: never` (CI-042).
- `ubuntu-compile` runs only when `run_ubuntu_compile` is true, and it has a timeout.
- The vcpkg source archive is checked against a committed sha256 (CI-039).
- gcc-14-base, libgcc-s1, and libstdc++6 are pinned at `dhi9`, which is the version clang depends on.

### Changed

- `docs/guardrails` is 1.17.0 and `.github/scaffold` is 1.14.0.
- Image builds and the Hub caller pin containerdevops 6.7.0. Alpine and OpenCV builds set OCI documentation and url labels.

## [6.7.3] - 2026-11-21

### Fixed

- The CodeQL findings gate ignores results whose path is under `build/` or `vcpkg_installed/`. Those headers are dependencies, and `paths-ignore` does not drop alerts CodeQL attributes to a header included from `src/`.

## [6.7.2] - 2026-11-21

### Fixed

- The CodeQL findings gate reads `cpp.sarif` inside the `codeql.sarif` directory. CodeQL Action v4 writes a directory when `output` is set.

## [6.7.1] - 2026-11-21

### Added

- `cpp-registry-verify` takes `runs_on`. The default stays `ubuntu-24.04`.

### Changed

- ci-cpp Alpine pins the current `dhi.io/python` digest. The Debian digest stays: the newer base conflicts with the pinned `gcc-14` packages. ci-cpp-opencv keeps its Ubuntu 24.04 digest.
- `cpp-codeql` uses CodeQL Action v4.39.3. The library pre-commit template uses clang-format v23.1.5 and semgrep v1.184.0.
- Image and self-CI jobs no longer pass `COMMONDEVOPS_READ_TOKEN` or `CONTAINERDEVOPS_READ_TOKEN`. Those repositories are public, so `github.token` checks them out. `GUARDRAILS_READ_TOKEN` stays.

### Fixed

- The release digest job checks out `pirlruc/commondevops` at `scripts_ref`. The previous pin checked out this repository and could not find `scripts/append-release-digests.sh`.
- `cpp-fuzz` runs its steps with bash. The OpenCV image's `/bin/sh` is dash, which rejects `set -o pipefail`.
- `cpp-fuzz` can install the manifest with vcpkg. Its cache key matches the tests job. A libc++ image links a rebuilt libFuzzer because the system engine is libstdc++.
- `cpp-fuzz` passes that engine as `LIBFUZZER_ENGINE` instead of a global linker flag. The archive defines `main`, so CMake's compiler check cannot link it.
- A libc++ fuzz run sets `alloc_dealloc_mismatch=0`. libc++ allocates a caught exception with `operator new` and libc++abi releases it with `free`.
- `cpp-devcontainer` checks out the containerdevops revision that puts `$HOME/.local/bin` on `GITHUB_PATH`. A self-hosted runner can then run hadolint in the next step.
- `cpp-devcontainer` pins containerdevops `0be6d42`. A Dependabot pull request downloads that public script archive instead of failing the checkout.

## [6.7.0] - 2026-11-20

### Added

- `cpp-fuzz` takes `container_image`. The default stays ci-cpp. A caller that links OpenCV passes ci-cpp-opencv.
- `cpp-registry-verify` takes `ports_root` and `versions_dir` for `vcpkg x-ci-verify-versions`. A registry that depends on the Microsoft registry cannot use them: those ports then disappear from the version database.
- `ci-cpp-opencv` builds OpenCV calib3d, features2d, flann, and photo. Ceres and Sophus stay a consumer `vcpkg install`: the image eigen overlay's `Eigen3Config` rejects Ceres 2.2's `3.3...5` range.

## [6.6.4] - 2026-11-08

### Fixed

- `cpp-fuzz`, `cpp-infra`, and `cpp-security` use separate concurrency groups. A called workflow sees the caller's name in `github.workflow`, so the previous `call-{workflow}-{run_id}` group made those three cancel each other's pending jobs.

## [6.6.3] - 2026-11-08

### Fixed

- `cpp-fuzz` configures with Ninja. ci-cpp has ninja and no make, so the Unix Makefiles default cannot build a fuzz target.

## [6.6.2] - 2026-11-08

### Added

- Image jobs take `container_username` and `container_token`. A caller in another account passes `GHCR_READ_TOKEN` and the package owner's login. An empty token still uses `GITHUB_TOKEN`.
- `cpp-infra` and `cpp-security` pin commondevops 6.1.1 (`c7751385f74edcf7f4ce1e64b408f225a38d9416`) and forward that registry credential.

## [6.6.1] - 2026-11-08

### Fixed

- Workflow container images use the ci-cpp 6.6.0 linux/amd64 manifest
  `sha256:8674685f88da7690e34418a32c52e37b832e339e290516a75a7dbf4f51932c30`.
  The 6.4.0 digest is no longer on the registry.

## [6.6.0] - 2026-11-07

### Added

- `cpp-codeql` takes `run_codeql`. When analysis runs with `upload: never`, the job fails on SARIF findings unless the run is advisory, and it keeps the SARIF as an artifact.
- `cpp-security` takes `upload_sarif` and passes it to common-supply-chain.
- `cpp-quality`, `cpp-tests`, `cpp-dynamic`, and `cpp-codeql` take `tests_option` and pass it beside `PIRLRUC_WITH_TESTS`.
- `templates/ci-quality.yml` calls pins, threshold drift, token audit, doc verify, and fuzz, and has an aggregate job.
- `templates/release.yml` creates the GitHub Release from an annotated `v*` tag and attaches the SBOM from that run.
- `ci-cpp-image` appends release digests after publish.

### Changed

- Callers pin commondevops 6.1.0 (`2c5e1ebe9797828128e01f3941b5a02650abe59a`) and containerdevops 6.5.0 (`b8c0746603eefdc89571b17c62d1e965b28ff31f`).
- Image publish passes `environment: release` only on a release event. CI-032 and REL-PUB-004 are retired.
- ci-cpp Debian and Alpine bases move to the current Python 3.13 DHI digests. The library pre-commit semgrep hook is v1.183.0.
- A thin wrapper keeps the caller's `scripts_ref` as the cppdevops pin. The nested checkout stays the commondevops or containerdevops pin.

## [6.5.0] - 2026-11-07

### Added

- `cpp-registry-verify.yml` runs `vcpkg x-ci-verify-versions` and requires
  `versions/baseline.json` (CPPD-REG-001).
- Dependabot `gitsubmodule` updates sit outside the grouped pull request.
- `cppdevops-security` has an always-on aggregate job (CI-044).

### Changed

- The vendored codeql caller grants `actions: read` (CPPD-CODEQL-001).
- `cpp-release` forwards `environment`, `release_artifact`, and
  `release_files`. Top-level writes moved onto the release job.
- Callers pin commondevops 6.0.1 and containerdevops 6.4.0. Scaffold
  verify receives `packs_token`. Dependabot is not a checkout token.
- Guardrails 1.15.0 and github-scaffold 1.12.0. Consumer checklist links
  for the moved libraries point at NjordLabs.
- CPPD-PKG-001 is rejected. The libraries already pin v6.4.1 and pull
  ci-lint. SC-SIGN-001 is retired because the repo is public and signs
  keyless.

## [6.4.1] - 2026-11-03

### Changed

- Reusable job-container defaults and the public image pages record the
  6.4.0 manifests. Actions pins are the `linux/amd64` image manifests.
  ci-cpp Debian index
  `sha256:49d8078eaab4aab93114b9773dea66d51424849adf86633882cab5e1a75699f9`,
  linux/amd64
  `sha256:3f4776490bcf197fc10983e416443d01f365134df44110c24176f5b2ded09475`.
  ci-cpp Alpine index
  `sha256:2665aeaa0f9eb9b0a355a1216671724227cf21f5eaa4da7592a0d2f9fc78520d`,
  linux/amd64
  `sha256:817f79358c86cf4045288f74768901daa2b0f5416807e50ab4a601e8d7a8f331`.
  ci-cpp-opencv index
  `sha256:f7e721a5593987ac9a8e9ae145f4e622ebf8e34355b9dadcbab3154b980468eb`,
  linux/amd64
  `sha256:5c603b8864c017e82906a2a6c6aa6728a3cc8aba1b8f12c83947d57ed04aa484`.
  No image republish. Tags v6.3.0 through v6.3.2 stay put.

## [6.4.0] - 2026-11-03

### Changed

- Debian and Alpine `ci-cpp` include vcpkg `434307da` and the
  `x64-linux-libcxx` triplet. `ci-cpp-opencv` adds analysis tools from a
  hashed uv venv plus llvm-cov. `ci-cpp-ubuntu` and `ci-cpp-vcpkg` are not
  rebuilt after 6.3.0. `run_ubuntu_compile` stays as an input. The job is a
  no-op and does not compile.

## [6.3.2] - 2026-10-28

### Fixed

- The CodeQL job grants `actions: read`. `codeql-action/analyze` reads the
  workflow run for its status report, and that call was failing the gate on
  private library callers. No image republish. Tags v6.1.0 through v6.3.1
  stay put.

## [6.3.1] - 2026-10-28

### Changed

- Reusable job-container defaults and the public image pages record the
  6.3.0 manifests. Actions pins are the `linux/amd64` image manifests.
  ci-cpp Debian index
  `sha256:26422f6453e04c72d46792fe6ab70574eeb037f55c1ba31c962ab86cb8a71802`,
  linux/amd64
  `sha256:88d24172b5b6ab74a4276a60bb341c238b072cb57169c690a21c2d2cfbeafbac`.
  ci-cpp Alpine index
  `sha256:2176dd7427f53691ea0e79710870fee5af31a7ff96c7135367e7b709a27179fb`,
  linux/amd64
  `sha256:d686e56e013cf560818d9b7df515db78bf8313495155d66cf4125a99db44717b`.
  ci-cpp-ubuntu index
  `sha256:c5dc493c2059d61c8da58b001aeedff2ccb35ba28736eba73f3c378e814d06f8`,
  linux/amd64
  `sha256:2a7622d8299d126f127847c09818de867170a3992efead0d1ecd7edd41c2a3d5`.
  ci-cpp-vcpkg index
  `sha256:7df56682882f2472cd0dd13d9d9148ea7a3f0cdd5140f12014abd4be0ba5cda4`,
  linux/amd64
  `sha256:e551e5f6f6ec5b65bd571fb13c549916fc0ac4e6156c2185f0a8eb5be2a2fe44`.
  ci-cpp-opencv index
  `sha256:5b45c9c5a158b7b861f7933aac01d08b110eb0f2b692e02d778c64a054264368`,
  linux/amd64
  `sha256:42ba66c3c4c1b4f9552d43f11fa6eace05608000434b35e520b79c560dda4773`.
  No image republish. Tags v6.1.0 through v6.3.0 stay put.

## [6.3.0] - 2026-10-28

### Fixed

- The scheduled Scorecard job grants `actions: read`. The SARIF upload
  job requests that scope, and GitHub rejects the caller at startup
  when the grant is missing.
- setuptools in the ci-cpp pip locks is 84.1.0.

### Added

- Reusable wrappers `cpp-pins`, `cpp-threshold-drift`, `cpp-release`,
  `cpp-token-audit`, `cpp-doc-verify`, and `cpp-devcontainer`. Each
  forwards to commondevops 5.6.2 or containerdevops 6.3.6.

### Changed

- Dependabot pull requests pass `DEPENDABOT_GITHUB_TOKEN` into scaffold
  and doc verify. Actions runs keep `COMMONDEVOPS_READ_TOKEN`.
- commondevops callers pin tag 5.6.2
  (`b85f95bbac8ba7d82eb90d1d84d1b8d1e8590a12`). Job containers use the
  5.6.1 linux/amd64 manifests. containerdevops callers pin tag 6.3.6
  (`b419c24cbaf09f39d73fa0146a71155f1a4fbd54`).
  Tags v6.1.0 through v6.2.2 stay put.

## [6.2.2] - 2026-10-27

### Changed

- Job containers and the published rescan use the 6.2.1 linux/amd64
  digests. v6.2.0 did not publish; v6.2.1 did.
  ci-cpp `sha256:88fd10cb4cf754f190f565f14667fc5eef8cd933326fe2daa84ed0479709f19a`.
  ci-cpp-ubuntu `sha256:5daf9d6151cf791cdc277a9a3b17949471baf9003a755db87b5efec8112fd91a`.
  ci-cpp-vcpkg `sha256:1fa50525672e1b308fe8adbc7113b59d0a3ebad0946bdefd906a8aa69845d016`.
  ci-cpp-opencv `sha256:4185b1185f9a453712eca90935a0c253090caf008c2a1f0582547589a3c82b86`.
- commondevops caller pins stay at 5.4.4 until tag 5.5.1 exists.

## [6.2.1] - 2026-10-27

### Fixed

- Image callers grant `packages: read`. container-lint's nested
  secrets and infra jobs request it, and the v6.2.0 release failed
  at startup without it. Image publish happens on this tag.
- Caller pins move to containerdevops 6.3.5 so a dispatched scan does
  not join the caller's concurrency group.

## [6.2.0] - 2026-10-27

### Changed

- ubuntu:24.04 digest is `sha256:24737cef…` (created 2026-10-25), before
  the 30-day age gate. ci-cpp-vcpkg is built on ci-cpp 6.1.0.
- Dependabot ignores `library/ubuntu` >= 24.10, including the OpenCV
  image. The caller template pre-commit revs are clang-format 23.1.3
  and semgrep 1.181.0.
- github-scaffold is 1.10.2. `SECURITY.md` names private vulnerability
  reporting.
- C++ reusable workflows default to `permissions: {}`. Cache jobs no
  longer request `actions: write` (CI-025).
- Image scan and published-rescan pin containerdevops 6.3.4 and grant
  `actions: read`.
- SC-SIGN-001 matches the public-now, private-later decision.

## [6.1.0] - 2026-10-23

### Changed

- Hub and GHCR docs use absolute image links. CVE-2025-47273 ignores
  expire 2026-11-12. Dependabot will not move ci-cpp onto Python 3.14.
- Dependabot skips the scaffold job that needs a private-repo token.
- CodeQL is 4.39.0. Ubuntu, vcpkg, and OpenCV have advisory posture scans.
- `scripts/refresh-apt-pins.sh` re-queries apt inside Docker. ubuntu:24.04
  still serves the 2026-09-30 digest.
- commondevops callers pin 5.4.4 (`4a7c8c43`).
- ci-cpp DHI Python bases are current. The Alpine digest was past the
  30-day age gate. Apt and apk pins were already the candidates. The venv
  cache cleanup is its own layer so the shell chain stays valid.

## [6.0.2] - 2026-10-23

### Changed

- Pin guardrails **1.13.1** (`1945211a`). No Kotlin consumer. Existing
  caller SHAs are unchanged. This tag does not publish a GitHub Release.
- Hub Overviews update on a push to `main` when `docs/docker-hub*.md`
  changes. That path does not publish an image.

## [6.0.1] - 2026-10-23

### Changed

- Record the published 6.0.0 ci-cpp digests. Workflow `container:` pins use
  the `linux/amd64` image manifests. Debian owns the unsuffixed tag. This
  tag does not publish a GitHub Release, so the images are not rebuilt.

## [6.0.0] - 2026-10-23

### Breaking

- Doc coverage counts public declarations with the Clang AST
  (`scripts/check-doc-coverage.py`). coverxygen is no longer installed.
  Quality and test builds fail on `-Wdocumentation` and
  `-Wdocumentation-unknown-command`. On Clang 18 the script measured
  runa-cpp at 26/26. mjolnir-cpp stops until `bor/exception.hpp` is on the
  include path (`extra_clang_args`). runa-cpp still fails two `@tparam`
  comments, in `include/runa/type_traits.hpp` and `include/runa/concepts.hpp`.
- Dependabot holds Ubuntu at 24.04 (`>= 24.10` ignored, review 2027-01-31).
  The CPP-BUILD-004 deviation is dropped. Guardrails 1.12.0 allows the
  Debian and Alpine analysis images.

### Fixed

- C++ jobs pull private `ghcr.io/pirlruc/ci-cpp` with `packages: read` and
  `container.credentials`, the same way pydevops pulls `ci-lint`.
- Caller `run_sbom` defaults to true. A pull request has no `inputs`
  context, so the flag is true unless a manual run sets it false.

### Changed

- The scheduled token audit passes `GUARDRAILS_READ_TOKEN`,
  `CONTAINERDEVOPS_READ_TOKEN`, and `COMMONDEVOPS_READ_TOKEN`. It does not
  pass a Scorecard token. `scripts_ref` matches commondevops **5.4.1**.

## [5.2.5] - 2026-10-07

### Changed

- Each published image has its own Docker context under `docker/<image>/` and
  its own Hub and Packages pages (`docs/docker-hub-<image>.md`,
  `docs/github-packages-<image>.md`). Debian and Alpine stay in `docker/ci-cpp/`.

### Fixed

- cppcheck 2.17 does not scan headers when given a directory. Quality names
  the `.hpp` files. This commit landed after the v5.2.4 tag.

## [5.2.4] - 2026-10-06

### Fixed

- Quality cpplint reads `.cpplint` and does not flag the C++20 header style
  these libraries already use.
- Header-only libraries skip clang-tidy when CMake writes no compilation
  database. cppcheck ignores the XML suppressions scaffold. Metrix++ enforces
  cyclomatic complexity. Its simple maintainability score is not the 0-100 index.

## [5.2.3] - 2026-10-06

### Fixed

- Analysis jobs pull `docker.io/pirlruc/ci-cpp` at the image manifest.
  `ghcr.io/pirlruc/ci-cpp` is private, so Actions reported `manifest unknown`.

## [5.2.2] - 2026-10-06

### Fixed

- Actions `container:` pins use the 5.2.0 image manifest, not the tag index.
  An index digest is not a pullable container (`manifest unknown`).
- CI containers run as root so the non-root image user can write the runner
  workspace.
- The mobile matrix installs NDK `r26b` when callers pass `26.1.10909125`.
  `setup-ndk` 404s on the numeric version.

## [5.2.1] - 2026-10-06

### Changed

- Reusable workflow defaults pin the published 5.2.0 Debian analysis digest.
  Registry docs record `ci-cpp`, `ci-cpp-ubuntu`, `ci-cpp-vcpkg`, and
  `ci-cpp-opencv`. Tag only: images are not rebuilt (CPPD-OCV-001-T2, T3).

## [5.2.0] - 2026-10-06

### Added

- `ci-cpp-opencv` builds OpenCV 4.14.0 with libc++, ships a pinned vcpkg, the
  `x64-linux-libcxx` triplet, and system overlay ports for `opencv4` and
  `eigen3` so manifest installs do not rebuild those libraries
  (CPPD-OCV-001).
- `vcpkg_triplet` input on quality, tests, dynamic, codeql, and docs.
  `ci-cpp-vcpkg` installs the same triplet.
- `run_ios` input on the mobile matrix. The caller template passes `false`.
- Caller template runs on push and pull_request with `blocking` true,
  concurrency cancel-in-progress, and path filters.

### Changed

- Ubuntu 24.04 digest is unchanged. The index is still created 2026-09-17,
  so CPPD-SCAN-001 stays open until Canonical publishes a newer noble image.

## [5.1.1] - 2026-10-06

### Fixed

- Pin commondevops 5.3.3 so nested secrets-sast and supply-chain workflows
  grant the permissions their jobs use.

## [5.1.0] - 2026-10-06

### Fixed

- Reusable `cpp-*.yml` workflows grant, at workflow level, every permission
  their jobs request. `permissions: {}` made GitHub reject the run before any
  job started (CPPD-PERM-001).

### Added

- `ci-cpp-vcpkg` image: the Debian analysis toolchain plus a pinned vcpkg.
  OpenCV is not installed in the image. `use_vcpkg` and `container_image`
  inputs on quality, tests, codeql, and dynamic restore a files binary cache
  and authenticate private `vcpkg_from_git` ports from `checkout_token`
  without writing the token into the log (CPPD-CACHE-001).
- `templates/cmake/pirlruc_library.cmake` matches the libraries: C++20 via
  `target_compile_features`, `FILE_SET` headers, and `EXPORT_NAME`
  (CPPD-CMAKE-002).

## [5.0.2] - 2026-10-02

### Changed

- Publish `-debian` on ci-cpp and `latest-alpine` on the Alpine variant.
  Publish `ci-cpp-ubuntu` to Docker Hub when that repository exists.

## [5.0.1] - 2026-10-02

### Changed

- Pin analysis jobs to ci-cpp **5.0.0** Debian
  `sha256:3406477bb7fc730c53df4a28dffa07a9dce5ee6f6830102df1bedc8727973b67`.
  The ubuntu-compile job pins ci-cpp-ubuntu
  `sha256:0a6f9b7f044e9e1a2098ff7f57425d16245daaeff505b07dca90199933a3011f`.
  Alpine is `sha256:78103428af883fe259241796d359edd3cfbaefe34e11878760a97c1a9efc2986`.
- Pin guardrails **1.10.0**.

## [5.0.0] - 2026-10-02

### Changed

- **Breaking:** `ci-cpp` analysis moves from Ubuntu 24.04 to DHI Debian 13
  (Clang 18, unsuffixed tags). Alpine 3.24 is published as `-alpine` with
  Clang 20, because the Alpine libc++ requires Clang 20. `ci-cpp-ubuntu` is
  compile-only (Clang 18, libc++, CMake, Ninja, git). Devcontainers stay
  Ubuntu. CPP-BUILD-004 is recorded under CPPD-IMG-003. Graphviz, cloc, and
  curl are gone. Python tools install from a hashed lock. SC-PROV-001 is
  retired because publish attaches registry provenance without signing.
  Final stages clear setuid and setgid bits. Scheduled security runs
  Scorecard and the PAT expiry audit. zizmor requires full SHA pins.
- Pin both `ci-cpp` stages to `ubuntu:24.04@sha256:a853f94d…` (config Created
  2026-09-18). The previous pin (`008173c2…`, Created 2026-09-11) fails
  DOCKER-BUILD-006 on 2026-10-11. Local Trivy `os,library` (no ignorefile):
  the fixable highs from 3.1.0 are gone; CVE-2026-64564 and 167 other unfixed
  `linux-libc-dev` highs remain (CPPD-SCAN-001).

## [4.0.3] - 2026-10-02

### Changed

- Threshold drift fails when `GUARDRAILS_READ_TOKEN` is unset. The secret is
  now on the repository. Dependabot still skips the job. Tag only. No GitHub
  Release, so the image is not republished.

## [4.0.2] - 2026-10-01

### Changed

- Hub and Packages examples pull `4.0.0`, the current image. Tag only.
  No GitHub Release, so the image is not republished.

## [4.0.1] - 2026-10-01

### Changed

- Write the 4.0.0 digest `sha256:cf40f3bc99ebe50a286d1e57ac0aa63c28678ef44e65b3a6dbef0c7420afa47f`
  into the workflow `container:` pins, the published rescan, and the Hub and
  Packages pages. Tag only. No GitHub Release, so the image is not republished.

## [4.0.0] - 2026-10-01

### Breaking

- Cross-repo callers of `cpp-*` must pass `scripts_ref` equal to the `uses:`
  pin (CI-034). `templates/ci-quality.yml` does this and passes
  `CPPDEVOPS_READ_TOKEN` into quality, tests, docs, codeql, dynamic, mobile,
  and fuzz.
- Nested commondevops pin is **5.2.6**
  (`8aad4ba4a597a87565d6d3d1a92a8bdd7568921c`). Nested containerdevops pin is
  **6.1.0** (`edef9c8413363c46dcb276f5188a033d9fc6fd4e`). Publish needs
  `attestations: write`.

### Added

- `cpp-fuzz.yml` builds and runs one libFuzzer target. `run_fuzz` defaults to
  false so a library with no target skips it (CPPD-FUZZ-001). `ci-cpp` installs
  `libfuzzer-18-dev` and `libclang-rt-18-dev` so `-fsanitize=fuzzer,address` links.
- Advisory OS+library posture scan (`ignorefile: none`) next to the blocking
  library scan.
- Deviations CI-032 and REL-PUB-004. The repository returns to private on the
  Free plan (CPPD-PIN-003).

### Changed

- `docs/guardrails` tag **1.9.0** (`16a2c95c…`); `.github/scaffold` tag
  **1.8.0** (`ac9059fd…`). Decision links cite methodologies **1.8.0**.
- CI-024 skips use `github.event.pull_request.user.login`. Dependabot pull
  requests run `pins`, `scaffold`, and a token-free `lint-dependabot` job.
- `ci-cpp` stays on Ubuntu 24.04 (CPP-BUILD-004). Both stages pin
  `ubuntu:24.04@sha256:008173c2…`. The config Created date is still
  2026-09-11, so DOCKER-BUILD-006 fails on 2026-10-11 until Ubuntu publishes
  a newer noble config. clang-format **23.1.0** comes from the venv; apt
  clang-format 18 is not installed. Pre-commit mirrors-clang-format is v23.1.0.
- `dhi_login` is false. Publish verifies with `clang++ --version`. Handoff
  cleanup runs whenever publish did not succeed.
- The artifact sweep also deletes `*.dockerbuild` artifacts and Actions
  caches on pull and tag refs.

## [3.1.2] - 2026-09-15

### Changed

- Nested [commondevops](https://github.com/pirlruc/commondevops) pin is **5.1.2**
  (`b3c462bed0de4f6475e6be7875c4ababd831acc6`) with lockstep `scripts_ref`.
- `scripts/check-ci-docker.sh` default is ci-lint **5.1.1** Alpine
  `sha256:35a82a43…`.
- Seed `templates/ci-quality.yml` pins `@3.1.2`. Hub/Packages stay **3.1.0**
  (`sha256:f42b11bc…`); this tag has no GitHub Release and does not republish
  `ci-cpp`.

## [3.1.1] - 2026-09-15

### Changed

- Reusable `container:` pins and `cppdevops-security.yml` published rescan use
  the 3.1.0 `ci-cpp` digest
  `sha256:f42b11bc342c0dd6faef6454f4a37cf4230b9c2c87357623cad5ed0102608656`
  (from the 3.1.0 GitHub Release image publish). Do not float `:latest`.
- Seed `templates/ci-quality.yml` pins `@3.1.1`.

## [3.1.0] - 2026-09-15

### Added

- `docs/docker-hub.md` and `docs/github-packages.md` for `pirlruc/ci-cpp`.
- Mobile smoke compiles a generated TU that `#include`s a public header from
  `library_path` when `include/` exists.
- Optional `checkout_token` on `cpp-dynamic.yml` and `cpp-codeql.yml`.
- Token-free `pins` job (CI-024). Artifact sweep for leftover `container-image*`.

### Changed

- Image caller pins [containerdevops 5.0.2](https://github.com/pirlruc/containerdevops)
  (`32384866…`): `packages: write` on build, compose scan/publish from
  `handoff_package` + `digest` (do not pass `image_ref` — secret-masked).
- ci-cpp venv pins `pip==26.2.1`, `msgpack==1.2.1`, and exact
  coverxygen/gcovr/lizard/cpplint. Trivy library ignores document pip-vendored
  msgpack and setuptools vendor-metadata false positives (review 2026-11-12).
- `.clang-tidy` `HeaderFilterRegex` is `include/.*` (no hardcoded library names).
- `sync-library-tooling.sh` requires `CPPDEVOPS_WORKFLOW_REF` (never `main`).
- Doxyfile generation fails closed. Coverage fails if branch % is missing.
- clang-tidy fails when more than 400 TUs would be truncated.
- Threshold-drift always compares vendored C++ floors to the pinned
  `docs/guardrails` gitlink when `GUARDRAILS_READ_TOKEN` is set (do not use
  `submodules: true`, which also clones private `github-scaffold` with
  `github.token` and 404s). When the token is unset the job notices and
  skips the content diff; SC-DEP-004 `pins` still asserts the gitlink.
- CodeQL 4.37.9, setup-xcode 1.7.0, semgrep 1.176.0. clang-format pre-commit
  stays on v22.1.8 (ci-cpp ships clang-format 18; do not take v23).

## [3.0.0] - 2026-09-14

MAJOR: guardrails 1.6.0, fail-closed thresholds/docs, and `size_class`.

### Breaking

- Missing Doxyfile fails the doc gate (generate via `generate-doxyfile.sh` or fail).
- Missing guardrails checkout / threshold keys fail closed (CI-022 / CI-035).
- Threshold-drift job skips only when `GUARDRAILS_READ_TOKEN` is unset.
  Do not fall back to `COMMONDEVOPS_READ_TOKEN` (it lacks contents:read on
  private `pirlruc/guardrails`).
- CI toolchain images pass `size_class: ci_toolchain` (containerdevops 4.0.0).
- Callers re-pin commondevops **5.0.0** (`bcddb5db…`) with matching `scripts_ref`.

### Added

- Collect-then-fail aggregates on quality/tests/docs.
- SC-DEP-004 pin assert, markdown/YAML lint, POSIX `check-ci-docker.sh` wrapper.
- Host vs Docker tool-availability layer and CI parity summary.
- `templates/ci-quality.yml` with `permissions:` (CI-025 / CI-031).

### Changed

- `docs/guardrails` tag **1.6.0**; `.github/scaffold` tag **1.5.0**.
- Retired DOCKER-PERF-001 size deviation (DOCKER-PERF-002 class).
- SC-SIGN-001 kept as the documented Free-plan private-repo pattern.

## [2.1.0] - 2026-09-11

### Changed

- `docker/ci-cpp`: `COPY --from=pybuild --chown=1000:1000` so the venv is not a
  separate `chown -R` layer (DOCKER-PERF-001 dive efficiency).
- `cpp-dynamic.yml` memcheck runs valgrind on each discovered test binary and
  **fails closed** when valgrind is missing or no binary exists (CI-035 /
  CPP-DYN-001). `ctest -T memcheck` without `MEMORYCHECK_COMMAND` is no longer
  treated as a gate.
- `cppdevops-security.yml` published rescan pins
  `ghcr.io/pirlruc/ci-cpp@sha256:54ea6b…` (same digest as reusable `container:`
  pins), not `:latest`.

### Added

- [`docs/consumer-checklist.md`](docs/consumer-checklist.md) — CI-018 pin bump
  (not `@main`), draupnir-cpp legacy workflow retirement, and the
  github-scaffold `templates/ci-quality.yml` `@1.0.0` vs `2.1.0` gap.

## [2.0.0] - 2026-08-12

MAJOR release: publishable `ci-cpp` image, self-CI aligned with
commondevops/containerdevops, and real mobile matrix smoke builds.
Consumers should pin callers at `@2.0.0` (or a full SHA) per CI-018.

### Added

- `docker/ci-cpp` multi-stage Ubuntu 24.04 image (Clang/libc++, CMake, Ninja,
  cppcheck, clang-tidy/format, Doxygen, gcovr, lizard, Metrix++, coverxygen,
  valgrind); structure-test + trivyignore; non-root `1000:1000`.
- `ci-cpp-image.yml` thin caller to containerdevops@2.4.0 — triggers:
  `release` / monthly schedule (`17 5 20 * *`) / path-filtered `pull_request` /
  `workflow_dispatch` (mirrors commondevops image callers; Dependabot skipped).
- Self-CI: `cppdevops-ci.yml` (push/PR `main`) and `cppdevops-security.yml`
  (weekly Wed 06:17 UTC + published-image probe/rescan).
- Local parity: `scripts/check-ci-local.sh`, `scripts/check-ci-docker.sh`.
- Vendored `scripts/cpp.profile.thresholds.yml` + `scripts/check-threshold-drift.sh`.
- Real Android NDK + iOS Xcode smoke compile (`scripts/mobile-smoke/smoke.cpp`).
- MIT `LICENSE`, `docs/workflows.md`, `docs/issues-sync-targets.yml`,
  `docs/guardrail-deviations.yml`, Dependabot `registries` + `cooldown`.

### Changed

- commondevops reusable workflow pins → tag **4.0.0**.
- Mobile matrix is no longer echo-only (MOBILE-MECH-001).
- Gate scripts no longer soft-pass missing coverage, mutate Doxyfile, or bake
  Metrix CCN; dead workflow inputs removed; concurrency groups added.

### Removed

- Scanner COPY from retired `ci-base` (syft/grype/trivy/gitleaks/shellcheck/
  hadolint/actionlint) — those stay on ci-lint / ci-supply-chain.
- `docs/improvements.md`, `docs/platform-and-ci-deltas.md` (retired into
  `docs/issues.yml` / handoff / README).

### Deviations

- DOCKER-PERF-001 — `image_max_size_mb` 2000 (measured rootfs 1065 MB).
- SC-SIGN-001 — cosign `sign=false` while the repo is private.

## [1.0.0] - 2026-08-10

First annotated release of the reusable C++ CI workflows and library bootstrap
assets. Consumers should pin callers at `@1.0.0` (or a full SHA) per CI-018.

### Added

- Reusable workflows (`workflow_call`):
  - `cpp-quality.yml`, `cpp-tests.yml`, `cpp-docs.yml`
  - `cpp-security.yml`, `cpp-codeql.yml`, `cpp-dynamic.yml`
  - `cpp-infra.yml`, `cpp-mobile-matrix.yml`
- Thin-caller input contract: `library_path` (required) and `blocking` (optional).
- Library bootstrap templates under `templates/` and sync scripts under `scripts/`.
- Guardrails submodule at `docs/guardrails/` and github-scaffold at `.github/scaffold/`.
- `CHANGELOG.md` (REL-CHG-001).
