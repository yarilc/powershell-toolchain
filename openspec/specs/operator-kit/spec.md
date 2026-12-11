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
The kit SHALL provide offline unit tests for `build.sh`, `tools/machine_lease.py`, and `build.ps1`, an offline container smoke test (`tests/smoke.sh`), LF line-ending rules in `.gitattributes`, and English operator documentation in `README.md` covering Linux/WSL2, macOS, Windows, and pin maintenance.

#### Scenario: Host unit tests run offline with stubs
- **WHEN** `python3 -B -m unittest discover -s tests` runs in an offline session
- **THEN** `test_build_sh.py` and `test_machine_lease.py` pass using fake `podman` and `curl` stubs without network access
