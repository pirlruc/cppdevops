# syntax=docker/dockerfile:1
# OpenCV compile image. OpenCV 4.14.0 is built from the release tarball because
# the vcpkg port lags the 4.x release the vision libraries need. Eigen is the
# distro package so find_package(Eigen3) stays on 3.4. Overlay ports make
# manifest installs reuse those system libraries instead of compiling them.
# vcpkg and the libc++ triplet are copied from the build stage. curl stays in
# the build stage only. Analysis tools live in a hashed uv venv; gcovr is not
# installed from apt.
# No HEALTHCHECK. kics-scan disable=b03a748a-542d-44f4-bb86-9199ab4fd2d5
# Base tag in a comment for DOCKER-BUILD-003: ubuntu:24.04
# Digest created 2026-10-25. Refreshed before the 30-day age gate.

FROM docker.io/library/ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09 AS pybuild
COPY --from=ghcr.io/astral-sh/uv:0.12.0@sha256:606e70c71c852d03f611b1e56a195d08648507018a7057fab82c4974c4eae105 \
  /uv /usr/local/bin/uv
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates=20261130ubuntu0.24.04.1 \
      python3=3.12.3-0ubuntu2.1 \
      python3-venv=3.12.3-0ubuntu2.1 \
 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /tmp/requirements.txt
RUN /usr/local/bin/uv venv /opt/venv --python /usr/bin/python3 \
 && /usr/local/bin/uv pip install --python /opt/venv/bin/python --no-cache --require-hashes \
      -r /tmp/requirements.txt \
 && rm -f /tmp/requirements.txt \
 && find /opt/venv -type d -name '__pycache__' -exec rm -rf {} +

FROM docker.io/library/ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09 AS opencv-build

