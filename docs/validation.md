# Validation record

## align-image-and-openspec-kits-scripts-docs-and-specs (2026-12-27)

### Environment

- Linux `aarch64`, Python 3.11.2, OpenSpec 2.4.1, rootless Podman without network for the test containers.
- Host unit tests ran in a fresh private `0700` directory under the workspace `.scratch/<topic>/`, with `TMPDIR`, `HULL_TEST_TMPDIR`, `POWERSHELL_TOOLCHAIN_TEST_TMPDIR` and `HULL_REFERENCE_DIR=<workspace>/hull-core`.
- PowerShell tests ran offline in `localhost/powershell:1.1.0` (PowerShell 7.6.11, non-root user, read-only kit, private tmpfs); PSScriptAnalyzer 1.25.0 ran through `hull-core/tools/powershell.sh`.

### Changes

- `build.sh` and `build.ps1`: the wrapper list names the seven wrappers in README order.
- `README.md`: the Windows CA sentence offers host CA trust in `--hull-install` / `--hull-setup` first and names `hull` in the manual commands; the mirror-smoke sentence was removed.
- `build.ps1`: comment-based help offers host CA trust in `--hull-setup` and names `podman machine set hull --import-native-ca`.
- `tests/test_build_sh.py` and `tests/build_ps1_tests.ps1`: wrapper-list assertions, the README test and the machine-build registration-hint case.
- `CHANGELOG.md`: three `### Fixed` entries under `## [Unreleased]`.
- `docs/validation.md`: this record. It closes the earlier follow-up on `hull-core` `tools/powershell.Containerfile` adopting base digest `77715ec065db`: `hull-core` commit `fc247a6` (2026-12-21, "Refresh PowerShell lint image base to 77715ec065db") adopted it.

### Verification

