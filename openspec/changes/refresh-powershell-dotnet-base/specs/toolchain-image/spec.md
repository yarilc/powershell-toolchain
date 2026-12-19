# Spec Delta

## MODIFIED Requirements

### Requirement: Pinned dual-architecture reproducible inputs
Every build for `x86_64` or `aarch64` SHALL start from the pinned multi-arch `mcr.microsoft.com/dotnet/runtime-deps:10.0-noble` OCI index (`sha256:77715ec065db6f182bcccc57fe46b35d526b81d31c0bb0ff951ade2d2adcd414`) and install the pinned PowerShell `7.6.11` archive and `PSScriptAnalyzer` `1.25.0` package. Every archive SHA-256 SHALL be verified on the host and inside the `--network=none` build, failing before tagging on mismatch.

#### Scenario: Multi-arch base OCI index
- **WHEN** a maintainer or operator inspects `Containerfile`
- **THEN** the base image pins the multi-arch `mcr.microsoft.com/dotnet/runtime-deps@sha256:77715ec065db6f182bcccc57fe46b35d526b81d31c0bb0ff951ade2d2adcd414` covering both `linux/amd64` and `linux/arm64`

#### Scenario: Corrupted or altered archive
- **WHEN** either the PowerShell archive or the `PSScriptAnalyzer` package does not match its pinned SHA-256
- **THEN** the build fails naming the mismatched artifact and produces no tagged image
