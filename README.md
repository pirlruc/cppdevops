# cppdevops

[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

Reusable GitHub Actions CI and toolchain image for pirlruc C++ libraries.

Workflows are `workflow_call`. The toolchain image is `ci-cpp`. Library
bootstrap templates live in this repository.

## Workflows

| Workflow | Purpose |
|----------|---------|
| `cpp-quality.yml` | clang-format, clang-tidy, cppcheck, cpplint, lizard, Metrix++ |
| `cpp-tests.yml` | CMake build + CTest + coverage gate; optional benchmark medians against a record |
| `cpp-docs.yml` | Doxygen HTML and Clang AST doc coverage |
| `cpp-security.yml` | Forwards to commondevops secrets-sast + supply-chain (CodeQL in `cpp-codeql.yml`) |
| `cpp-codeql.yml` | CodeQL SAST (in addition to semgrep) |
| `cpp-dynamic.yml` | ASan/UBSan + valgrind memcheck, opt-in TSan |
| `cpp-infra.yml` | Thin caller → `commondevops` `common-infra-lint.yml` |
| `cpp-mobile-matrix.yml` | iOS / Android NDK+Xcode smoke compile (MOBILE-MECH-001) |

Full input/output contract: [`docs/workflows.md`](docs/workflows.md).

## Actions quota mode (CI-TRIGGER-001)

Library thin callers use **`workflow_dispatch` only** so pushes/PRs do not consume
Actions minutes. Re-enable `push`/`pull_request` or label-gated `run-ci` when quota
allows.

### Run CI manually

```bash
# From a library checkout
gh workflow run Quality -f blocking=false
# or via the GitHub Actions UI → Quality → Run workflow
```

### Local quality loop (preferred during quota pressure)

```bash
pre-commit install
pre-commit run --all-files
cmake --preset default -DPIRLRUC_WITH_TESTS=ON && cmake --build build -j && ctest --test-dir build --output-on-failure
```

## Usage (standalone library caller)

```yaml
on:
  workflow_dispatch:
    inputs:
      blocking:
        type: boolean
        default: false

jobs:
  quality:
    uses: pirlruc/cppdevops/.github/workflows/cpp-quality.yml@<sha>
    with:
      library_path: .
      blocking: ${{ inputs.blocking }}
```

Pin `@<sha>` or an annotated tag (`CI-018`). Do not pin `@main`. Consumer
libraries still on `@main` (and draupnir-cpp legacy workflows) follow
[`docs/consumer-checklist.md`](docs/consumer-checklist.md). Advisory mode:
`blocking: false` keeps `continue-on-error` so findings are visible without
failing the workflow during refactor.

## Thresholds

Numeric gates are read from `scripts/cpp.profile.thresholds.yml` (vendored from
the pinned `docs/guardrails/cpp/profile.thresholds.yml` profile; CPPD-WF-001).
CI drift-checks the copy against the submodule (`scripts/check-threshold-drift.sh`).

Reusable `cpp-*` jobs run in
`container: ghcr.io/pirlruc/ci-cpp@sha256:39bc0f3b22c7c8fc36f81b16d9e1b5bce2a45e42db9eb4ea7ed38b27ec5e8b78` with `packages: read` and `container.credentials`.

## Library bootstrap (templates + scripts)

```bash
./scripts/sync-library-tooling.sh /path/to/bor-cpp
./scripts/sync-library-devcontainer.sh /path/to/bor-cpp core bor-cpp
./scripts/generate-doxyfile.sh /path/to/bor-cpp
```

| Path | Role |
|------|------|
| `templates/cpp/` | clang/format/tidy, pre-commit, gitleaks, presets, Doxyfile, scanners |
| `templates/cmake/pirlruc_library.cmake` | Shared CMake helper |
| `scripts/sync-library-tooling.sh` | Copy analysis configs + create-once `ci-quality.yml` |
| `scripts/sync-library-devcontainer.sh` | Standalone devcontainer from template |
| `scripts/generate-doxyfile.sh` | Generate `Doxyfile` from `Doxyfile.in` |

Synced configs include: clang-format/tidy, cpplint, gitleaks, semgrep, Metrix++
(`.metrixpp.yml`), cppcheck suppressions, CodeQL, Syft/Grype/Trivy, ShellCheck,
actionlint.

Issue/PR templates remain in [pirlruc/github-scaffold](https://github.com/pirlruc/github-scaffold).

## Methodology

[GitHub Issue-native ADR](https://github.com/pirlruc/methodologies/tree/1.9.2/github-issue-adr)
— Epic = decision record. Templates: [pirlruc/github-scaffold](https://github.com/pirlruc/github-scaffold).
Quality: pin [pirlruc/guardrails](https://github.com/pirlruc/guardrails) at `docs/guardrails/`.
Deviations: [`docs/guardrail-deviations.yml`](docs/guardrail-deviations.yml) only.

## Documentation

- Workflow contracts: [`docs/workflows.md`](docs/workflows.md)
- Consumer pin: [`docs/consumer-checklist.md`](docs/consumer-checklist.md)
- Changelog: [`CHANGELOG.md`](CHANGELOG.md)

| Image | Docker Hub | GitHub Packages |
|-------|------------|-----------------|
| `ci-cpp` | [`docs/docker-hub-ci-cpp.md`](docs/docker-hub-ci-cpp.md) | [`docs/github-packages-ci-cpp.md`](docs/github-packages-ci-cpp.md) |
| `ci-cpp-ubuntu` (Hub removed, GHCR 6.3.0) | [`docs/docker-hub-ci-cpp-ubuntu.md`](docs/docker-hub-ci-cpp-ubuntu.md) | [`docs/github-packages-ci-cpp-ubuntu.md`](docs/github-packages-ci-cpp-ubuntu.md) |
| `ci-cpp-vcpkg` (Hub removed, GHCR 6.3.0) | [`docs/docker-hub-ci-cpp-vcpkg.md`](docs/docker-hub-ci-cpp-vcpkg.md) | [`docs/github-packages-ci-cpp-vcpkg.md`](docs/github-packages-ci-cpp-vcpkg.md) |
| `ci-cpp-opencv` | [`docs/docker-hub-ci-cpp-opencv.md`](docs/docker-hub-ci-cpp-opencv.md) | [`docs/github-packages-ci-cpp-opencv.md`](docs/github-packages-ci-cpp-opencv.md) |

`ci-cpp-ubuntu` and `ci-cpp-vcpkg` stopped at 6.3.0. Docker Hub no longer has those repositories. The GHCR digests on their pages still resolve. vcpkg is in `ci-cpp` from 6.4.0.

## Review protocol

Changes to reusable workflow bodies affect all libraries — submit as a separate
reviewable changeset.

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
