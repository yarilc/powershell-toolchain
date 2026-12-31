# Validation record

## align-lease-kits-docs-and-specs (2026-12-31)

Maintenance change on branch `align-lease-kits-docs-and-specs`: it aligns the shared machine lease helper, its comments, the README and the test environment of this kit with `hull`, after the rename from `hull-core`. The image, the recipe, the build scripts' behavior and `VERSION` (`1.1.0`) do not change.

### Environment

- Linux `aarch64`, Python 3.11.2, OpenSpec 2.4.1, rootless Podman without network for the test containers.
- Host unit tests ran in a fresh private `0700` directory under the workspace `.scratch/<topic>/`, with `TMPDIR`, `HULL_TEST_TMPDIR` and `POWERSHELL_TOOLCHAIN_TEST_TMPDIR`, and `HULL_REFERENCE_DIR=<workspace>/hull`.
- PowerShell tests ran offline in `localhost/powershell:1.1.0` (PowerShell 7.6.11, non-root user, read-only kit, private tmpfs); PSScriptAnalyzer 1.25.0 ran through `hull/tools/powershell.sh`. `tests/smoke.sh` ran against `localhost/powershell:1.1.0` with `--network=none`.
- The suites ran from prepared scripts that each wrote their own log; every result below was read from those logs.

### Changes

- `tools/machine_lease.py`: the docstring names `hull` and its guide template `docs/templates/macos.md.tmpl` (section "Machine lease for host tools"), and says that the three kits carry the same file. No code line changed.
- `build.ps1`: one comment names `hull` and its template `docs/templates/windows.md.tmpl` instead of `hull-core`'s `docs/windows.md`.
- `tests/test_machine_lease.py` and `tests/test_build_sh.py`: the temporary directory comes from `POWERSHELL_TOOLCHAIN_TEST_TMPDIR`, else `HULL_TEST_TMPDIR`, else the default; `AL2023_TOOLCHAIN_TEST_TMPDIR` is ignored, and tests cover the order, the fallback and the ignored variable.
- `tests/smoke.sh`: the container script reads the PowerShell and `PSScriptAnalyzer` versions from the two variables at the top of the file, passed with `--env`, instead of repeating `7.6.11` and `1.25.0`; a new test class checks it with a fake `podman`.
- `README.md`: prerequisites and leads for macOS and Windows, the lease section of `hull`'s guides, the recreation notes, `--no-register-hint`, the maintainer variables, and pin update steps that name every file and constant of each pin.
- `CHANGELOG.md`: two `### Changed` and four `### Fixed` bullets under `## [Unreleased]`.
- `docs/validation.md`: this section, and the older sections reordered and closed (see below).

### Verification

