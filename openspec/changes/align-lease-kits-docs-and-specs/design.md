# Design

## Context

See `proposal.md` for the motivation. This change is one of three of the same name, in `al2023-systemd-toolchain`, `docgen-toolchain` and `powershell-toolchain`, which together carry out one unit. Every finding was checked against `main` at `6b8c3dd`. The line numbers below are those of that commit; the implementer finds each passage by its text.

| Finding | Evidence |
| --- | --- |
| Shared lease helper | `tools/machine_lease.py` is byte-identical in the three kits (`cmp`). Its docstring, lines 7-9, says "which hull-core documents for host tools in docs/macos.md". Lines 20-22 name `al2023-systemd-toolchain` and `docgen-toolchain` only. The section "Machine lease for host tools" lives in `hull`'s `docs/templates/macos.md.tmpl:53` and `docs/templates/windows.md.tmpl:51` |
| Comment | `build.ps1:117` names `hull-core docs/windows.md` |
| Windows prerequisites | `README.md:98`: "Podman Desktop installed". `hull`'s Windows guide needs `podman.exe` on `PATH` and WSL (`docs/templates/windows.md.tmpl:9`). `--hull-install` is right here: it exists in `hull`'s Windows shim |
| macOS prerequisites | `README.md:69`: "Podman installed". `hull`'s macOS guide recommends Homebrew `podman` (`macos.md.tmpl:9-13`) |
| No recreation note | The README never says what a recreated machine means for the locally built image. `hull`'s toolchain guide says that `restore` cannot bring back a recipe with a local image, which must be built again (`docs/templates/toolchains.md.tmpl:24`). The sibling kits document it (`al2023-systemd-toolchain` spec, "README describes Podman Machine recreation and the hull machine"). `hull`'s shared memory lists this note as open (`openspec/workspace-history/memory/open-items.md`) |
| No lease link | `README.md:92` and `128` say that the builds join the lease, without naming `hull`'s guide section. The sibling READMEs link it |
| `--no-register-hint` | `build.sh:18-20`, `56`, `176`; `build.ps1:422`. The README's Linux options (`README.md:57-60`) list only `--recipe-dir` and `--ca-bundle` |
| Pin update steps | `README.md:189-202`. The steps put `PWSH_SHA256_X64` and `PWSH_SHA256_ARM64` in `Containerfile`, `tests/smoke.sh` and `tests/test_build_sh.py`, and `PSSA_SHA256` in `tests/smoke.sh`. They leave out the README table, the `Containerfile` `FROM` line, the CI pin and the main spec. Design D4 lists where each pin really is |
| Smoke versions | `tests/smoke.sh:9-11` set `EXPECTED_PWSH_VERSION`, `EXPECTED_PSSA_VERSION` and `EXPECTED_BASE_DIGEST`, which `hull`'s `tools/update-inputs.json` reads with `^EXPECTED_..._VERSION="..."$` patterns. The single-quoted container script repeats `7.6.11` (line 43) and `1.25.0` (line 53), and both on line 78 |
| Test temporary directory | `tests/test_machine_lease.py:9`, `108` and `166` name `AL2023_TOOLCHAIN_TEST_TMPDIR`, and line 167 uses the prefix `al2023-lease-`. `tests/test_build_sh.py:31` uses `tempfile.TemporaryDirectory()` with no variable |
| Release status | `docs/validation.md:120-155`, "Release v1.1.0 candidate (2026-12-21)", ends awaiting push, smoke runs and tag. `hull`'s `docs/validation/archive/hull-core.md`, section "Kit release v1.1.0 (2026-12-21)", records the publication: candidate `202ae4178f36`, tagged commit `83c4936857f4`, CI run `50903593383`, release run `50904460906`, 9 files |
| Section order | "Kit pin refresh (2026-12-21)" comes before the later candidate section |
| `kit-ref-9` | `da82f11` (merged in `6b8c3dd`, 2026-12-30) adopted `kit-ref-9`. Neither `docs/validation.md` nor `CHANGELOG.md` records it, nor `kit-ref-7` (`2fc8c86`) and `kit-ref-8` (`dc726af`) |
| Inventory | `python3 -I ../hull/tools/update-check.py inventory` exits 0 with empty "Inventory gaps" and "Copies that differ" |

## Goals / Non-Goals

**Goals:**

- Keep `tools/machine_lease.py` byte-identical across the three kits, with a docstring that names `hull` and all three kits.
- Give this kit the recreation note, lease link and test variables that its siblings have.
- Make the pin steps and the smoke test match the files that hold the pins.
- Keep every current check green.

**Non-Goals:**

