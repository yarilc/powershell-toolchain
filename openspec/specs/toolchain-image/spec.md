# toolchain-image Specification

## Purpose

Provide a self-contained, offline, dual-architecture (`x86_64` and `aarch64`) container image with PowerShell 7.6 LTS and PSScriptAnalyzer 1.24.0 so sandbox sessions can run PowerShell static analysis and logic tests without network access.

## Requirements

### Requirement: PowerShell 7.6 LTS and PSScriptAnalyzer runtime
The image SHALL provide PowerShell `7.6.11` LTS (`pwsh` on default `PATH`) and the `PSScriptAnalyzer` module version `1.24.0` installed on the default `PSModulePath` on Ubuntu 24.04 with `.NET 10` runtime dependencies and standard POSIX utilities (`/bin/sh`, `base64`, `tr`, `chmod`, `mkdir`, `cat`).

#### Scenario: PowerShell and PSScriptAnalyzer load offline
- **WHEN** a container of the image runs with `--network=none` and executes `pwsh -NoProfile -NonInteractive -Command 'Import-Module PSScriptAnalyzer -RequiredVersion 1.24.0'`
- **THEN** the command succeeds, reports PowerShell `7.6.11`, and loads `PSScriptAnalyzer` `1.24.0`

#### Scenario: Static analysis catches findings offline
- **WHEN** a container of the image runs `Invoke-ScriptAnalyzer -Severity Warning, Error` with `--network=none` on a script containing an unused variable
- **THEN** `Invoke-ScriptAnalyzer` reports `PSUseDeclaredVarsMoreThanAssignments` naming the variable and line without attempting any network access

#### Scenario: Shim logic tests run with executable container temp storage
- **WHEN** a container of the image runs a PowerShell test script with `--network=none` that writes executable `/bin/sh` stubs using `base64` and `tr` into `/tmp`
- **THEN** the stubs execute cleanly inside the container while a mounted checkout stays read-only

### Requirement: Pinned dual-architecture reproducible inputs
Every build for `x86_64` or `aarch64` SHALL start from the pinned multi-arch `mcr.microsoft.com/dotnet/runtime-deps:10.0-noble` OCI index (`sha256:b1a0b1e8116082810ca5962a25a5fbbbc5c1254562305454f6747122dbf25545`) and install the pinned PowerShell `7.6.11` archive and `PSScriptAnalyzer` `1.24.0` package. Every archive SHA-256 SHALL be verified on the host and inside the `--network=none` build, failing before tagging on mismatch.

#### Scenario: Multi-arch base OCI index
- **WHEN** a maintainer or operator inspects `Containerfile`
- **THEN** the base image pins the multi-arch `mcr.microsoft.com/dotnet/runtime-deps@sha256:b1a0b1e8116082810ca5962a25a5fbbbc5c1254562305454f6747122dbf25545` covering both `linux/amd64` and `linux/arm64`

#### Scenario: Corrupted or altered archive
- **WHEN** either the PowerShell archive or the `PSScriptAnalyzer` package does not match its pinned SHA-256
- **THEN** the build fails naming the mismatched artifact and produces no tagged image

### Requirement: OCI metadata labels and telemetry opt-out
The image SHALL record the kit version, base image digest, PowerShell version, and `PSScriptAnalyzer` version as OCI image labels, and SHALL set `POWERSHELL_TELEMETRY_OPTOUT=1` and `POWERSHELL_UPDATECHECK=Off` in the default container environment so commands never wait on telemetry or update checks offline.

#### Scenario: Operator inspects built image labels
- **WHEN** an operator inspects OCI labels of `localhost/powershell:<version>`
- **THEN** the labels report the kit version, base image digest, PowerShell `7.6.11`, and `PSScriptAnalyzer` `1.24.0`

#### Scenario: Offline execution without update stalls
- **WHEN** `pwsh` runs inside the image with `--network=none`
- **THEN** `POWERSHELL_TELEMETRY_OPTOUT` is `1` and `POWERSHELL_UPDATECHECK` is `Off`

### Requirement: Zero build secrets or temporary archives in layers
The container build SHALL run with `--network=none` after host-side verified downloads, SHALL NOT mount or copy any host CA bundle into the image, and SHALL remove downloaded archive files in the same layer that extracts them.

#### Scenario: Built image contains no leftover archives or CA bundles
- **WHEN** the built image filesystem is inspected after the build
- **THEN** neither `powershell.tar.gz`, `pssa.nupkg`, nor any custom build CA file exists in the image
