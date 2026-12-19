# Design

## Context

The build fetches and verifies both architecture-specific PowerShell archives and PSScriptAnalyzer, then installs them into an offline image under the existing build and recipe contract. See `proposal.md` for the affected input.

## Goals / Non-Goals

**Goals**

- Select and verify an admitted release of the PowerShell kit .NET base image.
- Preserve the existing acceptance contracts that the updated input serves.

**Non-Goals**

- Unrelated pin changes or publication outside the existing release procedure.

## Decisions

1. **Admission and evidence.** Use the family update admission policy in `hull-core/docs/propagation.md` before editing the pin. The December 19 availability check is a baseline for review. Record the check time, source publication times, any exclusions, package and advisory findings, and the decision in the owning repository's `docs/validation.md`. Verify both MCR platform manifests and use the later available config timestamp. The observed rebuild reaches 36 hours at about 20:27 UTC on December 19. Compare installed packages and evaluate the Ubuntu security fixes under the admission policy.
2. **Update scope.** Keep Noble and .NET 10, aligning only the pinned multi-architecture base and its OCI metadata. Reinspect the resulting image identity through the normal build path.
3. **Integration and rollout.** Keep the kit version and release-smoke files within the existing release procedure. Verify the changed inputs with the kit's Bash/PowerShell entry points as applicable.

## Risks / Trade-offs

- A base package change can affect module loading or native invocation → verify the kit's offline command and generated recipe with the same package and archive pins.

## Migration Plan

1. Verify the source and artifact identity before selecting the candidate.
2. Stage the scoped changes and run the applicable session checks before treating the candidate as usable.
3. If validation finds a regression, retain the previous pin and record the failure. If a candidate image or kit was already installed for a smoke run, revert to the last verified installation through its existing rollback or registration procedure.

## Upstream Sources

- [Microsoft registry image](https://mcr.microsoft.com/v2/dotnet/runtime-deps/manifests/10.0-noble) and [Ubuntu USN-9730-1](https://ubuntu.com/security/notices/USN-9730-1)
