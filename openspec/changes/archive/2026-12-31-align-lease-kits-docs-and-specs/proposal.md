# Proposal

## Why

This kit, `al2023-systemd-toolchain` and `docgen-toolchain` carry the same `tools/machine_lease.py`. Its docstring points at `hull-core`'s `docs/macos.md`, but that monorepo was renamed and the guide is now the `hull` template `docs/templates/macos.md.tmpl`. It also names two kits and leaves this one out. The rest of the kit lags behind `hull` and its own scripts too:

- `README.md` asks for "Podman Desktop" on Windows, where `hull` needs `podman.exe` and WSL.
- `README.md` does not say what recreating the Podman Machine does to the locally built image, unlike the two sibling kits.
- `README.md` leaves out `--no-register-hint`, and does not link the lease that the build joins.
- The README's pin update steps name the wrong files and constants: for example, the PowerShell digests are no `Containerfile` default.
- `tests/smoke.sh` repeats the PowerShell and `PSScriptAnalyzer` versions inside its container script instead of using the pins at its top.
- `tests/test_machine_lease.py` was copied from `al2023-systemd-toolchain` and still reads `AL2023_TOOLCHAIN_TEST_TMPDIR`. `tests/test_build_sh.py` reads no variable at all.
- A build comment still names `hull-core`.
- `docs/validation.md` still calls the published `v1.1.0` a candidate, and leaves out the `kit-ref-9` adoption.

## What Changes

- **`tools/machine_lease.py`:** the docstring names `hull`, `docs/templates/macos.md.tmpl` and the three kits that carry the file. The file stays byte-identical in the three kits, and its code does not change.
- **`build.ps1`:** the lease comment names `hull`'s Windows guide template.
- **`README.md`:**
  - The Windows prerequisites name `podman.exe` and WSL, and the macOS prerequisites name Homebrew `podman`.
  - The macOS and Windows build paragraphs link the lease section of `hull`'s guides.
  - The macOS and Windows sections say what to do after the Podman Machine is recreated.
  - The Linux options list `--no-register-hint`.
  - The maintainer section names the test variables and the PowerShell test script.
  - The pin update steps name each file and constant that holds each pin, and say that CI's `PSScriptAnalyzer` pin comes from `hull`.
- **`tests/smoke.sh`:** the container script reads the expected versions from the environment, set from the pins at the top of the script.
- **Host tests:** `tests/test_build_sh.py` and `tests/test_machine_lease.py` use `POWERSHELL_TOOLCHAIN_TEST_TMPDIR`, or else `HULL_TEST_TMPDIR`, and no longer read `AL2023_TOOLCHAIN_TEST_TMPDIR`.
- **`CHANGELOG.md`:** `## [Unreleased]` records `kit-ref-9` and these fixes.
- **`docs/validation.md`:**
  - The `v1.1.0` section records the publication, and the earlier follow-ups are closed.
  - A section records the `kit-ref-9` adoption, and another this change's checks.
  - The sections run newest first.
- **Not changed:** `VERSION` (`1.1.0`), the `kit-ref-9` copies (`.github/scripts/package_kit.py`, `.github/scripts/privacy.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `tests/test_reference_copy.py`), `AGENTS.md`, `CLAUDE.md`, the image and its pins.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `operator-kit`:
  - "Automated host test suite and operator documentation" requires a smoke test that checks the versions at its top, pin steps that name every file, and the kit's test temporary directory variables.
  - A new requirement, "README describes Podman Machine recreation", covers the macOS and Windows recreation notes.

## Impact

- Code: comments in `build.ps1`; the docstring of `tools/machine_lease.py`; the version checks of `tests/smoke.sh`; the temporary directory lookup of two host test modules. Build behavior, the recipe and the image do not change.
- Operators: anyone who set `AL2023_TOOLCHAIN_TEST_TMPDIR` for this kit's tests sets `POWERSHELL_TOOLCHAIN_TEST_TMPDIR` or `HULL_TEST_TMPDIR` instead. The changelog says so.
- Docs: `README.md`, `CHANGELOG.md`, `docs/validation.md`, and the main spec through the delta.
- The two sibling kits change `tools/machine_lease.py` in the same way, in their own change of the same name.
- No new dependency, no release, no pin change. The `EXPECTED_*` lines that `hull`'s inventory reads stay as they are, and `tools/update-check.py inventory` must still report no gap.
