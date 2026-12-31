# operator-kit Specification

## Purpose

Let any Hull sandbox operator on Linux, WSL2, macOS (Apple Silicon), or Windows build `localhost/powershell:<version>` in the rootless engine used by the wrappers and generate a verified schema 2 image-only toolchain recipe outside the kit without an image registry.

## Requirements

### Requirement: Cross-platform build scripts
The kit SHALL provide `build.sh` (Linux, WSL2, and macOS) and `build.ps1` (Windows PowerShell 5.1 and 7). Each SHALL build `localhost/powershell:<kit version>` natively (delegating via `podman machine ssh` on macOS and Windows into the wrappers' dedicated `hull` Podman Machine under the shared machine lease), inspect the built image's full `sha256:` ID, and atomically write the toolchain recipe outside the kit. Neither script SHALL mutate the sandbox toolchain library.

#### Scenario: Linux or WSL2 native build
- **WHEN** an operator runs `./build.sh` on a Linux or WSL2 host (`x86_64` or `aarch64`) with rootless Podman and network access
- **THEN** `localhost/powershell:<kit version>` is built in the local rootless engine and `powershell-<kit version>.json` is written to `${XDG_CONFIG_HOME:-$HOME/.config}/powershell-toolchain/`

#### Scenario: macOS Apple Silicon build under machine lease
- **WHEN** an operator runs `./build.sh` on macOS (`Darwin`) with a configured `hull` Podman Machine
- **THEN** `build.sh` acquires the shared machine lease via `tools/machine_lease.py`, runs `build.sh --recipe-dir ... --no-register-hint` inside the machine via `podman machine ssh`, verifies the generated recipe, releases the lease, and prints the native macOS registration command

#### Scenario: Windows build under machine lease
- **WHEN** an operator runs `.\build.ps1` in Windows PowerShell 5.1 or PowerShell 7 with a configured `hull` Podman Machine
- **THEN** `build.ps1` acquires the shared Windows machine lease, delegates to `build.sh` inside the machine via `podman machine ssh`, verifies the generated recipe in `%LOCALAPPDATA%\powershell-toolchain\`, releases the lease, and prints the PowerShell registration command

### Requirement: Engine, privilege, CA, and path safety checks
On Linux, `build.sh` SHALL refuse root, rootful or remote Podman engines, unverifiable `SELinuxEnabled` state, or `--machine`. Both `build.sh` and `build.ps1` SHALL refuse recipe directories inside the kit or backed by links, and SHALL validate native architecture (`x86_64` or `aarch64`). `build.sh` SHALL support `--ca-bundle FILE` for HTTPS downloads.

#### Scenario: Rootful or remote engine refused
- **WHEN** `build.sh` runs as root, with `CONTAINER_CONNECTION` set, with a non-`unix://` `CONTAINER_HOST`, or against a rootful Podman engine
- **THEN** it exits non-zero before downloading or building, naming the unsafe engine configuration

#### Scenario: Recipe directory inside kit refused
- **WHEN** an operator passes `--recipe-dir` (or `-RecipeDir`) pointing at or inside the kit directory
- **THEN** the build stops before downloading or building, explaining that Hull wrappers refuse recipes inside writable workspace mounts

#### Scenario: Unsupported architecture or path outside Windows drive refused
- **WHEN** `build.sh` runs on an unsupported architecture or `build.ps1` runs from a UNC path
- **THEN** the build exits non-zero before downloading or building with an actionable error message

### Requirement: Schema 2 image-only toolchain recipe
After a successful build, the kit SHALL atomically write a schema 2 image-only Hull recipe naming `powershell` at the kit version with `"default": false` and `"images": [{"local": "sha256:<64-hex>", "name": "localhost/powershell:<kit version>"}]`. Its `"check"` command SHALL run offline (`--network=none --pull=never`) to verify `PSScriptAnalyzer` `1.25.0`, and `"notes"` SHALL stay within Hull limits.

#### Scenario: Generated recipe passes offline check and registration contract
- **WHEN** a build completes and writes `powershell-<kit version>.json`
- **THEN** the recipe conforms to Hull toolchain schema 2, records the exact built image ID, and prints a registration command using a working directory that does not enclose the recipe path

### Requirement: Automated host test suite and operator documentation
The kit SHALL provide offline unit tests for `build.sh`, `tools/machine_lease.py`, and `build.ps1`, an offline container smoke test (`tests/smoke.sh`) that checks the versions set at its top, LF line-ending rules in `.gitattributes`, and English documentation in `README.md` covering Linux/WSL2, macOS, Windows, and every file that holds each pin. The host unit tests SHALL create their temporary directories in `POWERSHELL_TOOLCHAIN_TEST_TMPDIR`, or else `HULL_TEST_TMPDIR`, when one is set.

#### Scenario: Host unit tests run offline with stubs
- **WHEN** `python3 -B -m unittest discover -s tests` runs in an offline session
- **THEN** `test_build_sh.py` and `test_machine_lease.py` pass using fake `podman` and `curl` stubs without network access

#### Scenario: Temporary directory named by the kit variable
- **WHEN** `POWERSHELL_TOOLCHAIN_TEST_TMPDIR` names a private directory that allows execution and the host unit tests run
- **THEN** `test_build_sh.py` and `test_machine_lease.py` create their temporary directories there and remove them afterwards

#### Scenario: Smoke test follows its pins
- **WHEN** a maintainer changes `EXPECTED_PWSH_VERSION` or `EXPECTED_PSSA_VERSION` at the top of `tests/smoke.sh`
- **THEN** the smoke test checks the new version in the container without any other edit to the script

#### Scenario: Pin update steps
- **WHEN** a maintainer reads the README's steps for updating the base image, PowerShell or `PSScriptAnalyzer` pin
- **THEN** they name each file and each constant or line that holds that pin, the README's pin table included

### Requirement: Registration hint names every Hull wrapper
The registration hint that `build.sh` and `build.ps1` print SHALL name every Hull wrapper in the order of `README.md`: `hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz` or `hull-slate`. The host unit tests of both scripts SHALL check the printed list.

#### Scenario: Printed wrapper list
- **WHEN** `./build.sh` or `.\build.ps1` succeeds and prints its registration commands
- **THEN** the text before the commands names the seven wrappers in that order, `hull-opal` included

#### Scenario: Wrapper missing from a script
- **WHEN** the list in either script omits or reorders a wrapper
- **THEN** a host unit test of that script fails

### Requirement: Operators install the kit from verified releases
`README.md` SHALL install the kit on every platform from its GitHub Release: download, checksum, `gh attestation verify`, extraction under `~/kits/` or `C:\Kits\`, then the build script and its printed commands. Upgrades and rollback SHALL use releases. Operator sections SHALL check an installation with `--hull-toolchain verify powershell`; smoke tests and host unit tests SHALL appear only in the maintainer section, which starts from a clone.

#### Scenario: First installation on Linux, WSL2 or macOS
- **WHEN** an operator follows the Linux and WSL2 or the macOS section for kit version `X.Y.Z`
- **THEN** the steps download `powershell-toolchain-vX.Y.Z.tar.gz` and `SHA256SUMS` from the kit's GitHub Release, verify the archive's checksum and its attestation, extract it under `~/kits/`, and run `./build.sh` and the printed commands from `~/kits/powershell-toolchain-vX.Y.Z/`

#### Scenario: First installation on Windows
- **WHEN** an operator follows the Windows section for kit version `X.Y.Z`
- **THEN** the steps download `powershell-toolchain-vX.Y.Z.zip` and `SHA256SUMS`, compare the archive's SHA-256 in PowerShell, verify its attestation, extract it under `C:\Kits\`, unblock the extracted scripts, and run `.\build.ps1` and the printed commands from `C:\Kits\powershell-toolchain-vX.Y.Z\`

#### Scenario: Upgrade and rollback
- **WHEN** an operator reads the README's upgrade instructions
- **THEN** they install the new release next to the previous one, build it and register its printed recipe, and keep the previous directory until rollback is no longer needed
- **AND** rollback registers the previous version's recipe again

#### Scenario: Operator steps use only archive files
- **WHEN** an operator follows any operator section of the README from an extracted archive
- **THEN** every file and command it uses is in the archive or installed by the wrappers, and the installation is checked with `hull-core --hull-toolchain verify powershell`
- **AND** `git clone`, `git pull`, `tests/` and the host unit tests appear only in the maintainer section

### Requirement: A kit outside a subdirectory stops with relocation guidance
When `build.sh` or `build.ps1` would register from the kit's `tests/` directory and that directory is missing, as in a release archive extracted directly in the home directory, the script SHALL stop before writing any file. Its message SHALL name the missing directory and tell the operator to move the kit into a subdirectory such as `~/kits/` (`build.sh`) or `C:\Kits\` (`build.ps1`).

#### Scenario: Archive extracted in the home directory
- **WHEN** an operator runs `./build.sh` from `~/powershell-toolchain-v1.1.0`, extracted from the release archive, with the default recipe directory
- **THEN** the script exits non-zero, writes no file, and tells the operator to move the kit into a subdirectory such as `~/kits/`

#### Scenario: Archive extracted in the Windows user profile
- **WHEN** an operator runs `.\build.ps1` from `C:\Users\me\powershell-toolchain-v1.1.0` with the default recipe directory under `%LOCALAPPDATA%`
- **THEN** the script exits non-zero, writes no file, and tells the operator to move the kit into a subdirectory such as `C:\Kits\`

#### Scenario: Archive extracted under a kit directory
- **WHEN** the operator extracts the same archive under `~/kits/` or `C:\Kits\` and runs the build script
- **THEN** the script writes its files and prints registration commands that enter the kit directory

### Requirement: Windows recipes are published read-only
On Windows, `build.ps1` SHALL leave the toolchain recipe that it publishes with the Windows read-only attribute before it reports success, so that `--hull-toolchain add` accepts the recipe under default DrvFS permissions without manual changes.

#### Scenario: First build
- **WHEN** an operator runs `.\build.ps1` on Windows and no recipe exists
- **THEN** the build succeeds and the published recipe has the read-only attribute
- **AND** the printed `--hull-toolchain add` command registers it without a permission error

#### Scenario: Rebuild over a read-only recipe
- **WHEN** the operator reruns `.\build.ps1` and the recipe from an earlier build is read-only
- **THEN** the build replaces the recipe and the new recipe has the read-only attribute

#### Scenario: Failed rebuild
- **WHEN** the build cannot replace an existing read-only recipe, or the build fails
- **THEN** the build exits nonzero, prints no registration command, and the existing recipe keeps its read-only attribute

#### Scenario: Attribute cannot be set
- **WHEN** the build cannot set the read-only attribute on the published recipe
- **THEN** the build exits nonzero with a diagnostic that names the recipe and prints no registration command

### Requirement: Windows host CA commands name the hull machine
For a network that re-signs TLS, the Windows section of `README.md` and the help of `build.ps1` SHALL offer host CA trust in `--hull-setup`, and their manual commands SHALL name the dedicated `hull` machine, to be run while no sandbox session is running.

#### Scenario: Host CA import on Windows
- **WHEN** an operator on a network that re-signs TLS reads the Windows section of `README.md`
- **THEN** it offers host CA trust in `--hull-install` / `--hull-setup`, or `podman machine stop hull`, `podman machine set hull --import-native-ca` and `podman machine start hull` while no sandbox session runs
- **AND** no `podman machine stop`, `set` or `start` command in the README omits the machine name

#### Scenario: Build script help
- **WHEN** an operator reads the description that `Get-Help .\build.ps1` prints
- **THEN** it offers host CA trust in `--hull-setup`, or `podman machine set hull --import-native-ca` while `hull` is stopped
- **AND** it contains no `podman machine set --import-native-ca` without the machine name

### Requirement: README describes Podman Machine recreation
The macOS and Windows sections of `README.md` SHALL state that recreating the Podman Machine removes the locally built image and the toolchain library inside it, that `--hull-toolchain restore` cannot bring back a toolchain whose image was built there, and that the operator reruns `--hull-setup` and the build script, then adds the printed recipe.

#### Scenario: Podman Machine recreated on macOS
- **WHEN** an operator reads the macOS section after recreating the Podman Machine
- **THEN** it says that the image and the `powershell` toolchain are gone, and that `--hull-setup`, `./build.sh` and the printed `--hull-toolchain add` command bring `powershell` back

#### Scenario: Podman Machine recreated on Windows
- **WHEN** an operator reads the Windows section after recreating the Podman Machine
- **THEN** it says that the image and the `powershell` toolchain are gone, and that `--hull-setup`, `.\build.ps1` and the printed `--hull-toolchain add` command bring `powershell` back

#### Scenario: Restore cannot bring the toolchain back
- **WHEN** an operator reads either section to learn whether `--hull-toolchain restore` recovers `powershell`
- **THEN** it says that `restore` cannot bring it back, because its image lived only in the machine, and that the image must be built again
