# Design

## Context

See `proposal.md` for the motivation. The base is `main` at `c7dc106` with `VERSION` `1.1.0`.

Current state:

- The Windows host CA command in `README.md` (line 139) and in the help of `build.ps1` (lines 11-12) acts on the default Podman machine instead of `hull`. `README.md` line 212 mentions mirror smoke tests, which this kit does not have. The last follow-up of `docs/validation.md` still waits for hull-core to adopt the `77715ec065db` base digest, which it did in commit `fc247a6`.
- The README already installs the kit from verified releases, upgrades and rolls back through releases, and checks an installation with `--hull-toolchain verify`. Both build scripts already refuse a kit without `tests/` when they would register from it (`build.sh` line 134, `build.ps1` line 389), and host tests cover that refusal.

hull-core sources that this design follows:

- `openspec/specs/toolchain-releases/spec.md`: "Operators install kits from verified releases" (line 186) and "A kit outside a subdirectory stops with relocation guidance" (line 227).
- `openspec/specs/toolchain-kit-windows-recipes/spec.md`: "Windows recipes are published read-only" (line 9).
- `docs/toolchains.md` line 24 and "Local images on macOS and Windows" (line 107): saved recipes, `restore`, and local images that must be rebuilt.
- `docs/windows.md` lines 33, 35, 151 and 166, and `docs/macos.md` lines 39 and 41: host locations of mirror profiles and recipe snapshots, and host CA trust in setup.

Check environment:

- Session: Linux `aarch64` (Debian 12 runtime image), Python 3.11.2, OpenSpec 2.4.1, a rootless Podman service without network for the test containers.
- Host unit tests: every file that `.github/scripts/package_kit.py --unit-tests` lists, each with `python3 -B -m unittest discover -v -s <dir> -p <file>`, with `TMPDIR`, `HULL_TEST_TMPDIR` and `AL2023_TOOLCHAIN_TEST_TMPDIR` on one private `0700` directory on the workspace disk and `HULL_REFERENCE_DIR` set to the absolute path of `<workspace>/hull-core`. The directory holds no leftover entry afterwards.
- PowerShell tests: `pwsh -NoProfile -NonInteractive -File tests/build_ps1_tests.ps1` in `localhost/powershell:1.1.0` (PowerShell 7.6.11), offline, as a non-root user, with the kit mounted read-only and `HOME`, `TMPDIR`, `AL2023_TOOLCHAIN_TEST_TMPDIR` and `HULL_TEST_TMPDIR` on a private tmpfs.
- PSScriptAnalyzer 1.25.0: `HULL_POWERSHELL_IMAGE=localhost/powershell:1.1.0 bash <workspace>/hull-core/tools/powershell.sh <kit>`.
- Markdown check: every relative link and anchor resolves, and every GFM table row has as many cells as its header (GFM splits cells at every unescaped `|`, also inside code spans).
- Unavailable here: the ShellCheck image, markdownlint, live image builds and Hull session smoke tests, Windows PowerShell 5.1, the Windows read-only attribute and a Podman Machine recreation.

## Goals / Non-Goals

**Goals:**

- Every operator-facing wrapper list and Windows Podman Machine command of this kit matches hull-core, with a host test that fails when it drifts.
- The spec states the release, relocation, read-only and README behavior that hull-core expects of every kit, without `hull-ref-1+`.

**Non-Goals:**

- No new release: `VERSION` stays `1.1.0` and released `CHANGELOG.md` sections stay as they are.
- No change to the image, recipes, pinned inputs, packaging, release workflow or `.github/` reference copies.
- No new Windows-only test infrastructure.

## Decisions

### D1. One wrapper list per script, checked in the printed hint

`build.sh` keeps `WRAPPERS` (line 37) and `build.ps1` keeps `$Wrappers` (line 35), now `hull-core, hull-amber, hull-cobalt, hull-jade, hull-opal, hull-quartz or hull-slate`. Both scripts print one registration hint with the wrapper list. Each test suite holds its own copy of the list and asserts it in the printed text, so a script that drifts fails its own suite.

Alternatives: a shared wrapper file would add a new packaged input to the release archive and to the archive file count that `package_kit.py` checks; reading the list from `README.md` in the tests would let the README and both scripts drift together.

### D2. Failing tests first

