# ci-cpp-opencv (GitHub Packages)

Ubuntu compile image with OpenCV 4.14.0, Eigen 3.4, and a libc++ vcpkg.
Same contents as [docker-hub-ci-cpp-opencv.md](https://hub.docker.com/r/pirlruc/ci-cpp-opencv).
Not a product runtime — no `HEALTHCHECK`.

## Image

| Item | Value |
|------|--------|
| GHCR | `ghcr.io/pirlruc/ci-cpp-opencv` |
| Architectures | `linux/amd64` |
| User | non-root `1000:1000` |
| Base | Ubuntu 24.04 |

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

Pin the `linux/amd64` image manifest. A tag index pull returns
`manifest unknown`.

## Authentication

If the package is public, anonymous pulls work:

```bash
docker pull ghcr.io/pirlruc/ci-cpp-opencv:6.20.0
```

## License

Apache License 2.0, with its LICENSE and NOTICE in the source. Source: <https://github.com/pirlruc/cppdevops>