| Check | Result |
| --- | --- |
| Task 1.1: baseline on `main`, before any edit | Host suite (`discover -s tests -v`): `Ran 38 tests`, `OK`. `tests/build_ps1_tests.ps1`: `Summary: 4 passed, 0 failed`. `tests/smoke.sh`: `OCI labels OK` and `PowerShell 7.6.11 + PSScriptAnalyzer 1.25.0 + POSIX stub smoke test OK`. Inventory exit 0 with empty lists; `parity.py check block` aligned; `legacy-names.py` printed nothing; the packaging dry run listed 9 files and `sha256sum -c` reported `OK`. |
| Task 2.1: helper docstring | `git diff main -- tools/machine_lease.py` changes only docstring lines (7-9 and 20-22); the longest line has 118 characters; `test_machine_lease.py`: `Ran 20 tests`, `OK`. Digest `2b9739c31b8d82965240c5b1689dc0cf7c8fd4074402e80e9ed9d58fc36db764`. |
| Task 2.2: comment | PSScriptAnalyzer at warning level on `build.ps1` (through `hull/tools/powershell.sh`): exit 0, no output; `grep -n "hull-core docs" build.ps1` printed nothing. |
| Task 3.1 red: temporary directory tests | The new tests on the unchanged modules: `Ran 7 tests`, `FAILED (failures=7)`. `test_machine_lease.py` still read `AL2023_TOOLCHAIN_TEST_TMPDIR`, and `test_build_sh.py` read no variable. |
| Task 3.2 green: temporary directory edits | The new tests: `Ran 7 tests`, `OK`. With only `HULL_TEST_TMPDIR` set to a private directory: `test_build_sh.py` `Ran 17 tests`, `OK`, and `test_machine_lease.py` `Ran 24 tests`, `OK`, and the directory was empty afterwards. `grep -rn "AL2023_TOOLCHAIN_TEST_TMPDIR\|al2023-lease" tests/` prints only the two tests that check the variable is ignored, one in each module. |
| Task 4.1 red: smoke test pins | `TestSmokeScript` on the unchanged `tests/smoke.sh`: `Ran 1 test`, `FAILED (failures=4)`. `run` got no `--env` pair for either version, and the container script still held `7.6.11` and `1.25.0`. |
| Task 4.2 green: `tests/smoke.sh` | `TestSmokeScript`: `Ran 1 test`, `OK`; `bash -n tests/smoke.sh` exit 0; the diff against `main` has hunks at lines 39, 43, 53 and 78 only, so lines 9-11 are unchanged; `grep -n "7\.6\.11\|1\.25\.0" tests/smoke.sh` prints only lines 9 and 10; `./tests/smoke.sh` against `localhost/powershell:1.1.0`: `OCI labels OK` and `PowerShell 7.6.11 + PSScriptAnalyzer 1.25.0 + POSIX stub smoke test OK`, exit 0. |
| Task 5.1: README | `TestReadme`: `Ran 2 tests`, `OK`; `grep -n "Desktop" README.md` printed nothing; the README names `--no-register-hint`, `POWERSHELL_TOOLCHAIN_TEST_TMPDIR`, `HULL_TEST_TMPDIR` and "Machine lease for host tools"; a pattern check of the 33 locations that the pin steps name (`Containerfile`, `build.sh`, `tests/smoke.sh`, `tests/test_build_sh.py`, the README, the two specs and the CI workflow) found each pin in each file, 0 missing; Markdown check of `README.md`: `problems 0`. |
| Task 6.1: changelog | `package_kit.py --check-version` printed `powershell-toolchain 1.1.0`; `--extract-notes 1.1.0` matched the notes at the baseline; the diff of `CHANGELOG.md` touches `## [Unreleased]` only. |
| Task 6.2: this record | Sections 2 to 5 restructured as the design says; against the old file, only the heading `## Release v1.1.0 candidate (2026-12-21)` differs, and no other line is lost. Markdown check: `problems 0`. |
| Task 7.1: every suite again | Host suite: `Ran 46 tests`, `OK` (the 38 of the baseline, 4 lease tests, 3 temporary directory tests and 1 smoke test); `tests/build_ps1_tests.ps1`: `Summary: 4 passed, 0 failed`; `tests/smoke.sh`: `OCI labels OK` and the `OK` line of the baseline. The private temporary directory was empty afterwards. |
| Task 7.2: ShellCheck and PSScriptAnalyzer | `bash ../hull/tools/shellcheck.sh .` with the pinned ShellCheck 0.12.0 image: exit 0, no finding. The image was not in the session engine at the start, so it was pulled by its digest for this run; it runs as `linux/amd64` under emulation on this `aarch64` host. A probe script with deliberate faults, run through the same image at warning level, reported SC2045, SC2115 and SC2164 and exited 1, so the exit 0 above is a real result. `bash ../hull/tools/powershell.sh .` (PSScriptAnalyzer 1.25.0 at warning level): exit 0, no output. |
| Task 7.3: packaging | `package_kit.py --check-tag v1.1.0` printed `powershell-toolchain v1.1.0`, exit 0; the packaging dry run listed 9 files, exit 0, and `sha256sum -c SHA256SUMS` reported `OK` for the `.tar.gz` and the `.zip`. |
| Task 7.3: names, parity and inventory | `python3 -I ../hull/tools/legacy-names.py .` exit 0, no output. `python3 -I tools/parity.py check block` from `hull`: exit 0, `block: aligned` and `claude: aligned`. `python3 -I tools/update-check.py inventory` from `hull`: exit 0, with empty "Inventory gaps" and "Copies that differ" lists, as at the baseline. |
| Task 7.3: text and OpenSpec | `git diff --check main` exit 0; `openspec validate align-lease-kits-docs-and-specs --strict`: `Change 'align-lease-kits-docs-and-specs' is valid`; `openspec validate --all --strict`: 0 failed, with 0 errors and 0 warnings. |
| Task 7.3: scope | `git diff --exit-code main -- VERSION .github/ tests/test_reference_copy.py AGENTS.md CLAUDE.md Containerfile build.sh release.json release-smoke.json` exit 0: `VERSION` stays `1.1.0`, and the `kit-ref-9` copies, `AGENTS.md`, `CLAUDE.md` and the image inputs are untouched. |
| Task 7.4: helper identity | `cmp` of `tools/machine_lease.py` against `al2023-systemd-toolchain` and `docgen-toolchain`, each on its unit branch, reported no difference, and `sha256sum` printed `2b9739c31b8d82965240c5b1689dc0cf7c8fd4074402e80e9ed9d58fc36db764` for all three copies. The longest line has 118 characters. |
| Task 7.5: privacy checks | `python3 -I -B .github/scripts/privacy.py staged`: exit 0 before the implementation commit `3b37b34e3063` and before the commit that adds this row; `python3 -I .github/scripts/privacy.py check --ref HEAD`: exit 0 on the implementation commit and on the final commit of the branch. |
| Record privacy check | This section contains no workstation path, personal detail or model name; the Markdown check passed on it. |

### Unavailable in this session

