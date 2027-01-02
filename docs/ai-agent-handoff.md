# AI Agent Handoff — cppdevops

## Identity

| Field | Value |
|-------|-------|
| **Folder** | cppdevops |
| **Remote** | <https://github.com/pirlruc/cppdevops> |
| **Branch** | `main`. Published tip is **v6.20.1** after this release; v6.20.0 (PR #296, 2027-01-02) published the images and v6.20.1 writes their digests back. Guardrails 1.25.3, scaffold 1.25.4. The other pins are in the table below. `ci-cpp-image.yml` calls `container-image-pipeline` once per image name. v6.11.1 wrote back the 6.11.0 digests and turned on `verify_signature` on every rescan (CPPD-WAVE6-001-T3 closes after one green dispatch of `cppdevops-security.yml`). Hub updates `ci-cpp` and `ci-cpp-opencv` only. |
| **Role** | Reusable GitHub Actions workflows + C++ library bootstrap templates/scripts + `ci-cpp` image |
| **Type** | CI infrastructure (not a C++ library) |

## Scope

Owns reusable workflows under `.github/workflows/`:

- `cpp-quality.yml`, `cpp-tests.yml`, `cpp-docs.yml`, `cpp-dynamic.yml`, `cpp-codeql.yml`
- `cpp-security.yml` → thin forwarder to commondevops secrets-sast + supply-chain
- `cpp-infra.yml` → thin forwarder to commondevops common-infra-lint
- `cpp-mobile-matrix.yml` (real NDK/Xcode smoke compile)
- Self-CI: `cppdevops-ci.yml`, `cppdevops-security.yml`, `ci-cpp-image.yml`

Also owns `templates/`, `scripts/sync-library-*.sh`, and the live Docker
contexts `docker/ci-cpp/` (Debian and Alpine, both with vcpkg) and
`docker/ci-cpp-opencv/`. `ci-cpp-ubuntu` and `ci-cpp-vcpkg` stopped at 6.3.0.

Standalone library callers should pin `pirlruc/cppdevops@<sha>` (`CI-018`)
and pass the same value as `scripts_ref`. The published analysis image is
ci-cpp 6.20.0 Debian. Actions pins the linux/amd64 manifest.
Hub/Packages, one page per image:
[`docs/docker-hub-ci-cpp.md`](docker-hub-ci-cpp.md),
[`docs/docker-hub-ci-cpp-ubuntu.md`](docker-hub-ci-cpp-ubuntu.md),
[`docs/docker-hub-ci-cpp-vcpkg.md`](docker-hub-ci-cpp-vcpkg.md),
[`docs/docker-hub-ci-cpp-opencv.md`](docker-hub-ci-cpp-opencv.md),
and the matching `docs/github-packages-ci-cpp*.md` pages.
Never `@main`. Checklist: [`docs/consumer-checklist.md`](consumer-checklist.md).

Contract reference: [`docs/workflows.md`](workflows.md).

## Pins (2026-12-23)

| Submodule / artifact | Pin |
|----------------------|-----|
| `docs/guardrails` | tag **1.25.3** → `766ecdc1ba800c2e387363c84f0e68f74ece227e` (`.github/submodule-pins.txt`) |
| `.github/scaffold` | tag **1.25.4** → `dc4d338a0062671ee3e21fb945ca6c7edddd2408` |
| commondevops `uses:` and `scripts_ref` | **v6.36.1** `2773fc57e3d6676584008f00a633f1a1950cedda`, one pin everywhere (CI-034). The seven `scripts/*suppression*.py` copies carry a `# Vendored from …@v6.36.1` header; re-vendor them with every pin move (`check_vendored_copies` compares them) |
| containerdevops `uses:` | **6.28.0** `46242787982d0d0ada255945672c7884c1480dfc` (image pipeline, hub description, devcontainer, registry sweep). The image and Hub Overview callers leave Docker Hub out without its secrets or with `vars.DOCKERHUB_PUBLISH == 'false'` (`scripts/check-script-cases.py` `DockerHubGuard`) |
| Published images | The digests are in the "Image digests" sections of the newest GitHub Release. The scheduled rescans read them from there. Reusable defaults pin the 6.20.0 `linux/amd64` manifest (`39bc0f3b…`), written back in v6.20.1. `cpp-security` and `cpp-infra` pin the ci-lint and ci-supply-chain digests of ci-lint and ci-supply-chain 6.36.0, the defaults of commondevops v6.36.1 |

## Delivery status

| Phase / epic | Status |
|--------------|--------|
| Phase 1 — CONS-* | Done |
| Phase 2 — GATE/COV/CI-TRIGGER/TOOL-CFG/DOC/DYN/SEC-MECH-001…004/INFRA/CI-001 | Done |
| MOBILE-MECH-001 | Done (smoke TU; deviations CI-014 / CPP-BUILD-010/011 cleared) |
| DEP-MECH-001 | T1 done; T2 Insights after default-branch land |
| AIREV-MECH-001 | Done — appended CPPD-* epics |
| CPPD-IMG-001 / IMG-002 / WF-001 / WF-002 / CI-001 | Done on `main` |
| CPPD-REL-001 | Done — CHANGELOG 2.0.0 + annotated tag + GitHub Release |
| CPPD-ECO-001 | Done in yaml (checklist shipped; library pin bumps are still those repos) |
| CPPD-WF-003 | Done — digest docs, fail-closed memcheck (CI-035), security digest pin (`2.1.0`) |
| CPPD-PIN-001 | Done (this wave) |
| CPPD-WAVE6-001 | Done (v6.11.1: signed rescans) |
| CPPD-TOOLS-001 | Done. T1-T7 (v6.12.0, v6.13.0: TSan, include-cleaner, property tests, abidiff image and `abi_check`), T8 on `feature-wave22` (benchmark medians against a record in `cpp-tests.yml`, `scripts/bench-compare.py`), T9 (`scripts/lint-units.sh`) |
| CPPD-IMGGUARD-001 | Done: `image-guard` (commondevops `common-image-guard`) holds a Dependabot change to `docker/` in `required` |
| CPPD-PIN-004 | Done on `feature-wave22`: commondevops v6.36.1, `upload-scans` in CI and security; containerdevops 6.28.0 with the Docker Hub guard (T2) |
| Deviations remaining | None. `docs/guardrail-deviations.yml` is empty. |

## Mobile toolchain pins (`CPP-BUILD-012`)

| Pin | Value | Review |
|-----|-------|--------|
| `MIN_ANDROID_NDK_VERSION` | 26.1.10909125 | 2027-01-01 |
| `MIN_XCODE_VERSION` | 15.4 | 2027-01-01 |

## Commands

```bash
python3 <commondevops>/scripts/caller_harness.py push --source pirlruc/cppdevops --root . --repository pirlruc/containerdevops
docker build -t ci-cpp:debian-local docker/ci-cpp
docker build -f docker/ci-cpp/Dockerfile.alpine -t ci-cpp:alpine-local docker/ci-cpp
docker build -t ci-cpp-opencv:local docker/ci-cpp-opencv
sh scripts/check-ci-local.sh   # host checks, then the commondevops ops jobs in Docker
./scripts/sync-library-tooling.sh /path/to/library
./scripts/sync-library-devcontainer.sh /path/to/library <cmake-target> [display-name]
./scripts/generate-doxyfile.sh /path/to/library
python3 .github/scaffold/scripts/issues-sync.py \
  --repo pirlruc/cppdevops --yaml docs/issues.yml --dry-run
```

## Known pitfalls

- Fixture pairs: `CPPDEVOPS_FIXTURE_IMAGE=<local ci-cpp build> sh scripts/check-ci-local.sh`, or `sh scripts/check-fixtures.sh --image IMAGE [tool...]`. The script never pulls. A fail case passes only when its check fails with that tool's finding.
- `actions/checkout` `fetch-depth: 0` written as a number is falsy in an expression and falls through to `1`. Use the string `'0'`, as `cpp-quality.yml` does for `abi_check`.
- `git` in a container step refuses the checkout owned by another uid. Run `git config --global --add safe.directory "$GITHUB_WORKSPACE"` first.
- Docker Desktop on this host does not mount paths under `/tmp`. Run container checks from a checkout under `$HOME`.
- vcpkg in ci-cpp comes from a tarball with no `.git`, so a `vcpkg.json` with `builtin-baseline` fails at configure (`not a git repository`). The image digest pins the ports tree.
- `vcpkg.cmake` ignores `VCPKG_DEFAULT_TRIPLET`. A manifest build needs `PreLoad.cmake` (or `-DVCPKG_TARGET_TRIPLET`) set to `x64-linux-libcxx`, or it links libstdc++ objects against libc++.
- A new job whose `container:` comes from an input needs its own zizmor exception comment for unpinned images, which the suppression diff rejects without a deviation. The TSan steps run inside the existing `asan` job for that reason.
- **Wednesday schedule:** The 2026-10-28 schedule run ended `startup_failure`. No Wednesday was queued after that. The workflow was disabled and enabled again at 08:23 UTC on 2026-11-24. The cron stays `17 6 * * 3`.
- Host PATH has no `vcpkg`. `ci-cpp:debian-local` has `/opt/vcpkg/vcpkg`, and that tree has no `.git`, so `vcpkg x-ci-verify-versions` cannot read port git trees. Pointing `--vcpkg-root` at NjordLabs/cpp-registry fails because that checkout has no `scripts/vcpkg-tools.json`. Do not install vcpkg on the host.
- Doc coverage lists headers with `os.walk(followlinks=True)` and must keep the path Clang opened. `Path.resolve()` follows an `include/` directory symlink into `modules/` and then every declaration looks private. `header_relative()` tries the opened path before the resolved path. It reads `include/` and each `modules/*/include/` (`scripts/doc_coverage_headers.py`, CPPD-BUG-02) and includes each header by its absolute path, once even when `include/` links to it. libclang's `raw_comment` already returns the comment of any redeclaration in the translation unit, so a forward declaration alone never hid a documented definition; only headers outside `include/` did.
- `cpp-fuzz` configures with `-G Ninja`. ci-cpp has ninja and no make, so a bare `cmake -B build` stops before it compiles the fuzz target.
- A called workflow's `github.workflow` is the caller name. Every `cpp-*.yml` group starts with the reusable's own name, then the caller workflow, the ref, the library and `concurrency_suffix` (CI-058). Without the prefix, two reusables in one caller run would share a group and cancel each other. A caller that calls one reusable twice for the same library passes a distinct suffix.
- `scripts/check-ci-local.sh` runs the commondevops jobs of `cppdevops-ci.yml` through `scripts/run-ops-local.sh`, which comes from the commondevops pin. Host Docker cannot mount `/tmp`. Retry a Docker Hub or registry timeout before changing anything.
- A local image check runs Grype as well as Trivy. Trivy counts files a dpkg package installed as OS packages, so `--pkg-types library` skips them. Grype reports them as Python libraries, and the blocking `scan` job fails on them. abigail-tools depends on python3-git (gitpython 3.1.44, 29 high or critical advisories), so the Dockerfile copies only `abidiff` out of that package. Run `anchore/grype:v0.122.1 docker:<image> --fail-on high` with the Docker socket mounted and drop the `deb` rows.
- A reusable that checks out this repository at `inputs.scripts_ref` runs `Check scripts_ref (CI-034)` first, and the ten copies must stay byte-identical: the step guards the checkout, so it cannot call a script. `python3 scripts/check-scripts-ref-steps.py` (in `pins` and local CI) fails on a missing, late or changed copy. Never expand `${{ }}` inside `run:`; pass it through `env:` (CI-037). CodeQL scans Actions from v6.10.0 and reports the explicit-input checkout as `actions/untrusted-checkout/medium`.
- `apt-get download` writes to the working directory. The ci-cpp RUN that downloads `.deb` files runs under `WORKDIR /tmp`, and the structure test fails on a `.deb` left near `/`.
- Docker Desktop's file sharing ignores ownership, so a local fixture run cannot show that a container as uid 1000 is refused by a checkout another uid owns. The GitHub runner's checkout is such a case. `check-fixtures.sh` opens the fixture folders when the host uid is not 1000, changing only what that uid owns: after a case, the files it wrote belong to uid 1000 and the runner may not change their mode. To reproduce real ownership, copy the files into a named Docker volume, `chown` them to another uid, and run the case there.
- The image workflows fail DOCKER-BUILD-006 when a base digest is more than 30 days old. Any edit to `ci-cpp-image.yml` triggers that build, so refresh the bases in the same pull request.
- An exact apt pin breaks the image build when the archive drops the version (Ubuntu keeps only the newest update) or publishes a newer library that the pinned package does not accept (the DHI repository keeps old `curl` but installs the newest `libcurl4t64`). The code does not change, so only a build or `apt-get install -s` in the pinned base shows it; `apt-cache madison` alone misses the second case. Move only the failing pins. `scripts/refresh-apt-pins.sh` moves every pin and the ubuntu base digest and does not read `apt-pins.txt` (CPPD-APTPIN-001).
- `cpp-dynamic.yml` input `asan_options` defaults to `detect_leaks=1:halt_on_error=1`. Callers that link the image's libstdc++ OpenCV from a libc++ test can add `alloc_dealloc_mismatch=0`.
- Coverage counts `include|src` and `modules/*/include|src` with filters relative to the root. `check-coverage.sh` gates each module and the total, fails a folder that has `.cpp` files under `src` and no measured line (also a module that the build skips), and installs nothing: an image without `llvm-cov` or `gcov` fails.
- Script and workflow rules are cases in `python3 scripts/check-script-cases.py` (`pins` and local CI). Coverage with the real gcovr is the `coverage` pair of `fixtures/`.
- `common-threshold-drift.yml` runs `check-threshold-drift.sh` with `sh`, so it stays POSIX. A guardrails pin move can add a profile key: re-vendor `scripts/cpp.profile.thresholds.yml` in the same change.
- zizmor 1.32 rejects a `uses: ./` call and actionlint 1.7.12 does not read `$/`, so self CI calls the commondevops workflow, not this repository's wrapper.
- On the host's `default` Docker engine the `tsan` fixture pair stops with `CHECK failed: ... personality(... ADDR_NO_RANDOMIZE)`: the seccomp profile refuses the call. The other nine pairs run there (2027-01-02); GitHub runs `tsan`.
- The `benchmark` fixture pair takes its record from a run of `pass` in the same container, then compares a second run (pass) or the four-pass blur (fail). The benchmark reports a modeled 2^-15 s per blur pass (Google Benchmark manual time), so the medians are exact and machine-independent: pass +0.0%, fail +300.0% against the 10% tolerance. Do not switch it back to the clock: a measured pass case flaked at +12.6% locally (CI-067). A caller's record is valid only for the `runs_on` that produced it (`num_cpus` must match); take it from the `benchmark-record-*` artifact, which is kept one day. See `docs/workflows.md` (Benchmarks).
- A guard that needs this repository's name reads `workflow_repository` from `toJSON(job)`, never a literal owner.
- The non-root container part of CPPD-SEC-01 is not done: the analysis jobs still run `--user root`.
- `cpp-codeql` `vcpkg_max_concurrency` is empty by default. heimdallcv sets `1` because a traced Ceres build on `ubuntu-24.04` exited 137.
- `cpp-release.yml` grants `attestations: write` because `common-release.yml` requests it. `cpp-infra.yml` and `cpp-security.yml` forward `secrets.checkout_token` into commondevops.
- clang-format, cpplint, clang-tidy, cppcheck and lizard read `scripts/lint-units.sh` (`include/`, `src/`, and both under each `modules/*/`; `find` does not follow the links of a modular `include/`). An empty list fails (CI-035). heimdallcv is the first caller with module folders: on its first run with v6.16.0 it gets 19 unformatted files, 28 cpplint errors, 64 cppcheck findings and 4 lizard warnings, plus clang-tidy (not measured locally). Its issue is LINTMOD-001. clang-tidy reports on a `.tpp` only through the header that includes it, and only when `HeaderFilterRegex` matches the `.tpp` path. `lint-units.sh check-templates` reads the regex with `clang-tidy --dump-config` and fails CPP-LINT-002 otherwise. Callers whose regex ends in `\.hpp$` fail from v6.15.0 (stricter).
- A header-only library has no compile command, so `scripts/header-tidy.sh` (the clang-tidy step when `lint-units.sh list` has no `*.cpp`) writes `build/_hdrtidy/tu/<n>.cpp` per header, configures `build/_hdrtidy` with the compiler, flags, standard, toolchain and prefix path of `build/CMakeCache.txt`, and runs clang-tidy there. It links the INTERFACE targets whose include folder is under the library root; `HDRTIDY_TARGETS` (space separated) overrides that. A header that is not self-contained fails the unit. A library whose vcpkg registry is private cannot configure offline: mjolnir and nornir only configure locally with `USE_VCPKG=false`, which takes the bundled `third_party/` snapshots.
- `cppdevops-security.yml` `registry` runs the containerdevops sweep on ci-cpp and ci-cpp-opencv in list mode. It needs `packages: write` even to list. Never pass `delete: true` without approval.
- `cpp-devcontainer` pins containerdevops 6.28.0 (`4624278`), which downloads the public script archive for a Dependabot pull request.

- **Wave 3 GitHub status drift:** MOBILE-MECH-001, AIREV-MECH-001, and
  DEP-MECH-001 are `done` in `docs/issues.yml`. GitHub issues
  [#27](https://github.com/pirlruc/cppdevops/issues/27),
  [#28](https://github.com/pirlruc/cppdevops/issues/28),
  [#36](https://github.com/pirlruc/cppdevops/issues/36),
  [#37](https://github.com/pirlruc/cppdevops/issues/37),
  [#38](https://github.com/pirlruc/cppdevops/issues/38), and
  [#39](https://github.com/pirlruc/cppdevops/issues/39) still need
  `issues-sync.py --update` after approval (dry-run first).
- **Dependabot Insights (DEP-MECH-001-T2):** no grouped `all-dependencies` PR
  yet after the multi-ecosystem config landed (monthly cadence). Re-check next cycle.
- **Dive efficiency:** `COPY --from=pybuild --chown=1000:1000 /opt/venv` dropped
  the extra `chown -R` layer. Local `ci-cpp:local` measured **97.11%**
  (`efficiencyScore` 0.971077…) vs org floor 95%. Host `dive` was missing;
  used `wagoodman/dive:v0.13.1`. Do not lower the gate.
- Reusable workflows and published rescan pin
  `container: ghcr.io/pirlruc/ci-cpp@sha256:32d74a33…` (CI-018). Do not float `:latest`.
- Leftover `container-image-ci-cpp` Actions artifacts were deleted after the
  3.1.0 image publish. Do **not** delete published GHCR/Hub tags. Image builds
  inherit containerdevops BuildKit `cache-to: type=gha,mode=min`.
- Threshold drift CI checks out **only** the `docs/guardrails` gitlink SHA
  with `GUARDRAILS_READ_TOKEN` (contents:read on private `pirlruc/guardrails`).
  Do not use `submodules: true` — that also clones private `github-scaffold`
  with `github.token` and fails 404. The job fails if the token is unset.
  Dependabot skips the job. Do not fall back to `COMMONDEVOPS_READ_TOKEN`.
  Local `scripts/check-threshold-drift.sh` uses an initialized submodule.
- Compose GHCR scan/publish refs from `handoff_package` + `digest`. Do not
  pass `needs.build.outputs.image_ref` (Actions secret-masks the owner).
- `sync-library-tooling.sh` requires `CPPDEVOPS_WORKFLOW_REF`; it never
  defaults to `main`.
- clang-format pre-commit matches the analysis image formatter (**v23.1.0**).
  Do not bump that hook past the image's clang-format.
- **Consumer pins (CI-018):** seven libraries still pin `@main`. See
  [`docs/consumer-checklist.md`](consumer-checklist.md). Callers pin **3.1.2**.
  github-scaffold seed `templates/ci-quality.yml` still historically pinned
  `cppdevops@1.0.0`; this repo vendors a 3.1.2 copy with `permissions:`.
  draupnir-cpp still has legacy CodeQL/Codacy/Ubuntu workflows.
- Missing Doxyfile: `check-doc-coverage.sh` generates via `generate-doxyfile.sh`
  or fails closed (CI-035).
- Private nested checkout needs a PAT when private.

## Suggested next work

0. `feature-wave22` is released (v6.20.0). Close or let Dependabot rebase #295: codeql-action and semgrep are taken; its python base waits for CPPD-BASEAGE-001; clang-format 23.1.8 is past the image's 23.1.0. `DEFECTDOJO_URL` and the `CF_ACCESS_*` secrets turn the upload on.
1. CPPD-BASEAGE-001: between 2027-01-06 and 2027-01-15, pin bases created on or after 2026-12-21 (take the python base of #295), build and scan locally, publish and write the digests back, so the 2027-01-20 scheduled rebuild passes the DOCKER-BUILD-006 age gate. On 2026-12-22 no newer base existed: DHI python 2026-12-12, ubuntu 24.04 2026-12-14. A Dependabot change to `docker/` fails `image-guard` by design.
2. The first caller with a hot vision algorithm (CPP-PERF-004) that sets `benchmark_record` is the first real run of the benchmark steps on a GitHub runner: it fails once by design, and its artifact becomes the committed record. Watch the spread of the next runs against the 10% tolerance.
3. CPPD-HDRTIDY-001 is done in `feature-header-tidy`. The first header-only callers on the next tag (bor, mjolnir, nornir, runa) get new clang-tidy findings: file an issue per caller if the findings are not fixed first.
4. The first caller that turns on `abi_check` is the first real run of the baseline worktree, the two builds and the report upload. Self-CI has no tagged library. Watch that run.
5. Callers move to v6.16.0 (CPPDEVOPS-001 is filed in each of the nine libraries) to get `run_tsan`, `include_cleaner`, `property_test_label` and `abi_check`. A caller whose `HeaderFilterRegex` matches only `.hpp` adds `tpp` first: mimir-cpp and edda-cpp fail without it. Each is off by default. `scripts_ref` must be a full SHA or a `vX.Y.Z` tag.
6. The Ubuntu pin is only in `docker/ci-cpp-opencv/Dockerfile` (CPP-BUILD-004). Do not leave 24.04. Do not retag v6.3.0 through v6.3.2.
7. Library callers pass `run_ios: false`. iOS is a recorded `CPP-BUILD-010` deviation.
8. The weekly token audit passes the three read tokens. `SCORECARD_TOKEN` is not set. Expiries were confirmed on 2026-10-23.
9. Hub Overviews for `ci-cpp` and `ci-cpp-opencv` update on a push to `main` when `docs/docker-hub*.md` changes, and on `workflow_dispatch`. That calls [container-hub-description](https://github.com/pirlruc/containerdevops/blob/6.3.0/.github/workflows/container-hub-description.yml) and does not republish images.
10. Scorecard TokenPermissions alerts 298, 300 and 308 are dismissed under CI-042 (only `security-events: write`, in the SARIF upload job). Re-check that premise at each review date; the current one is in the newest ops wave status. Alerts on jobs that also hold `packages: write`, `actions: write`, or `id-token: write` stay open.

## vcpkg

Debian and Alpine `ci-cpp` install vcpkg `434307da` at `/opt/vcpkg` with
`VCPKG_FORCE_SYSTEM_BINARIES=1` and triplet `x64-linux-libcxx`. Alpine
bootstraps with `-musl` because the glibc vcpkg binary does not run there.
The published
6.3.0 `ci-cpp-vcpkg` digest `sha256:e551e5f6…` stays until callers move. Do not
rebuild that name. `run_ubuntu_compile` remains an input. The job is a no-op
and does not compile, because actionlint rejects `if: false`.

GitHub jobs pass `use_vcpkg: true` and `container_image` once 6.4.0 is
published. `scripts/prepare-vcpkg.sh` writes `checkout_token` only into a
gitconfig under `RUNNER_TEMP`.

## See also

- [workflows.md](workflows.md)
- [consumer-checklist.md](consumer-checklist.md)
- [README.md](../README.md)
- [CHANGELOG.md](../CHANGELOG.md)
- [commondevops](https://github.com/pirlruc/commondevops)
- [containerdevops](https://github.com/pirlruc/containerdevops)
- [guardrails](https://github.com/pirlruc/guardrails)

## Recent history

- 2027-01-02: **v6.20.1** writes the 6.20.0 digests back: Actions defaults `ghcr.io/pirlruc/ci-cpp@sha256:39bc0f3b…` and the Hub and Packages tables for ci-cpp and ci-cpp-opencv. No image publish.
- 2027-01-02: **v6.20.0** republishes ci-cpp (Debian `4bcbbb0d…`/amd64 `39bc0f3b…`, Alpine `ed499fb5…`/amd64 `b63ba32f…`) and ci-cpp-opencv (`f59573bf…`/amd64 `d9d4ea52…`). `cosign verify` of the three indexes passed on 2027-01-02 (identity containerdevops `container-publish.yml`, `--certificate-github-workflow-repository pirlruc/cppdevops`).
- 2027-01-02: `feature-wave22`: `test(fixtures): give the benchmark pair a modeled time` makes the benchmark fixture deterministic (CPPD-TOOLS-001-T8 follow-up).
- 2027-01-02: `feature-wave22`: commondevops v6.36.1, `upload-scans`, `run_dependabot_policy`, codeql-action 4.39.7 (CPPD-PIN-004). This replaces the failing `ops / workflow-policy` of the entry below.
- 2027-01-02: `feature-wave22`: `fix(scripts): count module headers in the doc coverage gate` (CPPD-AUDIT22-001-T10, CPPD-BUG-02) and `feat(ci): compare benchmark medians with a record in cpp-tests` (CPPD-TOOLS-001-T8). The doc-coverage and benchmark fixture pairs join `check-fixtures.sh`, self-CI and local CI.
- 2027-01-02: `feature-wave22` (local, not released): audit fixes CPPD-AUDIT22-001 and NjordLabs preparation CPPD-NJORD-001 (T1 licence open). Guardrails 1.25.3, scaffold 1.25.4. Local CI: `ops / workflow-policy` fails since `b012f4e`, because the scaffold sync vendored the suppression checker of commondevops v6.35.0 and the workflows pin v6.33.0; move the commondevops pin to v6.35.0 before the pull request.
- 2026-12-22: **v6.18.1** writes the 6.18.0 digests back: Actions defaults `ghcr.io/pirlruc/ci-cpp@sha256:d4648826…` and the Hub and Packages tables for ci-cpp and ci-cpp-opencv. No image publish.
- 2026-12-22: **v6.18.0** republishes ci-cpp (Debian `de979838…`/amd64 `d4648826…`, Alpine `2a18e739…`/amd64 `80103e11…`) and ci-cpp-opencv (`5d6fe1d3…`/amd64 `9b8cbe3a…`) with the ci user looked up by id. cosign verified in each publish job.
- 2026-12-22: `feature-ci-user-by-id`: the Dockerfiles look up uid and gid 1000 in the account files instead of `id -u` (BusyBox reads the number as a name), and the structure tests count one entry each (CPPD-RESCANPARITY-001). Republishes all three images at the next tag; the bases did not change, so CPPD-BASEAGE-001 still refreshes them in its January window.
- 2026-12-23: **v6.19.0**: 1-day artifacts, end-of-life watch for the image bases, `check_vendored_copies`, commondevops v6.33.0 and containerdevops 6.27.0. No image publish.
- 2026-12-22: **v6.17.0**: header-only libraries get clang-tidy (`scripts/header-tidy.sh`, CPPD-HDRTIDY-001), a failed configure fails clang-tidy, a cancelled step fails the aggregate, rescan parity, commondevops v6.31.0 and containerdevops 6.26.0. No image publish.
- 2026-12-22: `feature-wave19-gates`: pins commondevops v6.31.0 and containerdevops 6.26.0, turns on `check_rescan_parity` (CPPD-RESCANPARITY-001), counts a cancelled step as a finding in `gate-aggregate.sh` (CI-035, stricter; `scripts/check-gate-aggregate.sh` holds the cases), re-vendors the suppression checker from v6.31.0, and drops the unused `scripts/lint-doc-links.py` (`pinned_link_lint` runs the pinned linter).
- 2026-12-22: **v6.16.0**: module folders in every static check (CPPD-MODLINT-001, stricter), the harness case file (CPPD-REQUIRED-001), CPP-LINT-002 citation. No image publish.
- 2026-12-22: CPPD-REQUIRED-001-T2: `fixtures/harness/cases.yml`; the first push from containerdevops (run 51081817604) passed, each fail case on its own finding.
- 2026-12-22: `feature-lint-modules`: every static check of cpp-quality reads the module folders, and an empty list fails (CPPD-MODLINT-001, stricter). Before, heimdallcv's 103 module files were never linted.
- 2026-12-22: **v6.15.0** (`feature-wave15-tools`) gives cppcheck and clang-tidy one unit list and fails a `.tpp` that `HeaderFilterRegex` misses (CPPD-TOOLS-001-T9, stricter), adds the image guard (CPPD-IMGGUARD-001) and the registry sweep in list mode, and pins commondevops v6.30.0 and containerdevops 6.25.0. No image publish.
- 2026-12-22: **v6.14.0** checks `scripts_ref` before the scripts checkout and accepts only a full SHA or a release tag (CI-034, CPPD-REFGUARD-001). cpp-fuzz passes step outcomes through `env:` (CI-037). No image publish.
- 2026-12-22: **v6.13.0** adds `abi_check`, `abi_baseline_ref` and `abi_library` to cpp-quality (`scripts/run-abidiff.sh`, strict CPP-API-011: any ABI change is a finding) and pins the 6.12.0 digest everywhere. No image publish.
- 2026-12-22: **v6.12.0** adds `run_tsan` (cpp-dynamic), `include_cleaner` (cpp-quality) and `property_test_label` (cpp-tests), each with a fixture pair in the self-CI `fixtures` job, and publishes ci-cpp 6.12.0 with abidiff only (no python3-git). cosign verified.
- 2026-12-22: **v6.11.1** writes the 6.11.0 digests into the reusables and docs, moves ci-lint and ci-supply-chain to the commondevops v6.29.0 digests, and turns on `verify_signature` for the six rescans.
- 2026-12-22: **v6.11.0** publishes ci-cpp and ci-cpp-opencv through the containerdevops pipeline (CPPD-PUBSAFE-001, CPPD-BASE-001). Signatures verified with cosign.
- 2026-12-22: **v6.10.0** (`feature-ops-baseline`) moves guardrails and scaffold to 1.23.0 and commondevops to v6.29.0, adopts `ops-repo-ci`, the required job and the security orchestrator, and gives every reusable a per-caller concurrency group (CPPD-GATEFIX-001, CPPD-REQUIRED-001-T1).
- 2026-11-23: **v6.8.0** pins guardrails 1.17.0, scaffold 1.14.0, and containerdevops 6.7.0. CodeQL does not request `security-events: write`. gcc-14-base is `dhi9`.
- 2026-10-28: **v6.3.2** grants `actions: read` on the CodeQL job so `codeql-action/analyze` can read the workflow run. No image republish. Do not move v6.1.0 through v6.3.1.
- 2026-10-28: **v6.3.0** on `fadd4e7` published the images (<https://github.com/pirlruc/cppdevops/actions/runs/40762360977>). Security dispatch <https://github.com/pirlruc/cppdevops/actions/runs/40762499368> succeeded. **v6.3.1** records the 6.3.0 index and linux/amd64 manifests in the reusable defaults and the Hub/GHCR pages. No second publish. Do not move v6.1.0 through v6.3.0.
- 2026-10-28: `feature-v631` grants the Scorecard job `actions: read`, pins commondevops 5.6.2 and containerdevops 6.3.6, adds `cpp-pins`, `cpp-threshold-drift`, `cpp-release`, `cpp-token-audit`, `cpp-doc-verify`, and `cpp-devcontainer`, and moves setuptools to 84.1.0. `templates/ci-quality.yml` drops `scripts_ref` on `cpp-infra` and grants `packages: read` plus `actions: read` on security. Merged as pull request 166.
- 2026-10-28: Dependabot pull requests pass `DEPENDABOT_GITHUB_TOKEN` to scaffold and doc verify. Actions runs pass `COMMONDEVOPS_READ_TOKEN`. Pull request 163 proved the Actions path (`scaffold / verify` and `docs / verify`). Pull request 154 then ran `scaffold / verify` on Dependabot, including the private commondevops checkout, and merged as `d72bea6`. The pinned `common-doc-verify` job still skips Dependabot, so `docs / verify` did not start. Threshold drift still skips Dependabot and still uses `GUARDRAILS_READ_TOKEN`.
- 2026-10-28: commondevops callers pin 5.5.3 (`c8ab717`). `scripts_ref` matches. Job containers pass the 5.5.0 linux/amd64 manifests (`ci-lint` `4d96a023…`, `ci-supply-chain` Debian `b43eb3a9…`) and do not forward `checkout_token`. That PAT is the registry password and cannot see the package. `github.token` can. Library repos stay on `c4309e56` until each one is on those allow lists (CPPD-PKG-001). Do not move v6.1.0 through v6.2.2. No image republish.
- 2026-10-28: CPPD-PKG-001 records that the nine library repos need `ci-lint` and `ci-supply-chain` pull before they move from `c4309e56` to v6.2.2. Merged as `97e917e`. Do not move v6.2.2.
- 2026-10-27: **v6.2.1** on `936f4fd` published the images. v6.2.0 did not. linux/amd64 ci-cpp is `sha256:88fd10cb4cf754f190f565f14667fc5eef8cd933326fe2daa84ed0479709f19a`. Digest write-back is pull request 157 and should be an annotated tag v6.2.2 with no release. Do not move `v6.2.0` or `v6.2.1`.
- 2026-10-24: **v6.1.0** on `3c1fdb60` (PR 150). Image tags are `6.1.0`. Issue #87 is closed. Hub pages still name 6.0.0. Debian owns the unsuffixed `ci-cpp` tags.
- 2026-10-23: **v6.0.2** — guardrails 1.13.1. Hub Overview push when `docs/docker-hub*.md` changes. Tag only. No GitHub Release.
- 2026-10-23: Hub Overview dispatch for `ci-cpp`, `ci-cpp-ubuntu`, `ci-cpp-vcpkg`, and `ci-cpp-opencv`. It does not republish images.
- 2026-10-23: v6.0.1 records the 6.0.0 `linux/amd64` manifests. No GitHub Release. Publish run <https://github.com/pirlruc/cppdevops/actions/runs/39919054101>. CPPD-SCAN-001 stays open.
- 2026-10-23: doc coverage is the Clang AST. coverxygen is removed. `-Wdocumentation` fails quality and test builds. Ubuntu Dependabot ignores `>= 24.10`. CPP-BUILD-004 deviation dropped against guardrails 1.12.0.
- 2026-10-02: spike. Hello-world `-stdlib=libc++ -fsanitize=address,undefined`
  passes on Debian Clang 18.1.8 and Alpine Clang 20.1.8. Ubuntu compile image
  passes without sanitizers. Alpine Clang 18 cannot compile libc++ 22.
  edda-cpp configure identifies Clang 18.1.8 and stops on jsoncpp, which the
  image does not ship (the Ubuntu image did not either).
- 2026-10-02: ci-cpp analysis is Debian 13 Clang 18. Alpine is Clang 20 because
  libc++ 22 does not compile with Clang 18. ci-cpp-ubuntu is compile-only.
  CPP-BUILD-004 deviation, review 2027-01-31. Published as 5.0.0; digests
  are pinned in 5.0.1. 5.0.0 has no `-debian` tag and no `latest-alpine`.
- 2026-10-02: CPPD-SCAN-001 local build pins
  `ubuntu:24.04@sha256:a853f94d…` (Created 2026-09-18). Trivy os+library,
  no ignorefile: 168 unfixed HIGH/CRITICAL, all `linux-libc-dev`. The six
  fixable highs from 3.1.0 are absent. CVE-2026-64564 remains. Not published.
- 2026-10-01: **4.0.1** (tag-only) — workflow and rescan pins use ci-cpp 4.0.0
  `sha256:cf40f3bc…`. No GitHub Release, so the image is not republished.
- 2026-10-01: **4.0.0** — guardrails **1.9.0**, scaffold **1.8.0**, methodologies
  links **1.8.0**. `scripts_ref` is required cross-repo. commondevops **5.2.6**,
  containerdevops **6.1.0**. ci-cpp stays Ubuntu 24.04 (`008173c2…`, config
  still 2026-09-11) and installs clang-format 23.1.0. `cpp-fuzz.yml` added.
  CI-032 and REL-PUB-004 recorded.
- 2026-09-30: guardrails **1.8.0** / scaffold **1.7.0**. Methodology decision
  links cite **1.6.0** (no methodologies submodule). `ci-cpp` pins apt
  versions, installs cloc, drops hadolint DL3006/DL3008 ignores, and upgrades
  the fixable Scout packages (`linux-libc-dev` 6.8.0-142.142, setuptools
  84.0.0, msgpack 1.2.3, pygments 2.21.0; pip removed). Base digest is
  `ubuntu:24.04@sha256:49675449…` (created 2026-09-11), repeated on both
  stages. `SC-PROV-001` recorded. Unfixed kernel advisories still attach to
  `linux-libc-dev`. Image CI scans language packages only; OS confirmation is
  CPPD-SCAN-001. Refresh this digest before 2026-10-11.
- 2026-09-15: **3.1.2** — re-pin commondevops 5.1.2; check-ci-docker default
  ci-lint 5.1.1 alpine digest; seed `@3.1.2`. Annotated tag only (no GitHub
  Release). Threshold-drift still skips without `GUARDRAILS_READ_TOKEN` (private
  gitlink cannot init with `GITHUB_TOKEN`). Dependabot #79 left open.
- 2026-09-15: **3.1.1** — pin reusable `container:` and published rescan to
  ci-cpp digest `sha256:f42b11bc…` from the 3.1.0 image publish. Annotated tag
  only (no GitHub Release) so CI C++ Image does not rebuild. Quota: leftover
  `container-image-*` artifacts deleted; GHA cache stays `mode=min` via
  containerdevops.
- 2026-09-15: **3.1.0** — containerdevops 5.0.2 GHCR handoff, Hub/Packages docs,
  mobile header TU, pip 26.2.1 pins, checkout_token on dynamic/codeql, token-free
  pins, threshold-drift via `GUARDRAILS_READ_TOKEN` gitlink checkout (not
  `submodules: true`), no clang-format v23.
- 2026-09-14: Tagged **3.0.0** + GitHub Release (`cbb1aeb…`, #75). Seed
  `templates/ci-quality.yml` pins `@3.0.0`.
- 2026-09-14: Guardrails **1.6.0** / scaffold **1.5.0**, commondevops **5.0.0**,
  containerdevops **4.0.0**. Fail-closed threshold reader, Doxyfile generate-or-fail,
  collect-then-fail, `size_class: ci_toolchain`, SC-DEP-004, POSIX CI wrapper.
  Retired DOCKER-PERF-001; kept SC-SIGN-001. Branch `feature-guardrails-16`.
- 2026-09-11: Tagged **2.1.0**. Filed CPPD-PIN-001 (stale non-tag guardrails pin vs 1.6.0).
  CHANGELOG `[2.1.0]` closed over the dive/memcheck/checklist body.
- 2026-09-11: Wave E — `COPY --from=pybuild --chown=1000:1000` (local dive
  **97.11%** vs 95% floor); `cpp-dynamic.yml` memcheck fail-closed (CI-035);
  docs digest-pin and vendored thresholds; published rescan digest-pinned;
  consumer checklist (CI-018 / draupnir / scaffold `@1.0.0` vs 2.1.0).
  CPPD-WF-003 and CPPD-ECO-001 marked done in yaml. Branch `feature-dive-chown`.
- 2026-09-11: Wave 4 — `cppdevops-security.yml` published rescan calls
  `container-published-rescan.yml@3.0.2`; image CI stays on `container-scan.yml`
  at the same SHA. commondevops pin → `75d0faf…` (single SHA). DEP-MECH-001-T2
  Insights limitation recorded; epic marked done in yaml.
- 2026-09-11: accepted copilot ai-reviewer finding filed as CPPD-WF-003 on
  `feature-ai-reviewer-issues` (merged as #52). Wave 3 yaml marks MOBILE-MECH-001,
  AIREV-MECH-001, and DEP-MECH-001 done; GitHub issues still open pending `--update`.

- 2026-10-02: Scorecard and token audit on the Wednesday security workflow.
  zizmor policy is hash-pin. `GUARDRAILS_TOKEN` is step-scoped. Final image
  stages clear setuid. Hub and GHCR docs describe Debian, Alpine, and the
  Ubuntu compile image. 5.0.0 is published. 5.0.0 Debian has no `-debian`
  tag; `ci-cpp-ubuntu` is GHCR-only until the next publish.

- 2026-10-06: CPPD-PERM-001, CPPD-CMAKE-002, CPPD-CACHE-001. Workflow
  permissions match the jobs. `ci-cpp-vcpkg` adds vcpkg without OpenCV.
  Ubuntu 24.04 base digest moved; its created date is still 2026-09-18.
- 2026-10-06: Hub pages record 5.1.2 for `ci-cpp`, `ci-cpp-ubuntu`, and
  `ci-cpp-vcpkg`. `Dockerfile.opencv` builds OpenCV 4.14.0 plus Eigen 3.4.
  That image is local only until the next image release.

- 2026-11-02: `cpp-tests.yml` input `run_ubuntu_compile` defaults to true. Callers that need OpenCV set it false because `ci-cpp-ubuntu` does not ship that library. Quality, tests, docs, dynamic, and CodeQL set `defaults.run.shell` to bash after `on:`, because a default placed above `on:` was ignored and `ci-cpp-opencv` has dash as `/bin/sh`. Doc coverage follows directory symlinks under `include/`. The quality job also sets `shell: bash` in its own `defaults.run`, because that block replaced the workflow shell.

- 2026-11-03: Image consolidation on `feature-image-consolidation`. vcpkg folds into Debian and Alpine `ci-cpp`. `ci-cpp-opencv` gains a uv venv and llvm-cov. `ci-cpp-ubuntu` and `ci-cpp-vcpkg` directories are removed. Do not merge PRs #174 or #169. Do not `workflow_dispatch` with `publish: true`. Publish happens from the 6.4.0 release event. v6.4.1 is the later digest write-back and must not republish.

- 2026-11-03: v6.4.0 published the folded images. v6.4.1 records the linux/amd64 manifests and does not republish. Debian `sha256:3f477649…`, Alpine `sha256:817f7935…`, OpenCV `sha256:5c603b88…`.

*Last updated: 2027-01-02 — release v6.20.0 (PR #296): wave 22 audit fixes (CPPD-AUDIT22-001), the NjordLabs preparation (CPPD-NJORD-001 T1–T3), commondevops v6.36.1 and containerdevops 6.28.0 with the scan upload (CPPD-PIN-004), the curl apt pins (CPPD-APTPIN-001 filed); then v6.20.1 writes the 6.20.0 digests back; next: CPPD-BASEAGE-001 between 2027-01-06 and 2027-01-15, CPPD-NJORD-001-T4 after the transfer.*

*Last updated: 2026-12-23 — wave 21: v6.19.0; next: CPPD-BASEAGE-001 between 2027-01-06 and 2027-01-15.*

*Last updated: 2026-12-22 — v6.16.0: module folders in every static check, harness case file.*

*Last updated: 2026-12-22 — v6.15.0: one lint unit list, `.tpp` header-filter check, image guard, registry sweep (list mode), commondevops v6.30.0 and containerdevops 6.25.0.*

*Last updated: 2026-12-22 — `ci-cpp-image.yml` moved to the containerdevops image pipeline (6.24.1). A release publishes an image only when its folder changed since the last tag that published it. ci-cpp-opencv pins dpkg, login and passwd above the Ubuntu base.*

*Last updated: 2026-12-02 — `cpp-codeql` accepts `vcpkg_max_concurrency`. v6.9.0 remains the published tag.*

*Last updated: 2026-11-23 — v6.8.0. Guardrails 1.17.0. Scaffold 1.14.0. containerdevops 6.7.0.*

*Last updated: 2026-11-03 (v6.4.0 published, v6.4.1 digest write-back).*

*Last updated: 2026-11-04 — filed documentation follow-up epics moved out of guardrails, methodologies, or github-scaffold. Not implemented here.*

*Last updated: 2026-11-20 — cpp-fuzz can install vcpkg and link a libc++ libFuzzer. The system engine is libstdc++ and cannot link ci-cpp-opencv.*

*Last updated: 2026-11-21 — `cpp-registry-verify` takes `runs_on`. Public commondevops and containerdevops checkouts use `github.token`. `GUARDRAILS_READ_TOKEN` stays.*

*Last updated: 2026-11-20 — release digests pin commondevops `07912d8` and pass `scripts_ref`. The older pin checked out this repository and missed `scripts/append-release-digests.sh`.*

*Last updated: 2026-11-24 — Re-enabled the Wednesday security workflow. The last schedule event is 2026-10-28 and it never started a job.*

*Last updated: 2026-11-24 — v6.8.1. Rescans pin ci-cpp 6.8.0. Alpine has an advisory OS scan. No deviations remain.*

*Last updated: 2026-11-07 — v6.5.0 branch. Guardrails 1.15.0. Scaffold 1.12.0. commondevops 6.0.1. containerdevops 6.4.0.*

*Last updated: 2026-11-07 — Scorecard Code-Review, Fuzzing, and CII-Best-Practices stay open. See docs/scorecard-open-checks.md.*

*Last updated: 2026-11-07 — vcpkg is not on the host PATH, so local cpp-registry verify stopped.*

*Last updated: 2026-12-22 — v6.14.0: the scripts_ref guard. Earlier: v6.12.0 and v6.13.0, the CPPD-TOOLS-001 inputs, fixture pairs and abidiff.*
