# ci-cpp

Short-lived C++ analysis image. Debian 13 owns the unsuffixed tags (Clang 18,
libc++, CMake, Ninja, vcpkg, cppcheck, clang-tidy/format, Doxygen, gcovr,
lizard, Metrix++, valgrind, abidiff). Alpine 3.24 is the `-alpine` variant (Clang 20,
because Alpine libc++ is LLVM 22) and carries the same vcpkg. Not a product
runtime — no `HEALTHCHECK`. graphviz and cloc are not installed.

`ci-cpp-ubuntu` and `ci-cpp-vcpkg` stopped at 6.3.0. New builds put vcpkg in
this image. OpenCV stays on
[ci-cpp-opencv](https://hub.docker.com/r/pirlruc/ci-cpp-opencv).

## Image

| Item | Value |
|------|--------|
| Docker Hub | `pirlruc/ci-cpp` |
| Architectures | `linux/amd64` |
| User | non-root `1000:1000` |
| Base | Debian 13 via `dhi.io/python` (unsuffixed); Alpine 3.24 (`-alpine`) |
| Context | `docker/ci-cpp/` |

### Tags

Current rows are release 6.20.0. Index digests are the tag. Actions rows are
the `linux/amd64` image manifests. Actions `container:` pins the platform
manifest, not the tag index.

| Tag | Digest |
|-----|--------|
| `6.20.0` / `6.20.0-debian` / `latest` / `latest-debian` | `sha256:4bcbbb0d19c814a03e53735be0696e44baacad5e87c7f7d958e88ec7cd2738dd` (tag index) |
| `6.20.0` `linux/amd64` (Actions) | `sha256:39bc0f3b22c7c8fc36f81b16d9e1b5bce2a45e42db9eb4ea7ed38b27ec5e8b78` |
| `6.20.0-alpine` / `latest-alpine` | `sha256:ed499fb5436454c28790d2e6fa9839671b6f74e8aba0d22ab8e055fed69b6e5a` (tag index) |
| `6.20.0-alpine` `linux/amd64` (Actions) | `sha256:b63ba32f5310266cec341191377e779da4cdc5cdd4514cf2c61a249c7f833f23` |
| `6.18.0` / `6.18.0-debian` | Previous Debian. `sha256:de9798382e4bda0d243bc2e845b85c2be2e6d472482d16bb7335fa9911c2bb6d` (tag index) |
| `6.18.0` `linux/amd64` | `sha256:d46488262b44a9b14b233c25c408a8f54c1a5c7aa26cc3f12472d7c6807c0571` |
| `6.18.0-alpine` | Previous Alpine. `sha256:2a18e7395e4cf56a3336294a0ea15ff8c6f8bf32367fc7e3e502fa6691f0f0cc` (tag index) |
| `6.18.0-alpine` `linux/amd64` | `sha256:80103e11260a427a111e9ab716985df566028ee38d7a45e6c76752c089705bec` |
| `6.12.0` / `6.12.0-debian` | Previous Debian. `sha256:10658fbebbe8c2cadec9b9e152d5c59ca1016caf87360a99d493805656247130` (tag index) |
| `6.12.0` `linux/amd64` | `sha256:4cc3336ec0ab752c27ead41815aa2f09f565756bbe638ac2d3cd9c7d59dd37b4` |
| `6.12.0-alpine` | Previous Alpine. `sha256:f14265bde1dbca29945d396400e0c78c5748d0a793fbf3bf3c85276d4bc3b44a` (tag index) |
| `6.12.0-alpine` `linux/amd64` | `sha256:9dbb7493a6742440e42578c5205dfc03b520fc54b9606e2b12b91840602ca198` |
| `6.11.0` / `6.11.0-debian` | Previous Debian. `sha256:fe9b49f156d71c6432ded532b22c9a875adc3066cae3e7c85ef919e6b1bf4fe9` (tag index) |
| `6.11.0` `linux/amd64` | `sha256:c9d3e625d9f3d5ecf1eac673309a232b3db85854bc5a29ecdab63daf553851c6` |
| `6.11.0-alpine` | Previous Alpine. `sha256:51f80d89f01ca303b5ae58b2ec998283e360f199f0f8ae69d68643eb83bb4625` (tag index) |
| `6.11.0-alpine` `linux/amd64` | `sha256:dfb812cc4775d558c997446b30854aa92b053fb32b14877d581dc450b72900ff` |
| `6.10.0` / `6.10.0-debian` | Previous Debian. `sha256:78630e7738db2b5f4ec8526b228ae4d282ad482a03ff14def83d985712d60d5e` (tag index) |
| `6.10.0` `linux/amd64` | `sha256:857ab632cb335e2548c1305ae7ffc2bdcb444ffafdb0ff913dcd7a049ecd3d49` |
| `6.10.0-alpine` | Previous Alpine. `sha256:fdb43d9da95bec25529ac026e74983f30d02e90231a9f970558301c295c7cfaf` (tag index) |
| `6.10.0-alpine` `linux/amd64` | `sha256:d5b840844cf87c2fa07fb436b9c902e565d8538bdf44ae343e1b7cd37cec0fdd` |
| `6.8.0` / `6.8.0-debian` | Previous Debian. `sha256:e10a4d70f2e27322e2af787a7cf5c0b50d651f50e17e50ce71b9056dd1d28305` (tag index) |
| `6.8.0` `linux/amd64` | `sha256:c805d32471c3d05997922ee7ffdf1f4cf3fc6cfbf09a5eaf4cbbae0639786e84` |
| `6.8.0-alpine` | Previous Alpine. `sha256:d39e93dc20fb688f2ca9fafecf43d0e33d0387fa2672638141803887bbe20bc2` (tag index) |
| `6.8.0-alpine` `linux/amd64` | `sha256:fe26b9e8731a5d47c1b241f60f0d082c44bac4f85874ae3a414a5434f411e815` |
| `6.4.0` / `6.4.0-debian` | Previous Debian. `sha256:49d8078eaab4aab93114b9773dea66d51424849adf86633882cab5e1a75699f9` (tag index) |
| `6.4.0` `linux/amd64` (Actions) | `sha256:3f4776490bcf197fc10983e416443d01f365134df44110c24176f5b2ded09475` |
| `6.4.0-alpine` | Previous Alpine. `sha256:2665aeaa0f9eb9b0a355a1216671724227cf21f5eaa4da7592a0d2f9fc78520d` (tag index) |
| `6.4.0-alpine` `linux/amd64` (Actions) | `sha256:817f79358c86cf4045288f74768901daa2b0f5416807e50ab4a601e8d7a8f331` |
| `6.3.0` / `6.3.0-debian` | Previous Debian, without vcpkg. `sha256:26422f6453e04c72d46792fe6ab70574eeb037f55c1ba31c962ab86cb8a71802` (tag index) |
| `6.3.0` `linux/amd64` (Actions) | `sha256:88d24172b5b6ab74a4276a60bb341c238b072cb57169c690a21c2d2cfbeafbac` |
| `6.2.1` / `6.2.1-debian` | Previous Debian. `sha256:043eab3763325104619dc252ef003d03aa0690545b443858e0c528c1715be0c1` (tag index) |
| `6.2.1` `linux/amd64` | `sha256:88fd10cb4cf754f190f565f14667fc5eef8cd933326fe2daa84ed0479709f19a` |
| `6.0.0` / `6.0.0-debian` | Previous Debian. `sha256:b560e30b94c2b50538f61673bcbd8267403d021b8e4059fecf15817c9f3e4b26` (tag index) |
| `6.0.0` `linux/amd64` | `sha256:32d74a33b346770271e26a640cf7261751285bf4f2095d56fa6658a7f4b61ef1` |
| `6.3.0-alpine` / `latest-alpine` | Previous Alpine, without vcpkg. `sha256:2176dd7427f53691ea0e79710870fee5af31a7ff96c7135367e7b709a27179fb` (tag index) |
| `6.3.0-alpine` `linux/amd64` (Actions) | `sha256:d686e56e013cf560818d9b7df515db78bf8313495155d66cf4125a99db44717b` |
| `6.2.1-alpine` | Previous Alpine. `sha256:e1f4ce03f7645c6e806d2917f77708c320bdcfab580055c946c963d876f50496` (tag index) |
| `6.2.1-alpine` `linux/amd64` | `sha256:7412677a59089bd4556d20a4ee574da73ea3445454c5694ab5b057d509e8a410` |
| `6.0.0-alpine` | Previous Alpine. `sha256:24e40b95d1ddc8d66886e58282799bff197fea723d669f77cd6b70026f8ccea9` (tag index) |
| `6.0.0-alpine` `linux/amd64` | `sha256:ee55ee3368f9c629a650cd89bb44c73e118aa522fe197896e3328e639b61e83f` |
| `5.2.0` / `5.2.0-debian` | Previous Debian analysis. `sha256:94667c573a1fe4a08aa333cd4083a53553d394c34a8d854d12912831b5536cde` (tag index) |
| `5.0.0` | Previous Debian analysis. `sha256:3406477bb7fc730c53df4a28dffa07a9dce5ee6f6830102df1bedc8727973b67` |
| `5.0.0-alpine` | Previous Alpine analysis. `sha256:78103428af883fe259241796d359edd3cfbaefe34e11878760a97c1a9efc2986` |
| `4.0.0` | Previous Ubuntu 24.04 release. `sha256:cf40f3bc99ebe50a286d1e57ac0aa63c28678ef44e65b3a6dbef0c7420afa47f` |
| `sha-<git>` / `sha-<git>-debian` / `sha-<git>-alpine` | Exact git SHA of the published commit |

Debian owns the unsuffixed tags. Prefer a digest in production. `latest` is
never the only tag.

```bash
docker pull pirlruc/ci-cpp:6.20.0
docker pull pirlruc/ci-cpp:6.20.0-alpine
docker pull pirlruc/ci-cpp@sha256:39bc0f3b22c7c8fc36f81b16d9e1b5bce2a45e42db9eb4ea7ed38b27ec5e8b78
```

## Quick start

```bash
docker run --rm -v "$PWD:/workspace:ro" -w /workspace \
  pirlruc/ci-cpp:6.20.0 \
  clang++ --version
```

Hardened local run (read-only workspace mount):

```bash
docker run --rm \
  --read-only \
  --cap-drop ALL \
  --security-opt no-new-privileges \
  --tmpfs /tmp:rw,noexec,nosuid,size=256m \
  -v "$PWD:/workspace:ro" -w /workspace \
  pirlruc/ci-cpp:6.20.0 \
  clang++ --version
```

## What is inside

| Tool | Role |
|------|------|
| clang / clang++ / libc++ | Compile. Debian stays on Clang 18. Alpine is Clang 20 |
| cmake / ninja | Configure and build |
| clang-format 23.1.0 / clang-tidy / cppcheck | Lint |
| gcovr / llvm-cov | Coverage |
| lizard / Metrix++ / Doxygen / libclang | Complexity and API doc coverage |
| valgrind | Dynamic analysis |
| abidiff (libabigail 2.6) | ABI comparison against a previous release. Debian only |
| vcpkg `434307da` | `/opt/vcpkg`. Triplet `x64-linux-libcxx` at `/opt/vcpkg-triplets` |

The 6.3.0 rows do not include vcpkg. 6.4.0 is the first tag that does. Not included: OpenCV and Eigen 3.4. Those stay on `ci-cpp-opencv`.

## Verify a publish

```bash
docker pull pirlruc/ci-cpp@sha256:39bc0f3b22c7c8fc36f81b16d9e1b5bce2a45e42db9eb4ea7ed38b27ec5e8b78
```

Signing runs while the repository is public. It stops if the repository
returns to private on the Free plan (`SC-SIGN-001`). The registry still
stores BuildKit provenance (`mode=max`) and an SBOM.

## Vulnerabilities

Local Trivy (`os,library`, no ignorefile) and Docker Scout, compared with the
previous Ubuntu `ci-cpp` 4.0.0. No HIGH or CRITICAL finding had a fixed version.

| Image | Rootfs | Trivy C/H | Scout |
|-------|--------|-----------|-------|
| 5.0.0 Debian analysis | 1369 MB | 2 / 105, unfixed | 9 packages, 11 highs |
| 5.0.0 Alpine analysis | 1160 MB | 0 / 0 | no vulnerable package |

Debian CRITICAL findings are CVE-2026-6653 (`libxml2`) and CVE-2026-43185
(`linux-libc-dev`), both unfixed. Alpine does not own the unsuffixed tags.

## License

Apache License 2.0, with its LICENSE and NOTICE in the source. Source: <https://github.com/pirlruc/cppdevops>
