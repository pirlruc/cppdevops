# syntax=docker/dockerfile:1
# C++ analysis image on DHI Debian 13. vcpkg is installed in this image.
# Devcontainers stay Ubuntu.
#
# No HEALTHCHECK: short-lived CI toolchain, not a supervised service.
# kics-scan disable=b03a748a-542d-44f4-bb86-9199ab4fd2d5
# Base tag in a comment for DOCKER-BUILD-003: dhi.io/python:3.13-debian13-dev

FROM dhi.io/python:3.13-debian13-dev@sha256:136f82cafe8f7a3897bde8d4bafe661d53d5d959582f6c4185d9867974c27e93 AS pybuild
COPY --from=ghcr.io/astral-sh/uv:0.12.0@sha256:606e70c71c852d03f611b1e56a195d08648507018a7057fab82c4974c4eae105 \
  /uv /usr/local/bin/uv
COPY requirements.txt /tmp/requirements.txt
RUN /usr/local/bin/uv venv /opt/venv --python /usr/bin/python3 \
 && /usr/local/bin/uv pip install --python /opt/venv/bin/python --no-cache --require-hashes \
      -r /tmp/requirements.txt \
 && rm -f /tmp/requirements.txt
RUN find /opt/venv -type d -name '__pycache__' -exec rm -rf {} +

FROM dhi.io/python:3.13-debian13-dev@sha256:136f82cafe8f7a3897bde8d4bafe661d53d5d959582f6c4185d9867974c27e93

LABEL org.opencontainers.image.title="ci-cpp" \
      org.opencontainers.image.description="C++ analysis toolchain: Clang 18, libclang, libc++, CMake, Ninja, vcpkg, cppcheck, clang-tidy, Doxygen, gcovr, lizard, Metrix++, valgrind, abidiff. Debian 13. Non-root 1000:1000, linux/amd64." \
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
    VCPKG_FORCE_SYSTEM_BINARIES=1

USER root
# libclang-rt-18-dev Depends on lib32stdc++6, which conflicts with the DHI
# libc. Extract the deb so the amd64 sanitizer runtimes are present.
# The base image ships an older gcc-14-base. Current clang depends on
# +deb13u0+dhi9, which apt treats as a downgrade of that trio.
# abidiff is copied out of abigail-tools on its own. The package depends
# on python3-git and python3-libarchive-c for abidb and the package
# comparers, which this image does not ship.
# apt-get download writes to the working directory. The base image's is /.
WORKDIR /tmp
ARG VCPKG_COMMIT=434307da09bc05b2c86996dccc8b2351fc0d5d37
ARG VCPKG_SHA256=4198c355178260dd4875a21eb843fb83f81beb7597c7f37a7494779871510cde
RUN apt-get update \
 && apt-get install -y --allow-downgrades --no-install-recommends \
      gcc-14-base=14.2.0-19+deb13u0+dhi9 \
      libgcc-s1=14.2.0-19+deb13u0+dhi9 \
      libstdc++6=14.2.0-19+deb13u0+dhi9 \
      clang-18=1:18.1.8-18+b1 \
      clang-tidy-18=1:18.1.8-18+b1 \
      libc++-18-dev=1:18.1.8-18+b1 \
      libc++abi-18-dev=1:18.1.8-18+b1 \
      libfuzzer-18-dev=1:18.1.8-18+b1 \
      llvm-18=1:18.1.8-18+b1 \
      libclang-18-dev=1:18.1.8-18+b1 \
      cmake=3.31.6-2+deb13u0+dhi0 \
      ninja-build=1.12.1-1 \
      cppcheck=2.17.1-2 \
      valgrind=1:3.24.0-3 \
      doxygen=1.9.8+ds-2.1 \
      git=1:2.47.3-0+deb13u1+dhi4 \
      ca-certificates=20250419+deb13u1+dhi0 \
      curl=8.14.1-2+deb13u7+dhi8 \
      gzip=1.13-1+deb13u1+dhi2 \
      zip=3.0-15+deb13u1+dhi1 \
      unzip=6.0-29+deb13u1+dhi1 \
      pkgconf=1.8.1-4+deb13u0+dhi1 \
      nasm=2.16.03-1 \
      libabigail5=2.6-2 \
 && apt-get download libclang-rt-18-dev=1:18.1.8-18+b1 abigail-tools=2.6-2 \
 && dpkg-deb -x libclang-rt-18-dev_*.deb /tmp/rt \
 && cp -a /tmp/rt/usr/. /usr/ \
 && dpkg-deb -x abigail-tools_*.deb /tmp/abi \
 && install -m 0755 /tmp/abi/usr/bin/abidiff /usr/bin/abidiff \
 && rm -rf /tmp/rt /tmp/abi /tmp/libclang-rt-18-dev_*.deb /tmp/abigail-tools_*.deb /var/lib/apt/lists/* \
 && mkdir -p /usr/local/bin \
 && ln -sf /usr/bin/clang-18 /usr/local/bin/clang \
 && ln -sf /usr/bin/clang++-18 /usr/local/bin/clang++ \
 && ln -sf /usr/bin/clang-tidy-18 /usr/local/bin/clang-tidy \
 && ln -sf /usr/bin/llvm-cov-18 /usr/local/bin/llvm-cov \
 && ln -sf /usr/bin/llvm-profdata-18 /usr/local/bin/llvm-profdata \
 && ln -sf /usr/bin/llvm-symbolizer-18 /usr/local/bin/llvm-symbolizer \
 && if ! awk -F: '$3 == 1000 { found = 1 } END { exit !found }' /etc/passwd; then \
      printf 'ci:x:1000:1000::/home/ci:/bin/sh\n' >> /etc/passwd; \
    fi \
 && if ! awk -F: '$3 == 1000 { found = 1 } END { exit !found }' /etc/group; then \
      printf 'ci:x:1000:\n' >> /etc/group; \
    fi \
 && mkdir -p /home/ci /workspace \
 && chown -R 1000:1000 /workspace /home/ci \
 && curl -fsSL --retry 5 --retry-delay 2 --retry-all-errors -o /tmp/vcpkg.tar.gz \
      "https://github.com/microsoft/vcpkg/archive/${VCPKG_COMMIT}.tar.gz" \
 && printf '%s  %s\n' "${VCPKG_SHA256}" /tmp/vcpkg.tar.gz > /tmp/vcpkg.sha256 \
 && sha256sum -c /tmp/vcpkg.sha256 \
 && tar -xzf /tmp/vcpkg.tar.gz -C /opt \
 && rm -f /tmp/vcpkg.tar.gz \
 && mv "/opt/vcpkg-${VCPKG_COMMIT}" /opt/vcpkg \
 && /opt/vcpkg/bootstrap-vcpkg.sh -disableMetrics \
 && mkdir -p /vcpkg-cache /opt/vcpkg-triplets \
 && chown -R 1000:1000 /opt/vcpkg /vcpkg-cache /opt/vcpkg-triplets

COPY --chown=1000:1000 triplets/x64-linux-libcxx.cmake /opt/vcpkg-triplets/x64-linux-libcxx.cmake
COPY --from=pybuild --chown=1000:1000 /opt/venv /opt/venv

WORKDIR /workspace
RUN find / -xdev -type f \( -perm -4000 -o -perm -2000 \) -exec chmod a-s {} +
USER 1000:1000
ENTRYPOINT []
CMD ["sh"]