| Check | Result |
| --- | --- |
| Task 1.1 baseline on `main` | `tests/test_build_sh.py`: `Ran 13 tests`, `OK`; `test_machine_lease.py`: `20` OK; `test_reference_copy.py`: `2` OK; `test_release.py`: `2` OK; PowerShell: `Summary: 3 passed, 0 failed`; no known session failures. |
| Task 2.1 red: wrapper-list Python assertions | `tests/test_build_sh.py`: `Ran 13 tests`, `FAILED (failures=1)`; `test_linux_x86_64_success_and_recipe_schema` failed on the old list. |
| Task 2.2 red: wrapper-list PowerShell assertions | `Summary: 3 passed, 1 failed`; the new case `Machine build prints the registration command naming every Hull wrapper` failed with `registration hint does not name all seven Hull wrappers`. |
| Task 2.3 green: wrapper list in both scripts | `tests/test_build_sh.py`: `Ran 13 tests`, `OK`; PowerShell: `Summary: 4 passed, 0 failed`; `grep -c hull-opal` reported 1 in each script; `bash -n build.sh` exit 0; PSScriptAnalyzer 1.25.0 exit 0 with 0 findings. |
| Task 3.1 red: README and help test | `tests/test_build_sh.py`: `Ran 14 tests`, `FAILED (failures=4)`; `test_readme_names_the_hull_machine_and_no_mirror_smoke_tests` failed in its three hull-command subtests and on the unnamed Podman command in `README.md`. |
| Task 3.2 green: README edits | `tests/test_build_sh.py`: `Ran 14 tests`, `FAILED (failures=1)`; only the `build.ps1` help assertions of the README test failed; Markdown check on `README.md`: `checked 1 files; problems 0`. |
| Task 3.3 green: `build.ps1` help | `tests/test_build_sh.py`: `Ran 14 tests`, `OK`; PSScriptAnalyzer 1.25.0 exit 0 with 0 findings. |
| Task 4.1: changelog and release metadata | `package_kit.py --check-version` printed `powershell-toolchain 1.1.0`; `--extract-notes 1.1.0` matched the unchanged `1.1.0` notes; `test_release.py`: `Ran 2 tests`, `OK`; `git diff main -- CHANGELOG.md` adds only the `### Fixed` entries between `## [Unreleased]` and `## [1.1.0]`. |
| Task 5.1: full checks on the branch | Host suite: `tests/test_build_sh.py` `Ran 14 tests`, `OK`; `test_machine_lease.py` `20` OK; `test_reference_copy.py` `2` OK; `test_release.py` `2` OK; temp directory empty. PowerShell: `Summary: 4 passed, 0 failed`; PSScriptAnalyzer 0 findings; `bash -n build.sh` exit 0. |
| Task 5.2: `package_kit.py` checks and dry run | `--check-version` printed `powershell-toolchain 1.1.0`; `--check-tag v1.1.0` printed `powershell-toolchain v1.1.0`; `--extract-notes 1.1.0` matched the unchanged notes; dry run printed `Packaged powershell-toolchain-v1.1.0.tar.gz and powershell-toolchain-v1.1.0.zip (9 files)`; `sha256sum -c SHA256SUMS` reported both `OK`. Dry-run digests: tar `ccff2c28256bd86a3186dc182779d887978ed4dff349f1f4edc7c0d4c9379b33`, zip `40cbbabf644d1c09ed868bc15887ab1a589155097f5f1acbd665ecb3a2a72f37`. |
| Task 5.3: scope | `git diff --exit-code main -- VERSION Containerfile tools/machine_lease.py .github/ release.json release-smoke.json tests/smoke.sh` exited 0; `git diff --stat main` lists only `build.sh`, `build.ps1`, `README.md`, `CHANGELOG.md`, `docs/validation.md`, `tests/test_build_sh.py`, `tests/build_ps1_tests.ps1` and the change directory. |
| Task 5.4: text and inventory checks | `git diff --check main` exit 0; CRLF/BOM scan on changed files reported 0 problems; Markdown check on `README.md`, `CHANGELOG.md`, `AGENTS.md` and `docs/validation.md`: `checked 4 files; problems 0`; `legacy-names.py` exit 0 with no output; `update-check.py inventory --repo powershell-toolchain` exit 0 with empty `Inventory gaps` and `Copies that differ`. |
| Task 5.5: OpenSpec validation and archive simulation | `openspec validate align-image-and-openspec-kits-scripts-docs-and-specs --strict`: valid, exit 0; `openspec validate --all --strict`: `Totals: 3 passed, 0 failed (3 items)`, 0 errors and 0 warnings; scratch archive applied `+ 5 added, ~ 0 modified`; post-archive `openspec validate --all --strict`: `Totals: 2 passed, 0 failed (2 items)`, 0 errors and 0 warnings. |
| Record privacy check | The new validation record contains no workstation path, personal detail or model name; the Markdown check passed on it. |
| Task 5.7: privacy checks | `python3 -I .github/scripts/privacy.py staged` exit 0 before each commit; `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-image-and-openspec-kits-scripts-docs-and-specs` exit 0 on implementation commit `cdde9e46f1816a7c4edc98bf99e3b392a074ddc8` and on the final record commit. |

### Unavailable in this session

- **ShellCheck image:** the pinned image `docker.io/koalaman/shellcheck@sha256:f619045892a01fc24fca1f0e496db18fc4f8db6f71bd691d3042ad33bfac6514` is not present in the session engine (`podman image exists` exited 1); `bash -n build.sh` passed instead.
- **markdownlint:** markdownlint is not installed in this session; the relative-link, anchor and GFM table-cell check replaced it and found no problem.
- **Live image builds and Hull session smoke tests:** no live image build or live Hull session with a registered kit is available in this session; the images, recipes and smoke scripts were not changed.
- **Windows PowerShell 5.1, the Windows read-only attribute and a Podman Machine recreation:** these checks need a Windows host, Windows PowerShell 5.1 and a recreated Podman Machine on Windows or macOS; the Linux run covers only the non-Windows paths.

### Follow-up

- Merge the branch locally into `main`; push only when the user asks, then confirm hosted CI `verify` on `x86_64`.
- Archive the change after review, and verify `openspec validate --all --strict` on the archived result.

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
