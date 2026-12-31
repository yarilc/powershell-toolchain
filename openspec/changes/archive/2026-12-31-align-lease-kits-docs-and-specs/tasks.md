# Tasks

Work on the branch `align-lease-kits-docs-and-specs`. The same unit changes `al2023-systemd-toolchain` and `docgen-toolchain` through their own changes of this name. Leave these alone:

- `VERSION` (`1.1.0`);
- the `kit-ref-9` copies (`.github/scripts/package_kit.py`, `.github/scripts/privacy.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `tests/test_reference_copy.py`);
- `AGENTS.md`, `CLAUDE.md`, `Containerfile`, `build.sh`, `release.json` and `release-smoke.json`;
- lines 9-11 of `tests/smoke.sh`.

Run tests with the environment of design D8. Line numbers name passages on `main` at `6b8c3dd`; find each passage by its text.

## 1. Baseline

- [x] 1.1 On `main`, with the environment of design D8, run the host suites, `tests/build_ps1_tests.ps1`, and `tests/smoke.sh` where the image is present. Record each result. Verify that `python3 -I ../hull/tools/update-check.py inventory` exits 0 with empty "Inventory gaps" and "Copies that differ".

## 2. Shared helper and comment

- [x] 2.1 Replace lines 7-9 and 20-22 of `tools/machine_lease.py` with the text of design D1, and nothing else. Verify:
  - `git diff main -- tools/machine_lease.py` changes only docstring lines;
  - no line is longer than 120 characters;
  - `python3 -B -m unittest discover -s tests -p test_machine_lease.py -v` passes.
- [x] 2.2 Change the comment at `build.ps1:117` as design D2 says. Verify that PSScriptAnalyzer at warning level reports nothing for `build.ps1`, and that `grep -n "hull-core docs" build.ps1` prints nothing.

## 3. Host test temporary directory

- [x] 3.1 Red: add the tests of design D6. Verify that they fail on the unchanged modules: `test_machine_lease.py` still reads `AL2023_TOOLCHAIN_TEST_TMPDIR`, and `test_build_sh.py` reads no variable.
- [x] 3.2 Green: make the edits of design D6. Verify:
  - the new tests pass;
  - with only `HULL_TEST_TMPDIR` set to a private directory, both modules pass and leave it empty;
  - `grep -rn "AL2023_TOOLCHAIN_TEST_TMPDIR\|al2023-lease" tests/` prints only the new test that checks the variable is ignored.

## 4. Smoke test pins

- [x] 4.1 Red: add the test class of design D5 to `tests/test_build_sh.py`. Verify that it fails on the unchanged `tests/smoke.sh`, because `run` gets no `--env` value and the script still holds `7.6.11`.
- [x] 4.2 Green: change `tests/smoke.sh` as design D5 says. Verify:
  - the class passes;
  - `bash -n tests/smoke.sh` exits 0;
  - `git diff main -- tests/smoke.sh` leaves lines 9-11 unchanged;
  - `grep -n "7\.6\.11\|1\.25\.0" tests/smoke.sh` prints only lines 9 and 10;
  - where `localhost/powershell:1.1.0` is present, `./tests/smoke.sh` passes against it.

## 5. README

- [x] 5.1 Make the `README.md` edits of design D3 and D4. Verify:
  - `python3 -B -m unittest discover -s tests -p test_build_sh.py -k TestReadme -v` passes;
  - `grep -n "Desktop" README.md` prints nothing (the phrase can wrap across lines);
  - the README names `--no-register-hint`, `POWERSHELL_TOOLCHAIN_TEST_TMPDIR`, `HULL_TEST_TMPDIR` and "Machine lease for host tools";
  - every file and constant that design D4 lists appears in the pin steps, and each of them holds the pin on `git grep`;
  - a Markdown check of `README.md` (relative links, anchors, GFM table rows) reports no problem.

## 6. Records

- [x] 6.1 Add the `### Changed` and `### Fixed` bullets of design D7 under `## [Unreleased]` in `CHANGELOG.md`. Verify that `python3 -I -B .github/scripts/package_kit.py --check-version` prints `powershell-toolchain 1.1.0`, that `--extract-notes 1.1.0` prints the unchanged `1.1.0` notes, and that `git diff main -- CHANGELOG.md` touches only `## [Unreleased]`.
- [x] 6.2 Restructure `docs/validation.md` as design D7 says: sections 2 to 5 now, and section 1 in task 7.4. Take the publication facts from `hull`'s `docs/validation/archive/hull-core.md`, section "Kit release v1.1.0 (2026-12-21)". Take the `kit-ref-9` facts from `git show --stat da82f11` and the merge `6b8c3dd`. Verify that the `## ` headings run newest first, that no history line of the older sections is lost, and that the Markdown check passes.

## 7. Integration

- [x] 7.1 Run every suite of task 1.1 again. Verify the same results as the baseline plus the new tests of groups 3 and 4, and that the temporary directory is empty afterwards.
- [x] 7.2 Run `bash ../hull/tools/shellcheck.sh .` and `bash ../hull/tools/powershell.sh .` where their pinned images are present. Verify 0 findings, or record the check as unavailable with the reason and run `bash -n build.sh tests/smoke.sh` instead.
- [x] 7.3 Run these checks, and verify that each exits 0:
  - `python3 -I -B .github/scripts/package_kit.py --check-tag "v$(cat VERSION)"`, then the packaging dry run with `sha256sum -c SHA256SUMS`;
  - `python3 -I ../hull/tools/legacy-names.py .`, which prints nothing;
  - `python3 -I ../hull/tools/parity.py check block` (from `hull`), which reports this kit aligned;
  - `python3 -I ../hull/tools/update-check.py inventory`, with empty "Inventory gaps" and "Copies that differ";
  - `git diff --check main`;
  - `openspec validate align-lease-kits-docs-and-specs --strict` and `openspec validate --all --strict`, with 0 errors and 0 warnings;
  - `git diff --exit-code main -- VERSION .github/ tests/test_reference_copy.py AGENTS.md CLAUDE.md Containerfile build.sh release.json release-smoke.json`.
- [x] 7.4 Run `cmp` and `sha256sum` on `tools/machine_lease.py` of this kit, `../al2023-systemd-toolchain` and `../docgen-toolchain`, each on its unit branch. Verify that the three files are identical. Then write section 1 of `docs/validation.md` (design D7): every check of groups 1 to 7 with its result, the red and green runs of groups 3 and 4, the helper digest, and each unavailable check with its reason. Write no workstation path, personal detail or model name.
- [x] 7.5 Before each commit, run `python3 -I -B .github/scripts/privacy.py staged`. After the last commit, run `python3 -I .github/scripts/privacy.py check --ref HEAD`. Verify that both exit 0, and record the results.

## Workflow follow-up

- The verifier checks the branch. The archiver syncs the delta into `openspec/specs/`, archives the change and merges with `--no-ff` locally. Nothing is pushed until the user asks; hosted CI then runs the `x86_64` cases.
- Checks that need a Windows host with Windows PowerShell 5.1, a live build in a Podman Machine on macOS or Windows, or a recreated machine run after closure.
- Once this change is merged, `hull`'s shared memory can close the open item on the recreation note, through a `hull` commit outside this unit.