- **Hosted CI on `x86_64`:** nothing was pushed.
- **markdownlint:** markdownlint is not installed in this session; the relative-link, anchor and GFM table-cell check replaced it and found no problem.
- **Live image build:** `./build.sh` downloads PowerShell and `PSScriptAnalyzer` and needs network access, which this session lacks; `tests/smoke.sh` ran against the image that was already built, whose recipe this change does not touch.
- **Windows PowerShell 5.1, the Windows read-only attribute and a live build in a Podman Machine:** these checks need a Windows host with Windows PowerShell 5.1, or a Podman Machine on Windows or macOS; the Linux run covers only the non-Windows paths. The same host is needed to follow the new recreation notes of the README.

### Follow-up

- The verifier checks the branch. The archiver syncs the delta into `openspec/specs/`, archives the change and merges it locally; nothing is pushed until the maintainer asks. Hosted CI then runs the `x86_64` cases.
- Run the Windows and macOS checks listed above after closure.
- Once this change is merged, `hull`'s shared memory can close its open item on the recreation note, through a `hull` commit outside this repository.

## kit-ref-9 adoption and hull rename (2026-12-30)

Maintenance update on branch `adopt-kit-ref-9-and-sync-hull-rename` (edit commit `da82f11`, merged into `main` as `6b8c3dd` on 2026-12-30). It follows the monorepo's rename from `hull-core` to `hull`. `kit-ref-7` and `kit-ref-8` came before it, and this record holds no section for them either.

### Changes

- Propagated `kit-ref-9` (`hull` commit `ca79dca2`) to `.github/scripts/package_kit.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml` and `tests/test_reference_copy.py`.
- Synced the `AGENTS.md` family workspace block.
- Updated the sibling `hull` lookups and the README link, and made the tests assemble `hull-core` in temporary storage for the monorepo cross-validation tests.

`git show --stat da82f11` lists 7 files, 66 insertions, 36 deletions: `.github/scripts/package_kit.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `AGENTS.md`, `README.md`, `tests/test_machine_lease.py`, `tests/test_reference_copy.py`.

### Verification

This record holds no check results of the adoption. The commit message of `da82f11` summarizes the checks that ran then:

- `tests/test_reference_copy.py`: `Ran 2 tests`, OK, 0 skips.
- Unit suite: `Ran 38 tests`, OK, 0 skips.
- `package_kit.py --check-version` and `git diff --check main`: exit 0.

### Follow-up

- `hull`'s shared memory records the eleven toolchain kits pushed at `kit-ref-9`. This record holds no hosted CI result for that push.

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

Done since this section was written: the change was archived (`68e14a5`) and the branch was merged locally into `main` (`2359e99`) on 2026-12-27, and `main` was pushed with `kit-ref-9` (see "kit-ref-9 adoption and hull rename"). The bullets below were open when this section was written.

- Merge the branch locally into `main`; push only when the user asks, then confirm hosted CI `verify` on `x86_64`.
- Archive the change after review, and verify `openspec validate --all --strict` on the archived result.

## Release v1.1.0 (2026-12-21)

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

### Publication

Facts of `hull`'s record "Kit release v1.1.0 (2026-12-21)" in `docs/validation/archive/hull-core.md`:

- **Candidate:** `202ae4178f36`, the commit that the operator smoke ran on.
- **Tagged commit:** `83c4936857f4`, the merge of `release-smoke.json`, the only file changed after the candidate.
- **Smoke:** on 2026-12-21 the operator confirmed every required offline smoke test and optional mirror smoke test of the ten updated toolchains, this kit included, on `x86_64` (Windows 11 with WSL, Podman Machine) and `aarch64` (Apple Silicon macOS, Podman Machine) under Hull `v1.2.0`.
- **Hosted CI:** `ci.yml` on the tagged commit, run `50903593383` (`verify`, attempt 1).
- **Release:** `release.yml` run `50904460906` (attempt 1) published [v1.1.0](https://github.com/yarilc/powershell-toolchain/releases/tag/v1.1.0) with 9 files.
- **Published assets:** the session checked the asset names, the tag, the release notes, the checksums and a byte-identical rebuild on 2026-12-21; the operator then verified the attestation signatures with `tools/verify-published-release.py --kit v1.1.0` for all ten kits.

### Follow-up

Done on 2026-12-21: the operator smoke runs, the `release-smoke.json` record, the push, hosted CI and the `v1.1.0` tag (see "Publication"). The bullets below were open when this section was written.

- Merged locally into `main`, awaiting push and hosted CI `verify` on the
  candidate commit.
- Operator smoke runs on `x86_64` and `aarch64` (`tests/smoke.sh` against
  `localhost/powershell:1.1.0` under Hull `v1.2.0`), then record only
  `release-smoke.json`, push, verify CI, and tag `v1.1.0`.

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

Done since this section was written: the refresh shipped in `v1.1.0` (see "Release v1.1.0"). The bullets below were open when this section was written.

- Merged locally into `main`, awaiting push by the user and confirmation of
  hosted CI `verify` on the pushed commit.
- `hull-core` `tools/powershell.Containerfile` follows this base digest in its
  own follow-up update (tracked in `hull-core` shared memory `open-items.md`).
- Candidate `v1.1.0` packaging and operator smokes on `x86_64` and `aarch64`
  when the user starts the next kit release.