- Changing build behavior, the image or any pin.
- Bumping `VERSION`, or editing the `kit-ref-9` copies, `AGENTS.md` or `CLAUDE.md`.
- Changing the `EXPECTED_*` lines of `tests/smoke.sh`, which the inventory reads.
- Renaming `HULL_CORE_MACOS_MACHINE`, `HULL_CORE_WINDOWS_MACHINE` or the `hull-core` wrapper: they are current names.

## Decisions

### D1. One docstring for the shared helper

Lines 7-9 and 20-22 of `tools/machine_lease.py` become the following, in all three kits:

```text
it when the last session ends. A host tool that needs the machine outside a
session joins the same lease, which hull documents for host tools in the
"Machine lease for host tools" section of docs/templates/macos.md.tmpl, the
docs/macos.md of every product:
```

```text
library. The al2023-systemd-toolchain, docgen-toolchain and powershell-toolchain
kits carry the same file.
```

Every line stays under 120 characters, and the code is untouched.

### D2. Comment names the current file

`build.ps1:117` becomes "(hull docs/templates/windows.md.tmpl, "Machine lease for host tools")".

### D3. README

- **macOS prerequisites:** "Homebrew `podman` and the `hull` Podman Machine that a hull wrapper's `--hull-setup` creates".
- **Windows prerequisites:** "`podman.exe` on `PATH`, WSL, and the `hull` Podman Machine that a hull wrapper's `--hull-install` or `--hull-setup` creates".
- **Lease link:** the macOS and Windows build paragraphs link the lease section, as the sibling READMEs do. They point at [docs/templates/macos.md.tmpl](https://github.com/yarilc/hull/blob/main/docs/templates/macos.md.tmpl) and [docs/templates/windows.md.tmpl](https://github.com/yarilc/hull/blob/main/docs/templates/windows.md.tmpl), section "Machine lease for host tools".
- **Recreation note:** after each of the macOS and Windows build paragraphs, a note "**After the Podman Machine is recreated**" says that:
  - the image and the `powershell` toolchain lived in the machine and are gone;
  - `--hull-toolchain restore` cannot bring the toolchain back, because its image lived only in the machine;
  - the operator reruns `--hull-setup`, then `./build.sh` or `.\build.ps1`, then the printed `--hull-toolchain add` command.

  The note names no file under `tests/`, because `TestReadme` refuses repository-only words in the operator sections.
- **Linux options:** add "`--no-register-hint` — leave the recipe path and the registration command out of the final message; `build.ps1` and the macOS build pass it inside the machine".
- **Maintainer section:**
  - The host tests read `POWERSHELL_TOOLCHAIN_TEST_TMPDIR`, or else `HULL_TEST_TMPDIR`, for a private directory that allows execution.
  - The lease tests compare with a `hull` checkout named by `HULL_REFERENCE_DIR`, or the sibling `../hull`.
  - Step 5 of the pin steps also runs `pwsh -NoProfile -File tests/build_ps1_tests.ps1`.

### D4. Pin update steps name every location

The README's steps 2 to 4 list the following. The list was taken with `git grep` of each value on `6b8c3dd`.

- **Base image digest:**
  - `Containerfile`: the `FROM …@sha256:` line and `ARG BASE_DIGEST`;
  - `build.sh`: `BASE_DIGEST`;
  - `tests/smoke.sh`: `EXPECTED_BASE_DIGEST`;
  - the README table;
  - the `toolchain-image` spec scenario that names the digest.
- **PowerShell:**
  - `Containerfile`: `ARG POWERSHELL_VERSION`;
  - `build.sh`: `POWERSHELL_VERSION`, `PWSH_SHA256_X64` and `PWSH_SHA256_ARM64`, which it passes as the `POWERSHELL_SHA256` build argument;
  - `tests/smoke.sh`: `EXPECTED_PWSH_VERSION`;
  - `tests/test_build_sh.py`: the digest constants and the archive names;
  - the README's lead and table;
  - the `toolchain-image` spec lines that name the version.
- **`PSScriptAnalyzer`:**
  - `Containerfile`: `ARG PSSA_VERSION` and `ARG PSSA_SHA256`;
  - `build.sh`: `PSSA_VERSION` and `PSSA_SHA256`;
  - `tests/smoke.sh`: `EXPECTED_PSSA_VERSION`;
  - `tests/test_build_sh.py`: the digest constant and the recipe check;
  - the README's lead, table and module path;
  - the `toolchain-image` and `operator-kit` spec lines that name the version.

The steps also say this about CI's own `PSScriptAnalyzer` (`pssa_version` and `pssa_sha256` in `.github/workflows/ci.yml`): `hull`'s `toolchain-kit/.github/workflows/ci.yml` owns that pin, and the kit takes it by adopting a `kit-ref` tag (`hull`'s `docs/propagation.md`, "Toolchain kits"). A last step runs `python3 -I ../hull/tools/update-check.py inventory`, whose "Copies that differ" must stay empty.

### D5. The smoke test reads its pins

`podman run` in `tests/smoke.sh` passes `--env EXPECTED_PWSH_VERSION=…` and `--env EXPECTED_PSSA_VERSION=…` from the shell variables. The single-quoted script compares with `$env:EXPECTED_PWSH_VERSION`, imports with `-RequiredVersion $env:EXPECTED_PSSA_VERSION`, and prints both in its last message. Lines 9-11 do not change, so the inventory patterns still match.

A new test class in `tests/test_build_sh.py` copies `tests/smoke.sh` and `VERSION` into a temporary kit, and sets `EXPECTED_PWSH_VERSION` to `9.9.9` and `EXPECTED_PSSA_VERSION` to `8.8.8` in the copy. A fake `podman` answers `image inspect` with matching labels and logs the arguments of `run`. The test expects:

- `run` to receive both `--env` values;
- the container script to hold neither `7.6.11` nor `1.25.0`.

### D6. Host tests read the kit's variables

- **`tests/test_machine_lease.py`:** the candidates become `POWERSHELL_TOOLCHAIN_TEST_TMPDIR`, then `HULL_TEST_TMPDIR`. The docstring and the skip message name both, and the prefix becomes `powershell-lease-`.
- **`tests/test_build_sh.py`:** a small function returns the first set, non-blank variable of the same two, else `None`. `setUp` passes its result as `dir=` to `tempfile.TemporaryDirectory`.
- **New tests:** they patch the environment, and check that each module picks the kit variable over `HULL_TEST_TMPDIR`, falls back to `HULL_TEST_TMPDIR`, and ignores `AL2023_TOOLCHAIN_TEST_TMPDIR`.

### D7. Records and changelog

The record and the changelog are the same in the three kits.

`docs/validation.md` runs newest first:

1. `## align-lease-kits-docs-and-specs (<date>)`: this change's checks.
2. `## kit-ref-9 adoption and hull rename (2026-12-30)`. It names `da82f11` and its merge `6b8c3dd`, with the files of `git show --stat`. It notes that `kit-ref-7` and `kit-ref-8` came before it, that `hull`'s shared memory records the kits pushed at `kit-ref-9`, and that this repository holds no check results of that adoption.
3. `## align-image-and-openspec-kits-scripts-docs-and-specs (2026-12-27)`: its follow-up says that the branch was merged, archived and pushed with `kit-ref-9`.
4. `## Release v1.1.0 (2026-12-21)`: the former candidate section, moved above the pin refresh, with a `### Publication` list from the `hull` record and a closed follow-up.
5. `## Kit pin refresh (2026-12-21)`: its follow-up says that the refresh shipped in `v1.1.0`.

No document links to these headings.

`CHANGELOG.md` keeps `## [1.1.0]` as it is. Under `## [Unreleased]` it gets two kinds of bullets:

- `### Changed`: the shared release files moved from `kit-ref-6` to `kit-ref-9`, and the host tests read `POWERSHELL_TOOLCHAIN_TEST_TMPDIR` instead of `AL2023_TOOLCHAIN_TEST_TMPDIR`.
- `### Fixed`: the other bullets of this change.

### D8. Test environment

Run the host suites as follows:

- set `TMPDIR`, `HULL_TEST_TMPDIR` and `POWERSHELL_TOOLCHAIN_TEST_TMPDIR` to a new private `0700` directory under the workspace `.scratch/<topic>/`;
- set `HULL_REFERENCE_DIR` to the absolute path of the sibling `hull` checkout;
- run `python3 -B -m unittest discover -s tests -v`;
- run `tests/build_ps1_tests.ps1` with PowerShell 7.6.11 from `localhost/powershell:1.1.0`, or through `hull`'s `tools/powershell.sh` image;
- run `tests/smoke.sh` against `localhost/powershell:1.1.0` with `--network=none`, where that image is present.

## Risks / Trade-offs

- [The helper drifts between the kits] → The three changes use the text of D1. The last task of each runs `cmp` and `sha256sum` across the three copies.
- [A README edit trips `TestReadme`] → The recreation note avoids repository-only words. The tests run after the README edits.
- [A maintainer still sets `AL2023_TOOLCHAIN_TEST_TMPDIR`] → `HULL_TEST_TMPDIR` covers the family case, and the changelog names the change.
- [The inventory loses a pin] → Lines 9-11 of `tests/smoke.sh` stay byte for byte. `update-check.py inventory` runs after the edits.
