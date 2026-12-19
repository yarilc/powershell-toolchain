# Tasks

## 1. Upstream admission

- [ ] 1.1 Recheck the PowerShell kit .NET base image under the family admission policy and record the result in `docs/validation.md`. Verify both MCR platform manifests and use the later available config timestamp. The observed rebuild reaches 36 hours at about 20:27 UTC on December 19. Compare installed packages and evaluate the Ubuntu security fixes under the admission policy. Verify that the entry contains the sources, timestamps, version or digest, and the decision. When the input is held, defer the pin change until a candidate is admitted.

## 2. Pin update and session verification

- [ ] 2.1 Update the MCR base digest in `Containerfile` and the corresponding spec. Refresh the kit validation and changelog evidence. Inspect the input diff and confirm that each changed source, version and digest matches the evidence from task 1.1. Compare the resulting code and records with the delta spec scenarios.
- [ ] 2.2 Run host build tests and `tests/smoke.sh` in the available engine. Check both OCI platform references, PowerShell and PSScriptAnalyzer versions and the image identity in generated recipes. Verify the kit's current docs and changelog reflect the selected input. Apply the existing kit release and smoke procedure at release time. Verify `git diff --check` and that the dated validation entry records the decision, previous and selected pin, supported checks, and reasons for any unavailable checks.

## Follow-up after closure

- Verify the release-candidate archive and offline smoke on both architectures.
