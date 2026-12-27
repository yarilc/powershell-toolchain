# Proposal

## Why

The audit of the image and OpenSpec kits against hull-core found operator-facing drift in this kit. The registration hint of `build.sh` and `build.ps1` omits `hull-opal` and lists the wrappers in another order than `README.md`. The Windows host CA command in `README.md` (line 139) and in the help of `build.ps1` (lines 11-12) acts on the default Podman machine instead of `hull`. `README.md` line 212 mentions mirror smoke tests, which this kit does not have. The last follow-up of `docs/validation.md` still waits for hull-core to adopt the `77715ec065db` base digest, which it did in commit `fc247a6`. The spec lacks requirements that hull-core sets for every kit. Fixing this before the next patch release keeps the kit's text in line with the wrappers that `1.1.0` operators run.

## What Changes

- `build.sh` (`WRAPPERS`, line 37) and `build.ps1` (`$Wrappers`, line 35) name `hull-core, hull-amber, hull-cobalt, hull-jade, hull-opal, hull-quartz or hull-slate`, the order of `README.md`, instead of `hull-core, hull-amber, hull-jade, hull-slate, hull-quartz or hull-cobalt`. Python and PowerShell host tests check the printed hint of each script.
- `README.md`:
  - the Windows CA sentence (line 139) offers host CA trust in `--hull-install` / `--hull-setup` first and names `hull` in the three manual commands;
  - the "Mirror smoke tests are manual checks outside this gate." sentence (line 212) is removed, and the rest of its paragraph stays.
- The help of `build.ps1` offers host CA trust in `--hull-setup` first and names `hull` in `podman machine set hull --import-native-ca`.
- `CHANGELOG.md`: a `### Fixed` list under `## [Unreleased]`.
- `docs/validation.md`: a new record of this change, which also closes the follow-up on hull-core adopting the `77715ec065db` base digest.
- Spec: "Registration hint names every Hull wrapper", "Operators install the kit from verified releases", "A kit outside a subdirectory stops with relocation guidance", "Windows recipes are published read-only", "Windows host CA commands name the hull machine" are added.
- Nothing changes in `VERSION` (`1.1.0`), the `## [1.1.0]` and earlier sections of `CHANGELOG.md`, `Containerfile`, `tools/machine_lease.py`, `.github/`, `release.json`, `release-smoke.json` and `tests/smoke.sh`. The image, recipe and archive contents stay the same apart from the corrected text.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `operator-kit`: adds "Registration hint names every Hull wrapper", "Operators install the kit from verified releases", "A kit outside a subdirectory stops with relocation guidance", "Windows recipes are published read-only", "Windows host CA commands name the hull machine".

## Impact

- Files: `build.sh`, `build.ps1`, `README.md`, `CHANGELOG.md`, `docs/validation.md`, `tests/test_build_sh.py` and `tests/build_ps1_tests.ps1`.
- Operators: the printed hint and `README.md` name every wrapper and the `hull` machine, and the recovery after a Podman Machine recreation matches what hull-core does. Registered toolchains need no action.
- Maintainers: the host tests fail when a script's wrapper list or the corrected README text drifts.
- No change to dependencies, pinned inputs, the release workflow or the kit version.