Every group adds its assertions before the edit and runs them on the unedited code, then makes the edit and runs them again. S2 shows that every new assertion fails on `main`; S3 shows that it passes with the edits, while the known session failures stay the same set.

### D3. Host CA trust: setup first, then commands that name `hull`

hull-core `docs/windows.md` line 151 makes host CA trust a choice of `--hull-install` / `--hull-setup`: with Podman 6.0+ it configures `--import-native-ca` on `hull` before starting it and stores the choice in `machine.json`. The README keeps that as the first route and names `hull` in the manual `stop`, `set` and `start` commands, which are run while no sandbox session is running because stopping `hull` ends every session.

Alternative: drop the manual commands. Rejected: operators who declined host CA trust at setup, or who need it only for a build, still need a route that does not rerun setup.

### D4. Spec deltas follow hull-core and the README

The ADDED requirements ("Registration hint names every Hull wrapper", "Operators install the kit from verified releases", "A kit outside a subdirectory stops with relocation guidance", "Windows recipes are published read-only", "Windows host CA commands name the hull machine") restate hull-core's `toolchain-releases` requirements "Operators install kits from verified releases" (line 186) and "A kit outside a subdirectory stops with relocation guidance" (line 227), `toolchain-kit-windows-recipes` "Windows recipes are published read-only" (line 9) for this kit, plus the kit-specific README behavior. The MODIFIED requirements copy the main block with every scenario and change only:
- None: no existing requirement names `hull-ref-1+` or lists smoke tests among operator steps.

Operator requirements check an installation with `--hull-toolchain verify`; smoke tests that need a clone stay in the maintainer section. Every requirement text stays at or under 500 characters, which `openspec validate --strict` checks.

### D5. Read-only Windows recipes: specify what the code already does

`build.ps1` publishes the recipe that `build.sh` writes in the machine through `Write-RecipeReadOnly` and `Restore-RecipeReadOnly` (lines 326 and 338) on Windows only. The added requirement takes hull-core's four scenarios unchanged. No Linux test can observe the Windows attribute, and hull-core `docs/validation.md` line 10372 ("Read-only Windows recipes in the toolchain kits") records the Windows evidence. This change adds no read-only test case; the validation record lists the Windows run as unavailable.

### D6. Close the base-digest follow-up in the new record

The Kit pin refresh record ends with a follow-up: hull-core `tools/powershell.Containerfile` was to adopt the `77715ec065db` base digest. hull-core commit `fc247a6` (2026-12-21, "Refresh PowerShell lint image base to 77715ec065db") did so. Earlier records stay as written; the new record states that the follow-up is closed and names the commit.

### D7. Validation record

A new section of `docs/validation.md` follows the layout of the earlier records: environment, changes, a verification table, unavailable checks and follow-up. It names the reference checkout as `<workspace>/hull-core`, gives no workstation path and names no AI model, and records each unavailable check with its reason.

## Spikes

The spike cloned the kit at `c7dc106` three times into a private scratch directory: base, red (test edits only) and spike (all edits). Each tree ran the checks of "Check environment"; a separate run checked each report against its log.

S1-S3. Host tests on the three trees:

| Check | Base `main` | Red (tests only) | Spike (all edits) |
| --- | --- | --- | --- |
| `tests/test_build_sh.py` | 13 run: OK | 14 run: 5 failures: the hint assertion and the new README test (3 subtests and the test itself) | 14 run: OK |
| `test_machine_lease.py`, `test_reference_copy.py`, `test_release.py` | 20, 2 and 2: OK | 20, 2 and 2: OK | 20, 2 and 2: OK |
| `tests/build_ps1_tests.ps1` | 3 passed, 0 failed | 3 passed, 1 failed: the new case | 4 passed, 0 failed |

Known session failures on `main`: None: every base check passes in this session.

S4. On the spike: `bash -n build.sh` passes; `package_kit.py --check-version`, `--check-tag v1.1.0`, `--extract-notes 1.1.0` and `--tag v1.1.0 --output-dir <scratch>` pass, and `sha256sum -c` accepts both archives (9 files); `git diff --check main` passes; the changed files have no CRLF and no BOM; PSScriptAnalyzer reports 0 findings; the Markdown check (relative links, anchors, GFM cell counts) reports no error in `README.md`, `CHANGELOG.md`, `AGENTS.md` and `docs/validation.md`; `legacy-names.py` reports nothing; `update-check.py inventory --repo powershell-toolchain` on the spike workspace reports no gap and no copy that differs.

