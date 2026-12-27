# Tasks

## 1. Baseline

- [x] 1.1 Create branch `align-image-and-openspec-kits-scripts-docs-and-specs` from `main` at `c7dc106`, run the checks of design "Check environment" on it, and verify that the results match the "Base `main`" column of design S1-S3 and the known session failures by name.

## 2. Registration hint names every Hull wrapper

- [x] 2.1 Add the Python assertions: `tests/test_build_sh.py`: `import re` and a `WRAPPERS` constant; the hint in `test_linux_x86_64_success_and_recipe_schema`. Run the file and verify that the new assertions fail on the old list.
- [x] 2.2 Add the PowerShell assertions: `tests/build_ps1_tests.ps1`: `$expectedWrappers` after `$buildPs1`, and a new case 'Machine build prints the registration command naming every Hull wrapper' before the summary. Like the other machine cases it runs off Windows: a fake `podman.exe` answers the machine queries and its `machine ssh` writes the recipe that the build would write. Run `tests/build_ps1_tests.ps1` and verify that they fail with "registration hint does not name all seven Hull wrappers".
- [x] 2.3 Set `WRAPPERS` in `build.sh` (line 37) and `$Wrappers` in `build.ps1` (line 35) to `hull-core, hull-amber, hull-cobalt, hull-jade, hull-opal, hull-quartz or hull-slate`; verify that 2.1 and 2.2 pass, that `bash -n build.sh` passes and that PSScriptAnalyzer 1.25.0 reports 0 findings on `build.ps1` and `tests/build_ps1_tests.ps1`.

## 3. README matches hull-core

- [x] 3.1 Add the README test: `TestReadme.test_readme_names_the_hull_machine_and_no_mirror_smoke_tests` in `tests/test_build_sh.py`: the three `hull` commands, no `podman machine stop`, `set` or `start` without `hull` in `README.md`, a help block of `build.ps1` (the text before `#>`) that holds `podman machine set hull --import-native-ca` and not the unnamed form, and no "Mirror smoke tests". Run it and verify that it fails on the current `README.md`.
- [x] 3.2 Edit `README.md` as in the design appendix: the Windows CA sentence (line 139) offers host CA trust in `--hull-install` / `--hull-setup` first and names `hull` in the three manual commands; the "Mirror smoke tests are manual checks outside this gate." sentence (line 212) is removed, and the rest of its paragraph stays. Verify that the README assertions of 3.1 pass, while its `build.ps1` help assertions still fail until 3.3, and that the Markdown check reports no broken link, anchor or table row in `README.md`.
- [x] 3.3 Edit the help of `build.ps1` as in the design appendix, so that it offers host CA trust in `--hull-setup` and names `podman machine set hull --import-native-ca`; verify that the whole test of 3.1 passes and that PSScriptAnalyzer still reports 0 findings.

## 4. Changelog

- [x] 4.1 Add `### Fixed` under `## [Unreleased]` in `CHANGELOG.md` with the entries of the design appendix; verify that `package_kit.py --check-version` prints `powershell-toolchain 1.1.0`, that `--extract-notes 1.1.0` prints the unchanged `1.1.0` notes, and that `test_release.py` passes.

## 5. Integration checks and validation record

- [x] 5.1 Run every check of design "Check environment" on the branch; verify the "Spike (all edits)" column of design S1-S3: the known session failures are the same names as in 1.1, and no other test fails.
- [x] 5.2 Run `package_kit.py --check-version`, `--check-tag v1.1.0`, `--extract-notes 1.1.0` and `--tag v1.1.0 --output-dir <scratch>`, then `sha256sum -c SHA256SUMS` in the output directory; verify both archives pass and hold 9 files.
- [x] 5.3 Verify the scope: `git diff --exit-code main -- VERSION Containerfile tools/machine_lease.py .github/ release.json release-smoke.json tests/smoke.sh` exits 0, and `git diff --stat main` lists only the files of `proposal.md` "Impact" and this change directory.
- [x] 5.4 Run `git diff --check main`, a CRLF and BOM check on `git diff --name-only main`, the Markdown check on `README.md`, `CHANGELOG.md`, `AGENTS.md` and `docs/validation.md`, `python3 -I <workspace>/hull-core/tools/legacy-names.py <kit>`, and `python3 -I tools/update-check.py inventory --repo powershell-toolchain` from hull-core; verify that each reports no finding.
- [x] 5.5 Run `openspec validate align-image-and-openspec-kits-scripts-docs-and-specs --strict`, `openspec validate --all --strict`, and on a copy of `openspec/` `openspec archive align-image-and-openspec-kits-scripts-docs-and-specs --yes` followed by `openspec validate --all --strict`; verify 0 errors and 0 warnings each time.
- [x] 5.6 Add a validation record for this change to `docs/validation.md` (design D7) with the environment, the changes, every check of this group and of groups 1-4 with its result, the unavailable checks of design "Check environment" with their reasons, and the follow-up. The record states that the earlier follow-up on hull-core `tools/powershell.Containerfile` adopting `77715ec065db` is closed by hull-core commit `fc247a6` (2026-12-21, "Refresh PowerShell lint image base to 77715ec065db"). Verify that it names no workstation path and no AI model, and that the Markdown check passes.
- [x] 5.7 Before each commit run `python3 -I .github/scripts/privacy.py staged`, and before handing over run `python3 -I .github/scripts/privacy.py check --ref align-image-and-openspec-kits-scripts-docs-and-specs`; verify that both pass.

## Requirement coverage

- "Registration hint names every Hull wrapper": tasks 2.1-2.3.
- "Operators install the kit from verified releases": existing README sections; 3.2 and the MODIFIED requirements keep smoke tests that need a clone out of the operator steps; 5.1.
- "A kit outside a subdirectory stops with relocation guidance": existing behavior and host tests; 5.1.
- "Windows recipes are published read-only": existing behavior (design D5); Windows run unavailable, recorded in 5.6.
- "Windows host CA commands name the hull machine": tasks 3.1-3.3.

## Workflow follow-up

- Merge the branch locally into `main`; push only when the user asks, then confirm hosted CI `verify` on `x86_64`.
- Archive the change after review, and verify `openspec validate --all --strict` on the archived result.
