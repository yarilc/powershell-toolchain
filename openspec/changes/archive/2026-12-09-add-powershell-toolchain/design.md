# Design

## Context

See `proposal.md` for motivation and scope. `powershell-toolchain` follows the established standalone image-only toolchain kit architecture used by `docgen-toolchain` and `al2023-systemd-toolchain`:
- Operators keep the kit and generated recipes outside sandbox workspaces on the host, where network access is permitted for builds.
- On macOS and Windows, wrappers run inside a dedicated rootless Podman Machine (`hull`); local images registered via `--hull-toolchain add` must exist in that machine's rootless engine, so `build.sh` (Darwin) and `build.ps1` (Windows) join the shared machine lease and delegate the Linux build via `podman machine ssh`.
- Once registered, the image lives read-only in `/toolchains/.images` and is immediately visible to `podman` inside offline sandbox sessions via the session container engine.

### Pre-design Registry Spike (2026-12-09)

- **Question**: Is `mcr.microsoft.com/powershell@sha256:663a172849444279d8e7b50e19977b6e42380eae6856bdc8931ca08e2e03e92a` (pinned in `hull-core/tools/powershell.Containerfile`) a multi-arch OCI index covering both `linux/amd64` and `linux/arm64`, and what current PowerShell LTS and `.NET` runtime-deps images exist for both architectures?
- **Environment**: Linux `aarch64` session with HTTPS access to `mcr.microsoft.com`, `github.com`, and `www.powershellgallery.com`.
- **Commands**:
  - `curl` manifest inspection on `mcr.microsoft.com/v2/powershell/manifests/sha256:663a1728...` and `tags/list`
  - `mcr.microsoft.com/v2/dotnet/runtime-deps/manifests/10.0-noble`
  - `https://github.com/PowerShell/PowerShell/releases/download/v7.6.11/hashes.sha256`
  - `https://www.powershellgallery.com/api/v2/package/PSScriptAnalyzer/1.24.0`
- **Results**:
  - `mcr.microsoft.com/powershell@sha256:663a1728...` (`lts-ubuntu-22.04`, PowerShell `7.4.7`) is single-arch `linux/amd64` only.
  - `mcr.microsoft.com/powershell` has no stable tags newer than `7.4.7`/`7.5.0` (Jan 2025); `7.4` LTS reached EOL in Nov 2026.
  - `mcr.microsoft.com/dotnet/runtime-deps:10.0-noble` is an official multi-arch OCI index (`sha256:b1a0b1e8116082810ca5962a25a5fbbbc5c1254562305454f6747122dbf25545`) covering `linux/amd64`, `linux/arm`, and `linux/arm64` on Ubuntu 24.04 Noble with `.NET 10` runtime dependencies (`libicu`, `libssl`, `ca-certificates`, coreutils) preinstalled.
  - PowerShell `7.6.11` LTS (released `2026-12-08`) publishes official Linux tarballs with SHA-256 checksums:
    - `powershell-7.6.11-linux-x64.tar.gz`: `8c0150127a24e1d2058b725d205fde9c64217934f9ff7bb1b5e14ccc68a2d798`
    - `powershell-7.6.11-linux-arm64.tar.gz`: `92e565d57588b625d3f086b94101bc5b1250cc22d07f50b02b1f7313fee7ebb0`
  - `PSScriptAnalyzer` `1.24.0` from PowerShell Gallery matches the SHA-256 pinned in `hull-core` CI: `e86c97d44bb1bc8a1de35e753b85ea1d938f6f9f881639a181507e079bca4556` (14,619,371 bytes).

## Goals / Non-Goals

**Goals:**
- Single multi-arch base image digest (`linux/amd64` + `linux/arm64`) on Ubuntu 24.04 matching GitHub Actions `ubuntu-24.04`.
- Reproducible installation of pinned PowerShell `7.6.11` LTS and `PSScriptAnalyzer` `1.24.0` with double SHA-256 verification and `--network=none` container build.
- Parity with sibling Hull image kits (`docgen-toolchain`, `al2023-systemd-toolchain`): `build.sh`, `build.ps1`, `tools/machine_lease.py`, strict engine/SELinux/path checks, atomic outside-kit schema 2 recipe generation, and offline unit tests.

