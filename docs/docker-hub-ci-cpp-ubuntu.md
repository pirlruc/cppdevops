# ci-cpp-ubuntu

Docker Hub no longer has `ghcr.io/pirlruc/ci-cpp-ubuntu`. Pull the 6.3.0 image from GHCR. vcpkg and the current toolchain are in `ci-cpp`.

Stopped at 6.3.0. The compile job that used this image no longer runs.
Keep the 6.3.0 digest below for anything that still pins it. This name is
not rebuilt.

6.3.0 is a compile-only C++ image: Clang 18, libc++, CMake, Ninja, and git
on Ubuntu 24.04. Not a product runtime — no `HEALTHCHECK`.

## Image

| Item | Value |
|------|--------|
| Docker Hub | removed |
| Architectures | `linux/amd64` |
| User | non-root `1000:1000` |
| Base | Ubuntu 24.04 official |
| Context | `docker/ci-cpp-ubuntu/` |

### Tags

Current rows are release 6.3.0. Actions `container:` needs the
`linux/amd64` image manifest. This package is public on GHCR as well.

| Tag | Digest |
|-----|--------|
| `6.3.0` / `latest` | `sha256:c5dc493c2059d61c8da58b001aeedff2ccb35ba28736eba73f3c378e814d06f8` (tag index) |
| `6.3.0` `linux/amd64` (Actions) | `sha256:2a7622d8299d126f127847c09818de867170a3992efead0d1ecd7edd41c2a3d5` |
| `6.2.1` | Previous compile image. `sha256:6c665e574be2fc82223e3c71f201131188c091b15e4238a15e60a1b1a8adaa23` (tag index) |
| `6.2.1` `linux/amd64` | `sha256:5daf9d6151cf791cdc277a9a3b17949471baf9003a755db87b5efec8112fd91a` |
| `6.0.0` | Previous compile image. `sha256:05b8d4a8df645fcdf6ce14e9aefbaf0f213666483d5a12d705b098854d661a1e` (tag index) |
| `6.0.0` `linux/amd64` | `sha256:6334cc671263521da28f2fd032824de84c86e4242e6166fca35174dbd04ed66a` |
| `5.2.0` | Previous compile image. `sha256:cf2464213f9460585846b3fd8e5beb8d77fa8c2774f5f03b0a5e852e4e9de77e` (tag index) |
| `sha-<git>` | Exact git SHA of the published commit |

Prefer a digest in production. `latest` is never the only tag.

```bash
docker pull ghcr.io/pirlruc/ci-cpp-ubuntu:6.3.0
docker pull ghcr.io/pirlruc/ci-cpp-ubuntu@sha256:2a7622d8299d126f127847c09818de867170a3992efead0d1ecd7edd41c2a3d5
```

## Quick start

```bash
docker run --rm -v "$PWD:/workspace:ro" -w /workspace \
  ghcr.io/pirlruc/ci-cpp-ubuntu:6.3.0 \
  clang++ --version
```

## What is inside

| Tool | Role |
|------|------|
| clang / clang++ / libc++ | Compile on Clang 18 |
| cmake / ninja | Configure and build |
| git | Fetch sources |

Not included: clang-tidy, cppcheck, Doxygen, valgrind, vcpkg, OpenCV.

## Vulnerabilities

The Ubuntu compile image is not a like-for-like replacement for the analysis
image. On 5.0.0 the rootfs was 616 MB, with the same unfixed `linux-libc-dev`
highs as the previous Ubuntu analysis image (Trivy 5 CRITICAL / 163 HIGH).

The image stays on Ubuntu 24.04. The Dockerfile pins
`ubuntu:24.04@sha256:24737cef17f4e22b1977df7d9a05e77c4e28b7da5b8911f8d8ccda136bf3573c`.

## License

Apache License 2.0, with its LICENSE and NOTICE in the source. Source: <https://github.com/pirlruc/cppdevops>