ENV DEBIAN_FRONTEND=noninteractive \
    OPENCV_VERSION=4.14.0 \
    VCPKG_COMMIT=434307da09bc05b2c86996dccc8b2351fc0d5d37 \
    VCPKG_SHA256=4198c355178260dd4875a21eb843fb83f81beb7597c7f37a7494779871510cde

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates=20261130ubuntu0.24.04.1 \
      clang=1:18.0-59~exp2 \
      cmake=3.28.3-1build7 \
      curl=8.5.0-2ubuntu10.17 \
      git=1:2.43.0-1ubuntu7.5 \
      gzip=1.12-1ubuntu3.2 \
      libc++-dev=1:18.0-59~exp2 \
      libc++abi-dev=1:18.0-59~exp2 \
      libeigen3-dev=3.4.0-4build0.1 \
      libjpeg-turbo8-dev=2.1.5-2ubuntu2 \
      libpng-dev=1.6.43-5ubuntu0.7 \
      nasm=2.16.01-1build1 \
      ninja-build=1.11.1-2 \
      pkg-config=1.8.1-2build1 \
      unzip=6.0-28ubuntu4.1 \
      zip=3.0-13ubuntu0.3 \
      zlib1g-dev=1:1.3.dfsg-3.1ubuntu2.3 \
 && rm -rf /var/lib/apt/lists/*

RUN curl --retry 5 --retry-delay 2 --retry-all-errors -fsSL \
      -o /tmp/opencv.tar.gz \
      "https://github.com/opencv/opencv/archive/refs/tags/${OPENCV_VERSION}.tar.gz" \
 && printf '%s\n' "ee8fb9b30eb60850431b4656447080e3737b56e45719c92b67f245950609f86e  /tmp/opencv.tar.gz" > /tmp/opencv.sha256 \
 && sha256sum -c /tmp/opencv.sha256 \
 && tar -xzf /tmp/opencv.tar.gz -C /tmp \
 && cmake -S "/tmp/opencv-${OPENCV_VERSION}" -B /tmp/opencv-build -G Ninja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_C_COMPILER=clang \
      -DCMAKE_CXX_COMPILER=clang++ \
      -DCMAKE_CXX_FLAGS="-stdlib=libc++" \
      -DCMAKE_EXE_LINKER_FLAGS="-stdlib=libc++" \
      -DCMAKE_SHARED_LINKER_FLAGS="-stdlib=libc++" \
      -DBUILD_LIST=core,imgproc,imgcodecs,calib3d,features2d,flann,photo \
      -DBUILD_TESTS=OFF \
      -DBUILD_PERF_TESTS=OFF \
      -DBUILD_EXAMPLES=OFF \
      -DBUILD_opencv_apps=OFF \
      -DBUILD_DOCS=OFF \
      -DWITH_GTK=OFF \
      -DWITH_FFMPEG=OFF \
      -DWITH_V4L=OFF \
      -DWITH_QT=OFF \
      -DWITH_OPENGL=OFF \
      -DWITH_IPP=OFF \
      -DWITH_EIGEN=OFF \
      -DBUILD_JPEG=OFF \
      -DBUILD_PNG=OFF \
      -DBUILD_ZLIB=OFF \
      -DOPENCV_GENERATE_PKGCONFIG=ON \
 && cmake --build /tmp/opencv-build --target install \
 && rm -rf /tmp/opencv.tar.gz /tmp/opencv-build "/tmp/opencv-${OPENCV_VERSION}"

RUN curl -fsSL --retry 5 --retry-delay 2 --retry-all-errors -o /tmp/vcpkg.tar.gz \
      "https://github.com/microsoft/vcpkg/archive/${VCPKG_COMMIT}.tar.gz" \
 && printf '%s  %s\n' "${VCPKG_SHA256}" /tmp/vcpkg.tar.gz > /tmp/vcpkg.sha256 \
 && sha256sum -c /tmp/vcpkg.sha256 \
 && tar -xzf /tmp/vcpkg.tar.gz -C /opt \
 && rm -f /tmp/vcpkg.tar.gz \
 && mv "/opt/vcpkg-${VCPKG_COMMIT}" /opt/vcpkg \
 && /opt/vcpkg/bootstrap-vcpkg.sh -disableMetrics

FROM docker.io/library/ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09

LABEL org.opencontainers.image.title="ci-cpp-opencv" \
      org.opencontainers.image.description="Compile image: Clang 18, libc++, CMake, Ninja, vcpkg, OpenCV 4.14.0, Eigen 3.4, gcovr, clang-tidy, cppcheck, valgrind. Ubuntu 24.04. Non-root 1000:1000, linux/amd64." \
      org.opencontainers.image.source="https://github.com/pirlruc/cppdevops" \
      org.opencontainers.image.vendor="pirlruc" \
      org.opencontainers.image.licenses="Apache-2.0"

ENV DEBIAN_FRONTEND=noninteractive \
    PATH="/opt/venv/bin:/opt/vcpkg:/usr/local/bin:${PATH}" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    VCPKG_ROOT=/opt/vcpkg \
    VCPKG_DISABLE_METRICS=1 \
    VCPKG_DEFAULT_BINARY_CACHE=/vcpkg-cache \
    VCPKG_DEFAULT_TRIPLET=x64-linux-libcxx \
    VCPKG_OVERLAY_TRIPLETS=/opt/vcpkg-triplets \
    VCPKG_OVERLAY_PORTS=/opt/vcpkg-overlays

# apt-pins.txt pins login and passwd above the base, which still ships the
# versions with fixed CVEs. The list sits in a file because dockle reads
# "passwd=<version>" in a RUN line as a stored credential (CIS-DI-0010).
RUN --mount=type=bind,source=apt-pins.txt,target=/tmp/apt-pins.txt \
    apt-get update \
 && xargs --arg-file=/tmp/apt-pins.txt apt-get install -y --no-install-recommends \
 && apt-get install -y --no-install-recommends \
      ca-certificates=20261130ubuntu0.24.04.1 \
      clang=1:18.0-59~exp2 \
      cmake=3.28.3-1build7 \
      dpkg=1.22.6ubuntu6.7 \
      git=1:2.43.0-1ubuntu7.5 \
      gzip=1.12-1ubuntu3.2 \
      libc++-dev=1:18.0-59~exp2 \
      libc++abi-dev=1:18.0-59~exp2 \
      libeigen3-dev=3.4.0-4build0.1 \
      libjpeg-turbo8-dev=2.1.5-2ubuntu2 \
      libpng-dev=1.6.43-5ubuntu0.7 \
      nasm=2.16.01-1build1 \
      ninja-build=1.11.1-2 \
      pkg-config=1.8.1-2build1 \
      unzip=6.0-28ubuntu4.1 \
      zip=3.0-13ubuntu0.3 \
      zlib1g-dev=1:1.3.dfsg-3.1ubuntu2.3 \
      python3=3.12.3-0ubuntu2.1 \
      python3-venv=3.12.3-0ubuntu2.1 \
      clang-format=1:18.0-59~exp2 \
      clang-tidy=1:18.0-59~exp2 \
      cppcheck=2.13.0-2ubuntu3 \
      llvm-18=1:18.1.3-1ubuntu1 \
      libclang-rt-18-dev=1:18.1.3-1ubuntu1 \
      valgrind=1:3.22.0-0ubuntu3 \
 && ln -sf /usr/bin/llvm-cov-18 /usr/local/bin/llvm-cov \
 && rm -rf /var/lib/apt/lists/*

COPY --from=pybuild --chown=1000:1000 /opt/venv /opt/venv
COPY --from=opencv-build /usr/local /usr/local
COPY --from=opencv-build --chown=1000:1000 /opt/vcpkg /opt/vcpkg
COPY triplets/ /opt/vcpkg-triplets/
COPY vcpkg-overlays/ /opt/vcpkg-overlays/

RUN ldconfig \
 && if ! awk -F: '$3 == 1000 { found = 1 } END { exit !found }' /etc/group; then \
      groupadd --gid 1000 ci; \
    fi \
 && if ! awk -F: '$3 == 1000 { found = 1 } END { exit !found }' /etc/passwd; then \
      useradd --uid 1000 --gid 1000 --create-home --shell /bin/bash ci; \
    fi \
 && mkdir -p /workspace /vcpkg-cache \
 && chown -R 1000:1000 /workspace /vcpkg-cache /opt/vcpkg-triplets /opt/vcpkg-overlays \
 && find / -xdev -type f \( -perm -4000 -o -perm -2000 \) -exec chmod a-s {} +

WORKDIR /workspace
USER 1000:1000
ENTRYPOINT []
CMD ["bash"]
