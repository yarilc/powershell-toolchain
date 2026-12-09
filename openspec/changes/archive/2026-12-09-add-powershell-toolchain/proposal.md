# Proposal

## Why

PowerShell static analysis (`PSScriptAnalyzer`) and shim logic tests (`tests/windows/shim_tests.ps1`) in `hull-core` cannot run inside offline sandbox sessions today because no PowerShell + PSScriptAnalyzer image is registered in the shared `/toolchains` library, and `hull-core/tools/powershell.Containerfile` pins an `amd64`-only legacy PowerShell 7.4 image. As a result, PowerShell lint defects (such as unused variables caught by `PSUseDeclaredVarsMoreThanAssignments`) escape local validation and fail only after pushing to GitHub Actions CI.

## What Changes

- Create a standalone, dual-architecture (`x86_64` and `aarch64`) image-only Hull toolchain kit (`powershell-toolchain`) that builds `localhost/powershell:<version>` locally without an image registry.
- Base the image on the pinned multi-arch `mcr.microsoft.com/dotnet/runtime-deps:10.0-noble` OCI index (Ubuntu 24.04, matching GitHub Actions `ubuntu-24.04` with `.NET 10` runtime dependencies preinstalled) and install pinned PowerShell `7.6.11` LTS (`linux-x64` / `linux-arm64`) plus `PSScriptAnalyzer` `1.24.0`, verified by SHA-256 both on the host and inside a `--network=none` container build.
- Provide `build.sh` (Linux, WSL2, and macOS with `hull` Podman Machine delegation via `tools/machine_lease.py`) and `build.ps1` (Windows PowerShell 5.1 and 7 with `hull` machine lease) that build the native image, inspect its exact `sha256:` ID, and atomically write a schema 2 image-only Hull toolchain recipe (`name: "powershell"`, `default: false`) outside the kit directory.
- Provide offline self-check, host unit tests (`tests/test_build_sh.py`, `tests/test_machine_lease.py`, `tests/build_ps1_tests.ps1`, `tests/smoke.sh`), operator documentation (`README.md`), and line-ending/ignore hygiene (`.gitattributes`, `.gitignore`, `.containerignore`).

## Capabilities

### New Capabilities
- `toolchain-image`: Offline, reproducible, dual-architecture (`x86_64`/`aarch64`) PowerShell 7.6 LTS + PSScriptAnalyzer 1.24.0 container image (`localhost/powershell:<version>`) with double SHA-256 verification, OCI metadata labels, and zero build-secret leakage.
- `operator-kit`: Cross-platform operator build scripts (`build.sh` and `build.ps1`), `hull` Podman Machine lease integration, engine/SELinux/CA checks, atomic outside-kit schema 2 toolchain recipe generation, and automated host tests.

### Modified Capabilities

## Impact

- New standalone repository `powershell-toolchain` (kept outside sandbox workspaces on operator hosts, alongside `docgen-toolchain` and `al2023-systemd-toolchain`).
- Enables offline `PSScriptAnalyzer` and PowerShell logic test execution in every Hull wrapper session via the session container engine (`localhost/powershell:<version>`).
- Companion change in `hull-core` (`use-powershell-toolchain-and-fix-pssa`) will integrate `tools/powershell.sh` with this toolchain and document it in `docs/toolchains.md`.
