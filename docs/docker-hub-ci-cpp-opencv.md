# ci-cpp-opencv

Ubuntu 24.04 compile image with OpenCV 4.14.0 built from the release tarball
and Eigen 3.4 from `libeigen3-dev`. The same image ships vcpkg, the
`x64-linux-libcxx` triplet, and overlay ports that satisfy `opencv4` and
`eigen3` from the image instead of compiling them. Not a product runtime —
no `HEALTHCHECK`.

vcpkg is bootstrapped in the build stage. curl is not in the final image.
From 6.4.0 the final image also has clang-format, clang-tidy, cppcheck,
valgrind, llvm-cov, and a hashed venv with gcovr, cpplint, lizard, and
Metrix++. The 6.3.0 digest does not have those tools.
[ci-cpp](https://hub.docker.com/r/pirlruc/ci-cpp) is the analysis image.
`ci-cpp-vcpkg` stopped at 6.3.0.

## Image

| Item | Value |
|------|--------|
| Docker Hub | `pirlruc/ci-cpp-opencv` |
| Architectures | `linux/amd64` |
| User | non-root `1000:1000` |
| Base | Ubuntu 24.04 official |
| Context | `docker/ci-cpp-opencv/` |

### Tags

| Tag | Digest |
|-----|--------|
| `6.20.0` / `latest` | `sha256:f59573bf023ac5906ac27fd0329c7b2c66f0b0326e44d33aba2c616392d71a9e` (tag index) |
| `6.20.0` `linux/amd64` (Actions) | `sha256:d9d4ea5288a879a7f09e873aba8b9784c0ce536f72cd3d634d55ed6c9cebc0d3` |
| `6.18.0` | Previous image. `sha256:5d6fe1d356044f680f49751d06f656aa0bb518bf725ea0ff32cf8f031aa1a613` (tag index) |
| `6.18.0` `linux/amd64` | `sha256:9b8cbe3a58662d3bf302d2659f2db3784ba0f3773082a2744685e98d3c23448d` |
| `6.11.0` | Previous image. `sha256:ae84330092cfd9f2b1195a42243c29dc025897458087a0225621f76915da19f4` (tag index) |
| `6.11.0` `linux/amd64` | `sha256:3510716bbadc7819be25f72a46558ae3e0f01ea85d5947558652f31539e13171` |
| `6.10.0` | Previous image. `sha256:7a2b50c45bed41a4c69ad6daf8d32de82c3a6425a83ad8458954160898ae98e8` (tag index) |
| `6.10.0` `linux/amd64` | `sha256:b101d0bcbb98cefdb3f60ff6fbc70773380cf31f64e5f52eda6dce44910c92ee` |
| `6.8.0` | Previous image. `sha256:7733da1f3fcbf536724bc4867076e879bdf3388190155a149a1343170b76c7f2` (tag index) |
| `6.8.0` `linux/amd64` | `sha256:4aafa2849cf86791b8e66dac37ccb7fe0c934195b472f766e2542b06f1e2a845` |
| `6.4.0` | Previous image. `sha256:f7e721a5593987ac9a8e9ae145f4e622ebf8e34355b9dadcbab3154b980468eb` (tag index) |
| `6.4.0` `linux/amd64` | `sha256:5c603b8864c017e82906a2a6c6aa6728a3cc8aba1b8f12c83947d57ed04aa484` |
| `6.3.0` | Previous image, without the analysis tools. `sha256:5b45c9c5a158b7b861f7933aac01d08b110eb0f2b692e02d778c64a054264368` (tag index) |
| `6.3.0` `linux/amd64` | `sha256:42ba66c3c4c1b4f9552d43f11fa6eace05608000434b35e520b79c560dda4773` |
| `6.2.1` | Previous image. `sha256:406fe12b00792678a55b549f082487123bf9fe738200e5b0837a728437a2fb80` (tag index) |
| `6.2.1` `linux/amd64` | `sha256:4185b1185f9a453712eca90935a0c253090caf008c2a1f0582547589a3c82b86` |
| `6.0.0` | Previous image. `sha256:79089fae85e7dd80bf5eb58c337fa84b81d6e5a2d6d28a3a1ea61407b1fb1fe2` (tag index) |
| `6.0.0` `linux/amd64` | `sha256:c167f4b2c3cd19d522992f406ceebabf19922e6bbb05cfa6aec77c9d4416ed23` |
| `5.2.0` | Previous image. `sha256:561316dd5a31b8765f3d6569833ad5fff05bdba42d184a92d11cd4c0c738c42b` (tag index) |
| `sha-<git>` | Exact git SHA of the published commit |

Prefer a digest in production. Pin the `linux/amd64` image manifest. A tag
index is not a pullable Actions `container:`.

```bash
docker pull pirlruc/ci-cpp-opencv:6.20.0
docker pull pirlruc/ci-cpp-opencv@sha256:d9d4ea5288a879a7f09e873aba8b9784c0ce536f72cd3d634d55ed6c9cebc0d3
```

## What is inside

| Tool | Role |
|------|------|
| clang / clang++ / libc++ | Compile on Clang 18 |
| cmake / ninja / git | Configure and build |
| OpenCV 4.14.0 | Modules `core`, `imgproc`, `imgcodecs`, built with libc++. Tarball SHA-256 `ee8fb9b30eb60850431b4656447080e3737b56e45719c92b67f245950609f86e` |
| Eigen 3.4 | `libeigen3-dev`. `WITH_EIGEN=OFF` on the OpenCV build |
| vcpkg `434307da` | `/opt/vcpkg`, triplet `/opt/vcpkg-triplets`, overlays `/opt/vcpkg-overlays` |
| overlay `opencv4` | Empty port. Sets `OpenCV_DIR` to `/usr/local/lib/cmake/opencv4` |
| overlay `eigen3` | Empty port. Sets `Eigen3_DIR` to `/usr/share/eigen3/cmake` |
| gcovr / clang-format / clang-tidy / cppcheck / valgrind / llvm-cov | Present from 6.4.0. The 6.3.0 digest does not include them |

System jpeg, png, and zlib are present. curl is not.

The Ubuntu base is
`ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09`.

## License

Apache License 2.0, with its LICENSE and NOTICE in the source. Source: <https://github.com/pirlruc/cppdevops>