S5. `docs/validation.md` line 64 holds the open follow-up on hull-core `tools/powershell.Containerfile`; hull-core `tools/powershell.Containerfile` line 4 now pins `runtime-deps@sha256:77715ec065db...`.

S6. The spec deltas of this change pass `openspec validate align-image-and-openspec-kits-scripts-docs-and-specs --strict` and `openspec validate --all --strict`; archiving a copy of `openspec/` with `openspec archive align-image-and-openspec-kits-scripts-docs-and-specs --yes` and validating it again reports 0 errors and 0 warnings.

## Risks / Trade-offs

- [The session is `aarch64`, and known failures can hide a regression in the same cases] → Compare failing test names with the S1 list; any new name is a regression. Hosted CI on `x86_64` stays the reference.
- [Windows-only behavior (read-only attribute, PowerShell 5.1, Podman Machine recreation) cannot run here] → The validation record lists it as unavailable; the README text follows hull-core's documented behavior.
- [A manual `podman machine set hull --import-native-ca` is not stored in `machine.json`, so a later `--hull-setup` applies its own stored choice] → The README offers setup first; the manual route is for a session-free one-off import.

## Migration Plan

Nothing to migrate. The next patch release carries the corrected text; operators who registered `1.1.0` need no action. Rollback is a revert of the merge commit.

## Open Questions

- A Windows-only PowerShell case for the read-only attribute, like the one in `openspec-toolchain`, would give the operator's Windows run a direct check. It can be added later without changing this plan.

## Appendix: spike text

The spike edits of the documentation, as `git diff -U1 main`. The tests in `tasks.md` check this text; the implementation may reword it only together with those tests.

````diff
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -9,2 +9,11 @@ and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0

+### Fixed
+
+- The registration hint of `build.sh` and `build.ps1` names every Hull
+  wrapper, `hull-opal` included, in the order of `README.md`.
+- The Windows host CA commands in `README.md` and in the help of `build.ps1`
+  name the dedicated `hull` Podman Machine, and the help offers host CA trust
+  in `--hull-setup` first.
+- `README.md` no longer mentions mirror smoke tests: the kit has none.
+
 ## [1.1.0] - 2026-12-21
--- a/README.md
+++ b/README.md
@@ -138,3 +138,3 @@ On Windows the build sets the read-only attribute on each toolchain recipe it pu

-On networks that re-sign TLS, import the Windows root certificates into the machine once with `podman machine set --import-native-ca`.
+On networks that re-sign TLS, enable host CA trust in `--hull-install` / `--hull-setup`, which imports the Windows root certificates into the `hull` machine with Podman 6.0+, or import them once by hand while no sandbox session is running with `podman machine stop hull`, `podman machine set hull --import-native-ca` and `podman machine start hull`.

@@ -211,4 +211,3 @@ release workflow publishes nothing unless that record confirms the tagged
 version on both architectures with no other change since the tested commit.
-Mirror smoke tests are manual checks outside this gate. The shared release
-files come from hull-core; see its `docs/propagation.md`, section "Toolchain
-kits".
+The shared release files come from hull-core; see its `docs/propagation.md`,
+section "Toolchain kits".
--- a/build.ps1
+++ b/build.ps1
@@ -10,4 +10,5 @@ image lands in the rootless storage where the sandbox's toolchain command looks
 for local images, and the build's downloads trust the machine's CA bundle (on a
-network that re-signs TLS, import the Windows certificates once with
-podman machine set --import-native-ca). The machine reaches Windows files
+network that re-signs TLS, enable host CA trust in --hull-setup, or import the
+Windows certificates once with podman machine set hull --import-native-ca
+while hull is stopped). The machine reaches Windows files
 through its drive mounts (C:\ is /mnt/c), so the kit and the recipe directory
@@ -34,3 +35,3 @@ $ErrorActionPreference = 'Stop'

-$Wrappers = 'hull-core, hull-amber, hull-jade, hull-slate, hull-quartz or hull-cobalt'
+$Wrappers = 'hull-core, hull-amber, hull-cobalt, hull-jade, hull-opal, hull-quartz or hull-slate'
 $onWindows = ([IO.Path]::DirectorySeparatorChar -eq '\')
````
