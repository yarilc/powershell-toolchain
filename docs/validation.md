# Validation record

## Kit pin refresh (2026-12-21)

Maintenance update on branch `refresh-kit-pins` (edit commit `c54c955`),
applying the admitted `.NET 10 runtime-deps` base image refresh from the
family-wide "Kit update check (2026-12-21)" in `hull-core` `docs/validation.md`
and adding `hull-opal` to the wrapper list in `README.md`. Removed the
superseded OpenSpec plan `openspec/changes/refresh-powershell-dotnet-base` per
`define-two-cycle-process`.

### Environment

- Hull session on Linux `aarch64` (Debian 12 runtime image), Python 3.11.2,
  OpenSpec 2.3.0, and a TCP Podman service with live egress enabled to fetch
  the pinned PowerShell/PSSA artifacts and base image for the `aarch64` build.
- PowerShell checks ran offline in `localhost/powershell:1.0.0` (PowerShell
  7.6.11 LTS, PSScriptAnalyzer 1.25.0).
- ShellCheck 0.12.0 ran offline via `hull-core/tools/shellcheck.sh`
  (`docker.io/koalaman/shellcheck@sha256:f619045892a01fc24fca1f0e496db18fc4f8db6f71bd691d3042ad33bfac6514`,
  `linux/amd64` under emulation).

### Admission

Check time: `2026-12-21T16:19Z` (36-hour threshold: `2026-12-20T04:19Z`).

| Input | Previous pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| `mcr.microsoft.com/dotnet/runtime-deps:10.0-noble` | `sha256:b1a0b1e81160` | `77715ec065db` (amd64 `008af12c19b7` 12-18T08:27:19Z, arm64 `03215cec9a7c` 12-18T08:27:24Z; MCR config `created`) | none; carries 19 Ubuntu 24.04 security updates including `USN-9730-1` (glibc), `USN-9755-1` (tar), `USN-9815-1` (dpkg), `USN-9867-1` (shadow), and `USN-9884-1` (Perl) | admit `sha256:77715ec065db6f182bcccc57fe46b35d526b81d31c0bb0ff951ade2d2adcd414` | none |
| PowerShell 7.6 LTS | `v7.6.11` | none (GitHub releases) | none | keep | none |
| PSScriptAnalyzer | `1.25.0` | none (PowerShell Gallery `IsLatestVersion eq true`, 2026-03-20) | none | keep | none |

### Main spec lines updated in place

`openspec/specs/toolchain-image/spec.md`:

- Line 25: `mcr.microsoft.com/dotnet/runtime-deps:10.0-noble` OCI index `sha256:b1a0b1e81160…` -> `sha256:77715ec065db6f182bcccc57fe46b35d526b81d31c0bb0ff951ade2d2adcd414`.
- Line 29: base image pin `sha256:b1a0b1e81160…` -> `sha256:77715ec065db6f182bcccc57fe46b35d526b81d31c0bb0ff951ade2d2adcd414`.

### Verification

Unit tests ran in a `Gemini Hydrogen` subagent from a prepared script with its
own scratch directory and log; the report was verified directly against the
log.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest discover -v -s tests -p 'test_*.py'` | Pass: 37 tests, OK |
| `podman build --network=none` (`aarch64`, SHA-256 verified PowerShell 7.6.11 + PSSA 1.25.0) + `bash tests/smoke.sh` | Pass: `OCI labels OK`, `PowerShell 7.6.11 + PSScriptAnalyzer 1.25.0 + POSIX stub smoke test OK` |
| `hull-core/tools/shellcheck.sh` (ShellCheck 0.12.0, warning level) | Pass: 0 findings |
| PSScriptAnalyzer 1.25.0 (warning/error) on `build.ps1` and `tests/build_ps1_tests.ps1` | Pass: 0 findings |
| `tests/build_ps1_tests.ps1` (PowerShell 7.6.11 on Linux) | Pass: 3 passed, 0 failed |
| `openspec validate --all --strict` | Pass: 2 passed, 0 failed |
| Reproducible packaging dry-run (`package_kit.py` twice + `sha256sum -c` + `cmp SHA256SUMS`), `--check-version`, `--check-tag` | Pass |
| `legacy-names.py`, CRLF check, `git diff --cached --check`, `privacy.py identity`, `privacy.py staged` | Pass |

### Unavailable in this session

- **`x86_64` image build/smoke (QEMU cannot run .NET 10), Windows PowerShell 5.1, and host `--hull-toolchain add`:**
  session is `aarch64` without a Windows host or host wrapper CLI.

### Follow-up

- Merged locally into `main`, awaiting push by the user and confirmation of
  hosted CI `verify` on the pushed commit.
- `hull-core` `tools/powershell.Containerfile` follows this base digest in its
  own follow-up update (tracked in `hull-core` shared memory `open-items.md`).
- Candidate `v1.1.0` packaging and operator smokes on `x86_64` and `aarch64`
  when the user starts the next kit release.

## Release v1.1.0 candidate (2026-12-21)

Release candidate preparation on branch `prepare-v1.1.0` (edit commit
`91791e5`). The previous pin refresh on `main` (`4fa2fe25a397`) passed hosted
GitHub Actions `ci.yml` (`verify`, run `50848655589`, attempt 1).

### Changes

- Bumped `VERSION` from `1.0.0` to `1.1.0`, promoted `## [Unreleased]` in
  `CHANGELOG.md` to `## [1.1.0] - 2026-12-21` with pinned components, and
  updated `Containerfile` (`ARG KIT_VERSION=1.1.0`), `README.md`, and
  `tests/build_ps1_tests.ps1` to `1.1.0`.
- Left `release-smoke.json` unchanged pending operator smoke runs on `x86_64`
  and `aarch64` against the merged candidate commit.

### Verification

Unit tests and metadata/packaging checks ran in a `Gemini Hydrogen` subagent
from a prepared script with its own scratch directory and log; every result
was verified directly against the log.

| Check | Result |
| --- | --- |
| `package_kit.py --check-version`, `--check-tag v1.1.0`, `--extract-notes 1.1.0`, `--report-smoke` | Pass (`powershell-toolchain 1.1.0`, `v1.1.0`; `--report-smoke` notes `release-smoke.json` does not yet record `1.1.0`) |
| Reproducible packaging dry-run (`v1.1.0` x2 + `sha256sum -c` + `cmp SHA256SUMS`, 9 files) | Pass |
| Host unit tests (`test_build_sh` 13, `test_machine_lease` 20, `test_reference_copy` 2, `test_release` 2 including `test_containerfile_kit_version_matches`) | Pass: 37 tests, OK |
| PSScriptAnalyzer 1.25.0 (0 findings) and `tests/build_ps1_tests.ps1` (PowerShell 7.6.11 on Linux) | Pass: 3 passed, 0 failed |
| `openspec validate --all --strict`, `legacy-names.py`, CRLF check, `git diff --check`, `privacy.py` | Pass |

### Follow-up

- Merged locally into `main`, awaiting push and hosted CI `verify` on the
  candidate commit.
- Operator smoke runs on `x86_64` and `aarch64` (`tests/smoke.sh` against
  `localhost/powershell:1.1.0` under Hull `v1.2.0`), then record only
  `release-smoke.json`, push, verify CI, and tag `v1.1.0`.
