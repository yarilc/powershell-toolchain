# Tasks

## 1. Repository Baseline and Container Image

- [x] 1.1 Add repository hygiene files (`.gitattributes`, `.gitignore`, `.containerignore`, and `VERSION` set to `1.0.0`). Verify LF line endings with `git diff --check` and confirm `VERSION` contains a single line `1.0.0`.
- [x] 1.2 Create `Containerfile` pinned to the multi-arch `mcr.microsoft.com/dotnet/runtime-deps@sha256:b1a0b1e8116082810ca5962a25a5fbbbc5c1254562305454f6747122dbf25545` base, verifying SHA-256 of both `powershell.tar.gz` and `pssa.nupkg` inside the build, installing PowerShell `7.6.11` to `/opt/microsoft/powershell/7` (`/usr/bin/pwsh`) and `PSScriptAnalyzer` `1.24.0` to `/usr/local/share/powershell/Modules/PSScriptAnalyzer/1.24.0`, removing both archives in the same layer, setting `POWERSHELL_TELEMETRY_OPTOUT=1` and `POWERSHELL_UPDATECHECK=Off`, adding OCI labels, and running an offline `Import-Module PSScriptAnalyzer -RequiredVersion 1.24.0` + `Invoke-ScriptAnalyzer` build check. Verify `Containerfile` pins all digests/versions and has LF endings.
- [x] 1.3 Add offline smoke test script `tests/smoke.sh` that runs `podman run --rm --network=none --pull=never localhost/powershell:<version>` to check `pwsh` version `7.6.11`, `PSScriptAnalyzer` `1.24.0` import, detection of `PSUseDeclaredVarsMoreThanAssignments`, POSIX stub execution in `/tmp`, OCI labels, and absence of leftover archives. Verify Bash syntax with `bash -n tests/smoke.sh`.

## 2. Linux, WSL2, and macOS Builder (`build.sh` and `tools/machine_lease.py`)

- [x] 2.1 Add `tools/machine_lease.py` (aligned with `docgen-toolchain` and `al2023-systemd-toolchain`) and its unit test suite `tests/test_machine_lease.py`. Verify with `python3 -B -m unittest tests/test_machine_lease.py`.
- [x] 2.2 Implement `build.sh` supporting Linux/WSL2 native rootless Podman builds and macOS `Darwin` delegation to `hull` via `tools/machine_lease.py`, including root/rootful/remote-engine/SELinux/`--machine` guards, `--recipe-dir` outside-kit and non-symlink checks, `--ca-bundle` support for `curl --proto '=https'`, native arch detection (`x86_64` -> `linux-x64`, `aarch64` -> `linux-arm64`), double SHA-256 verification before `--network=none` `podman build`, and atomic schema 2 recipe generation (`powershell-<version>.json`) with offline `check` and concise `notes`. Verify Bash syntax with `bash -n build.sh`.
- [x] 2.3 Add `tests/test_build_sh.py` exercising `build.sh` offline with fake `podman` and `curl` stubs (Linux `x86_64`/`aarch64` success, SHA-256 mismatch rejection, rootful/remote/unverifiable-SELinux/`--machine` refusals, recipe-inside-kit and symlink refusals, macOS lease delegation and recipe update verification, schema 2 recipe fields and registration hint). Verify with `python3 -B -m unittest tests/test_build_sh.py` and confirm generated recipes pass `hull-core/setup/toolchains.py` schema validation (via `python3 -I` check or `hull-core --hull-toolchain check` when available).

## 3. Windows Builder (`build.ps1`) and Operator Documentation

- [x] 3.1 Implement ASCII-only `build.ps1` (Windows PowerShell 5.1 and PowerShell 7) joining the shared Windows `hull` machine lease, refusing missing/rootful/other-running machines and non-drive/UNC paths or recipe directories inside the kit, delegating to `build.sh` via `podman machine ssh`, verifying `%LOCALAPPDATA%\powershell-toolchain\powershell-<version>.json`, and printing Windows PowerShell registration commands. Verify ASCII-only and LF-only encoding with Python.
- [x] 3.2 Add `tests/build_ps1_tests.ps1` covering `build.ps1` path/lease/delegation/error behavior with fake `podman.exe` stubs. Verify ASCII-only and LF-only encoding with Python.
- [x] 3.3 Write English operator and maintainer documentation in `README.md` covering Linux/WSL2, macOS (Apple Silicon), Windows, trust boundary (keep kit and recipes outside sandbox workspaces), architecture and pin table (`dotnet/runtime-deps:10.0-noble`, PowerShell `7.6.11`, `PSScriptAnalyzer` `1.24.0`), and pin update / verification procedure. Verify links, version numbers, and digests match `VERSION`, `Containerfile`, and `build.sh`.

## 4. Integration Checks

- [x] 4.1 Run all local session checks: `python3 -B -m unittest discover -s tests`, `bash -n build.sh tests/smoke.sh`, `git diff --check`, and `openspec validate add-powershell-toolchain --strict`.

## Follow-up after closure

- On an Apple Silicon macOS host (outside the sandbox workspace), run `./build.sh`, register the generated recipe with `hull-core --hull-toolchain add`, and run `tests/smoke.sh` against `localhost/powershell:1.0.0`.
- On a Linux/WSL2 `x86_64` host (outside the sandbox workspace), run `./build.sh`, register the generated recipe with `hull-core --hull-toolchain add`, and run `tests/smoke.sh`.
- On a Windows host (Windows PowerShell 5.1), run `.\build.ps1` and `tests\build_ps1_tests.ps1`, and run PSScriptAnalyzer on `build.ps1` and `tests/build_ps1_tests.ps1`.
