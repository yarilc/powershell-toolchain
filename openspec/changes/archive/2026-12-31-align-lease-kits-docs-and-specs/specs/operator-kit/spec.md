## MODIFIED Requirements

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

## ADDED Requirements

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
