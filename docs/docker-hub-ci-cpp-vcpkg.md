# ci-cpp-vcpkg

Docker Hub no longer has `ghcr.io/pirlruc/ci-cpp-vcpkg`. Pull the 6.3.0 image from GHCR. vcpkg is in `ci-cpp` from 6.4.0.

Stopped at 6.3.0. vcpkg now ships in
[ci-cpp](https://hub.docker.com/r/pirlruc/ci-cpp) (Debian and Alpine). Keep
the 6.3.0 digest below until a caller moves. This name is not rebuilt.

The 6.3.0 image is the Debian analysis image of that release plus vcpkg
`434307da09bc05b2c86996dccc8b2351fc0d5d37`. OpenCV is not installed. Not a
product runtime — no `HEALTHCHECK`.

Analysis tools are documented on [ci-cpp](https://hub.docker.com/r/pirlruc/ci-cpp). OpenCV and
Eigen from the image are [ci-cpp-opencv](https://hub.docker.com/r/pirlruc/ci-cpp-opencv).

## Image

| Item | Value |
|------|--------|
| Docker Hub | removed |
| Architectures | `linux/amd64` |
| User | non-root `1000:1000` |
| Base | `ci-cpp` Debian `sha256:6b71cd22…` plus vcpkg |
| Context | `docker/ci-cpp-vcpkg/` |

### Tags

| Tag | Digest |
|-----|--------|
| `6.3.0` / `latest` | `sha256:7df56682882f2472cd0dd13d9d9148ea7a3f0cdd5140f12014abd4be0ba5cda4` (tag index) |
| `6.3.0` `linux/amd64` (Actions) | `sha256:e551e5f6f6ec5b65bd571fb13c549916fc0ac4e6156c2185f0a8eb5be2a2fe44` |
| `6.2.1` | Previous image. `sha256:81c6b20f05865a90b0ac665b595aad00e7a7f415e2a1845a82e183d3092deef6` (tag index) |
| `6.2.1` `linux/amd64` | `sha256:1fa50525672e1b308fe8adbc7113b59d0a3ebad0946bdefd906a8aa69845d016` |
| `6.0.0` | Previous image. `sha256:b92e65c8144e14922bdc37728fa53fa2d0251dc2fa887b38f03cbc312fced337` (tag index) |
| `6.0.0` `linux/amd64` | `sha256:b8da2259addfb1efcfc60dec396ad2e496a6f5be500016a8341ddc129a37c583` |
| `5.2.0` | Previous image. `sha256:76b9587f04834322dadd318e3ce5d17349e68df990a9575647f7dc6fb7553cde` (tag index) |
| `sha-<git>` | Exact git SHA of the published commit |

Prefer a digest in production. Pin the `linux/amd64` image manifest. A tag
index is not a pullable Actions `container:`.

```bash
docker pull ghcr.io/pirlruc/ci-cpp-vcpkg:6.3.0
docker pull ghcr.io/pirlruc/ci-cpp-vcpkg@sha256:e551e5f6f6ec5b65bd571fb13c549916fc0ac4e6156c2185f0a8eb5be2a2fe44
```

## Quick start

```bash
docker run --rm ghcr.io/pirlruc/ci-cpp-vcpkg:6.3.0 vcpkg version
```

## What is inside

Everything in Debian `ci-cpp`, plus:

| Tool | Role |
|------|------|
| vcpkg `434307da` | Dependency install. `spdlog`, `nlohmann-json`, and `eigen3` install from that baseline (`eigen3` 5.0.1) |
| `x64-linux-libcxx` | Triplet at `/opt/vcpkg-triplets`. `VCPKG_CXX_FLAGS` is `-stdlib=libc++` |
| curl | Present so vcpkg can fetch ports |

Not included: OpenCV. The vcpkg `eigen3` port is Eigen 5, not the Eigen 3.4
headers on `ci-cpp-opencv`.

## License

Apache License 2.0, with its LICENSE and NOTICE in the source. Source: <https://github.com/pirlruc/cppdevops>
