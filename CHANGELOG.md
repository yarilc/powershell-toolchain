# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- The shared release files (`.github/scripts/`, `.github/workflows/` and
  `tests/test_reference_copy.py`) moved from `kit-ref-6` to `kit-ref-9`, which
  follows the monorepo's rename from `hull-core` to `hull`.
- The host tests `tests/test_build_sh.py` and `tests/test_machine_lease.py` use
  `POWERSHELL_TOOLCHAIN_TEST_TMPDIR`, or else `HULL_TEST_TMPDIR`, for their
  temporary directories, and no longer read `AL2023_TOOLCHAIN_TEST_TMPDIR`:
  set the new variable, or `HULL_TEST_TMPDIR`, if you set the old one for this
  kit's tests.

### Fixed

- The registration hint of `build.sh` and `build.ps1` names every Hull
  wrapper, `hull-opal` included, in the order of `README.md`.
- The Windows host CA commands in `README.md` and in the help of `build.ps1`
  name the dedicated `hull` Podman Machine, and the help offers host CA trust
  in `--hull-setup` first.
- `README.md` no longer mentions mirror smoke tests: the kit has none.
- The docstring of `tools/machine_lease.py` and the comment of `build.ps1`
  name `hull` and its guide template `docs/templates/macos.md.tmpl` (section
  "Machine lease for host tools") instead of `hull-core`'s `docs/macos.md`. The
  helper stays identical in `al2023-systemd-toolchain`, `docgen-toolchain` and
  `powershell-toolchain`.
- `README.md` asks for `podman.exe` and WSL on Windows and for Homebrew
  `podman` on macOS instead of Podman Desktop, links the machine lease section
  of `hull`'s guides, lists `--no-register-hint`, and says what to do after the
  Podman Machine is recreated: the image is gone and `--hull-toolchain restore`
  cannot bring it back, so rerun `--hull-setup`, the build script and the
  printed `--hull-toolchain add` command.
- The pin update steps in `README.md` name every file and constant that holds
  each pin, say that CI's `PSScriptAnalyzer` pin comes from `hull`, and end with
  the inventory check. The PowerShell digests are no `Containerfile` default.
- `tests/smoke.sh` checks the PowerShell and `PSScriptAnalyzer` versions at its
  top inside the container instead of repeating them.

## [1.1.0] - 2026-12-21

### Changed

- Updated the pinned `mcr.microsoft.com/dotnet/runtime-deps:10.0-noble` base image digest from `sha256:b1a0b1e81160...` to `sha256:77715ec065db6f182bcccc57fe46b35d526b81d31c0bb0ff951ade2d2adcd414` (Ubuntu 24.04 security updates including glibc, tar, dpkg, shadow and Perl).
- The README now lists all seven Hull wrappers (`hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, `hull-slate`) and installs, upgrades and rolls back the kit from its verified GitHub Release, extracted under `~/kits/` or `C:\Kits\`, instead of a clone of `main`. Cloning, smoke tests and host unit tests moved to the section "Maintainers: working from a clone".
- When the kit has no `tests/` directory to register from, `build.sh` and `build.ps1` now tell the operator to move the kit into a subdirectory such as `~/kits/` or `C:\Kits\`, instead of cloning it again.
- The release packaging (hull-core `kit-ref-4`) refuses a README whose release archive names or download paths name another version than `VERSION`, or that names no archive of `VERSION`.

### Pinned components

- PowerShell `7.6.11` LTS (SHA-256 pinned for `x64` and `arm64`)
- PSScriptAnalyzer `1.25.0` (SHA-256 pinned)
- `.NET 10 runtime-deps` Ubuntu 24.04 base image (`mcr.microsoft.com/dotnet/runtime-deps@sha256:77715ec065db6f182bcccc57fe46b35d526b81d31c0bb0ff951ade2d2adcd414`)

## [1.0.0] - 2026-12-11

### Added

First stable release. Pinned components:

- PowerShell 7.6.11 LTS (SHA-256 pinned)
- PSScriptAnalyzer 1.25.0 (SHA-256 pinned)
- .NET 10 runtime-deps Ubuntu 24.04 base image (digest-pinned)

### Fixed

- On Windows, `build.ps1` publishes each toolchain recipe with the read-only attribute, so `--hull-toolchain add` accepts it under default DrvFS permissions; a rebuild replaces a read-only recipe.

### Release process

- Published as a GitHub Release with reproducible source archives, `SHA256SUMS` and build provenance attestations, gated by kit CI and the operator smoke record `release-smoke.json` (x86_64 and aarch64).
