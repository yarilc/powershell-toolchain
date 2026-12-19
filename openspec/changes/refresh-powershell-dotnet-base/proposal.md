# Proposal

## Why

The newer Noble base carries Ubuntu security updates, including GNU C Library fixes. The existing PowerShell 7.6.11 and PSScriptAnalyzer 1.25.0 pins are current.

## What Changes

- Move the PowerShell kit .NET base image from `dotnet/runtime-deps:10.0-noble` at `b1a0b1e81160` to the admitted index `77715ec065db` or a newer admitted rebuild on the same line, subject to the update admission policy.
- Update the MCR base digest in `Containerfile` and the corresponding spec. Refresh the kit validation and changelog evidence.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `toolchain-image` — Update the recorded dual-architecture .NET 10 Noble base digest.

## Impact

- Affected repository — `powershell-toolchain`. The build fetches and verifies both architecture-specific PowerShell archives and PSScriptAnalyzer, then installs them into an offline image under the existing build and recipe contract.
- Verify the release-candidate archive and offline smoke on both architectures.