**Non-Goals:**
- Installing Pester or other PowerShell Gallery modules (Hull's PowerShell tests use plain PowerShell assertions without Pester).
- Publishing images to a container registry (operators build locally and register via `--hull-toolchain add`).
- Packaging ShellCheck in this repository (ShellCheck is an independent upstream OCI image).
- Modifying `hull-core` in this repository (integration is handled by a companion change in `hull-core`).

## Decisions

### 1. Base image and PowerShell installation (`dotnet/runtime-deps:10.0-noble` + GitHub tarball)
Use `mcr.microsoft.com/dotnet/runtime-deps@sha256:b1a0b1e8116082810ca5962a25a5fbbbc5c1254562305454f6747122dbf25545` (Ubuntu 24.04 Noble, multi-arch `amd64` + `arm64`) and extract the architecture-matched official `powershell-7.6.11-linux-{x64,arm64}.tar.gz` into `/opt/microsoft/powershell/7` with `/usr/bin/pwsh` symlinked.
- **Why**: Avoids single-arch `amd64` MCR PowerShell tags, avoids EOL PowerShell 7.4, requires zero `apt-get` calls (so no APT snapshot maintenance), and matches the `ubuntu-24.04` OS of GitHub Actions CI.
- **Alternative rejected**: Per-arch `mcr.microsoft.com/powershell` Azure Linux 3.0 tags (`lts-7.4-azurelinux-3.0{,-arm64}`), which are frozen at EOL PowerShell 7.4.7 (Jan 2025) and differ from CI's Ubuntu 24.04 userland.

### 2. Host-side verified downloads + `--network=none` container build
`build.sh` creates a private `0700` temporary build context directory (labeled `container_file_t:s0` on SELinux-enforcing hosts when needed, and cleaned up on `EXIT`/`INT`/`TERM`/`HUP`), downloads `powershell-7.6.11-linux-<arch>.tar.gz` and `PSScriptAnalyzer.1.24.0.nupkg` using `curl --proto '=https'` (honoring `--ca-bundle`), verifies both SHA-256 digests with `sha256sum --check`, copies `Containerfile` and `VERSION` into the context (or passes `--file`), and runs `podman build --network=none`. Inside `Containerfile`, a `RUN` step verifies both SHA-256 digests a second time before extraction, installs `pwsh` and `PSScriptAnalyzer`, removes both archives in the same layer, and runs `Import-Module PSScriptAnalyzer -RequiredVersion 1.24.0` + a smoke `Invoke-ScriptAnalyzer` invocation.
- **Why**: Zero network access during `podman build`, zero CA secrets ever mounted into container layers, and defense-in-depth SHA-256 verification.
- **Alternative rejected**: Downloading inside `Containerfile` with `--secret id=build-ca`, which adds unnecessary CA-staging complexity inside the image build when only two static HTTPS files are needed.

### 3. Toolchain naming, versioning, and recipe shape
- `VERSION`: `1.0.0`
- Toolchain name: `powershell`
- Image reference: `localhost/powershell:1.0.0`
- Recipe path: `${XDG_CONFIG_HOME:-$HOME/.config}/powershell-toolchain/powershell-1.0.0.json` on Linux/WSL2/macOS, `%LOCALAPPDATA%\powershell-toolchain\powershell-1.0.0.json` on Windows.
- Schema 2 image-only recipe (`default: false`, no `sources`/`path`/`env`), with offline `check`:
  ```json
  ["podman", "run", "--rm", "--network=none", "--pull=never", "localhost/powershell:1.0.0", "pwsh", "-NoProfile", "-NonInteractive", "-Command", "$ErrorActionPreference='Stop'; Import-Module PSScriptAnalyzer -RequiredVersion 1.24.0; $null = Invoke-ScriptAnalyzer -ScriptDefinition 'Write-Output 1' -Severity Warning,Error"]
  ```
- OCI labels:
  - `org.opencontainers.image.title="powershell"`
  - `org.opencontainers.image.version="${KIT_VERSION}"`
  - `org.opencontainers.image.base.name="mcr.microsoft.com/dotnet/runtime-deps:10.0-noble"`
  - `org.opencontainers.image.base.digest="${BASE_DIGEST}"`
  - `io.github.yarilc.powershell-toolchain.powershell-version="${POWERSHELL_VERSION}"`
  - `io.github.yarilc.powershell-toolchain.pssa-version="${PSSA_VERSION}"`
- **Why**: Matches `docgen-toolchain` and `al2023-systemd-toolchain` conventions verbatim, keeps notes within Hull's limits (<=10 notes, <=300 chars each), and gives downstream tools (`hull-core/tools/powershell.sh`) a clean, inspectable image in `/toolchains/index.json`.

### 4. Shared machine lease on macOS and Windows
Reuse the same `tools/machine_lease.py` (for macOS `build.sh`) and Windows PowerShell lease logic (in `build.ps1`) established in `docgen-toolchain` and `al2023-systemd-toolchain`, honoring `HULL_CORE_MACOS_MACHINE` / `HULL_CORE_WINDOWS_MACHINE` (default `hull`), refusing other running machines, and keeping `build.ps1` ASCII-only for Windows PowerShell 5.1 compatibility.

### 5. Architecture handling
`build.sh` auto-detects the host Linux architecture via `uname -m` (`x86_64`/`amd64` -> `x64`, `aarch64`/`arm64` -> `arm64`) and refuses unsupported architectures before any network call. No `--arch` cross-build flag is needed because local Podman builds target the native architecture of the host or `hull` machine.

## Risks / Trade-offs

- **[PowerShell 7.6 vs 7.4 behavior differences]** → Mitigation: GitHub Actions `ubuntu-24.04` runs modern PowerShell 7 and `PSScriptAnalyzer` `1.24.0` is pinned identically; `tests/smoke.sh` and `hull-core/tests/windows/shim_tests.ps1` validate compatibility end-to-end.
- **[`Expand-Archive` vs `.NET ZipFile` for `.nupkg`]** → Mitigation: NuGet `.nupkg` files are standard ZIP archives, but `Expand-Archive` refuses `.nupkg` extensions in some PowerShell versions unless renamed to `.zip` or extracted via `[System.IO.Compression.ZipFile]::ExtractToDirectory()`. Using `Add-Type -AssemblyName System.IO.Compression.FileSystem` and `[System.IO.Compression.ZipFile]::ExtractToDirectory($pkg, $dest)` in `Containerfile` works regardless of filename extension.
- **[GitHub Releases or PowerShell Gallery TLS behind corporate proxy]** → Mitigation: `build.sh` supports `--ca-bundle FILE` passed to `curl --cacert` (and on macOS/Windows the `hull` machine's system CA bundle includes imported native CAs when configured).
- **[First live container build cannot run inside offline sandbox session]** → Mitigation: All host script logic (`build.sh`, `machine_lease.py`, recipe generation, error handling, `build.ps1`) is thoroughly tested offline with fake `podman`/`curl` stubs in `tests/`; live build + registration + `tests/smoke.sh` on host (`aarch64` macOS, `x86_64` Linux/WSL2, Windows) are tracked under Follow-up after closure.
