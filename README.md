# powershell-toolchain

Standalone, dual-architecture (`x86_64` and `aarch64`) image-only Hull toolchain kit that builds `localhost/powershell:1.1.0` locally without an image registry.

The image provides **PowerShell 7.6.11 LTS** and **PSScriptAnalyzer 1.25.0** on Ubuntu 24.04 (`.NET 10` runtime-deps) so offline Hull sandbox sessions can run PowerShell static analysis and shim logic tests without network access.

## Trust Boundary

Keep this kit and its generated recipes **outside** any sandbox workspace:

- Extract the kit's release under a kit directory outside your sandbox workspaces (for example `~/kits/powershell-toolchain-v1.1.0` on Linux/macOS or `C:\Kits\powershell-toolchain-v1.1.0` on Windows), as the sections below show.
- Build scripts refuse `--recipe-dir` / `-RecipeDir` paths inside the kit or backed by symlinks.
- The build scripts never mutate the sandbox toolchain library; they write `powershell-<version>.json` and print the exact `hull-core --hull-toolchain add` registration command.

## Operators

Every sandbox wrapper (`hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, or `hull-slate`) shares one host toolchain library; any wrapper works in place of `hull-core` in the registration commands below.

### Releases

Install the kit from its [GitHub Releases](https://github.com/yarilc/powershell-toolchain/releases), not from a clone: `main` can hold changes that no release has smoke-tested yet. Each release publishes the kit in two formats, `powershell-toolchain-vX.Y.Z.tar.gz` and `powershell-toolchain-vX.Y.Z.zip`, with `SHA256SUMS` and a build provenance attestation for each archive. The archive holds everything the operator steps below use; tests, planning files and CI configuration stay in the repository.

The steps below install version `1.1.0`, the version of this README. Before you run the archive's files, verify both:
- **Checksum:** detects a damaged or incomplete download.
- **Attestation:** `gh attestation verify` checks, with the [GitHub CLI](https://cli.github.com/), that the archive was built by this repository's release workflow. If you cannot install the GitHub CLI, the checksum alone still detects a damaged download, but it does not prove where the archive came from.

Each archive extracts into its own versioned directory, such as `powershell-toolchain-v1.1.0/`. Extract it under a kit directory such as `~/kits/` or `C:\Kits\`, never directly in your home directory: `build.sh` and `build.ps1` stop there and ask you to move the kit into a subdirectory.

### Linux and WSL2 (`x86_64` / `aarch64`)

Prerequisites: rootless `podman`, `curl`, `sha256sum`, `python3`, and network access to `mcr.microsoft.com`, `github.com`, and `www.powershellgallery.com`.

#### Install from a release

Download the release into `~/kits`, verify it and extract it:

```bash
mkdir -p ~/kits && cd ~/kits
curl -fLO https://github.com/yarilc/powershell-toolchain/releases/download/v1.1.0/powershell-toolchain-v1.1.0.tar.gz
curl -fLO https://github.com/yarilc/powershell-toolchain/releases/download/v1.1.0/SHA256SUMS
grep ' powershell-toolchain-v1.1.0.tar.gz$' SHA256SUMS | sha256sum -c -
gh attestation verify powershell-toolchain-v1.1.0.tar.gz --repo yarilc/powershell-toolchain \
  --signer-workflow yarilc/powershell-toolchain/.github/workflows/release.yml
tar -xzf powershell-toolchain-v1.1.0.tar.gz
```

Then build from the extracted directory:

```bash
cd ~/kits/powershell-toolchain-v1.1.0
./build.sh
```

Options:

- `--recipe-dir DIR` — output directory for `powershell-1.1.0.json` (default: `${XDG_CONFIG_HOME:-$HOME/.config}/powershell-toolchain`).
- `--ca-bundle FILE` — custom CA bundle passed to `curl --cacert` for HTTPS downloads behind a TLS-inspecting proxy.
- `--no-register-hint` — leave the recipe path and the registration command out of the final message; `build.ps1` and the macOS build pass it inside the machine.

Register the generated recipe with the command printed at the end of `./build.sh`. With the kit in `~/kits/powershell-toolchain-v1.1.0` it reads:

```bash
cd /home/me/kits/powershell-toolchain-v1.1.0 && hull-core --hull-toolchain add /home/me/.config/powershell-toolchain/powershell-1.1.0.json
```

Run it as printed, not from `~`: the wrappers refuse a recipe inside the directory they run from.

### macOS (Apple Silicon)

Prerequisites: Homebrew `podman` and the `hull` Podman Machine that a hull wrapper's `--hull-setup` creates. Keep the kit and the recipe directory under your home directory, which the machine shares at the same path.

#### Install from a release

From a native macOS terminal, download the release into `~/kits`, verify it and extract it (macOS uses `shasum -a 256` for the checksum):

```bash
mkdir -p ~/kits && cd ~/kits
curl -fLO https://github.com/yarilc/powershell-toolchain/releases/download/v1.1.0/powershell-toolchain-v1.1.0.tar.gz
curl -fLO https://github.com/yarilc/powershell-toolchain/releases/download/v1.1.0/SHA256SUMS
grep ' powershell-toolchain-v1.1.0.tar.gz$' SHA256SUMS | shasum -a 256 -c -
gh attestation verify powershell-toolchain-v1.1.0.tar.gz --repo yarilc/powershell-toolchain \
  --signer-workflow yarilc/powershell-toolchain/.github/workflows/release.yml
tar -xzf powershell-toolchain-v1.1.0.tar.gz
```

Then build from the extracted directory:

```bash
cd ~/kits/powershell-toolchain-v1.1.0
./build.sh
```

`build.sh` joins the shared `hull` machine lease (`tools/machine_lease.py`), as hull describes it for host tools in [docs/templates/macos.md.tmpl](https://github.com/yarilc/hull/blob/main/docs/templates/macos.md.tmpl) (section "Machine lease for host tools"), starts the machine if stopped, runs the Linux build inside the machine via `podman machine ssh`, verifies `${XDG_CONFIG_HOME:-$HOME/.config}/powershell-toolchain/powershell-1.1.0.json`, releases the lease, and prints the macOS registration command.

Pass `--machine NAME` (or set `HULL_CORE_MACOS_MACHINE`) if your wrappers use a non-default machine name.

**After the Podman Machine is recreated**, the image and the `powershell` toolchain library inside it are gone, and `--hull-toolchain restore` cannot bring `powershell` back, because its image lived only in the machine. Build the image again: rerun `--hull-setup`, then `./build.sh`, and run the printed `--hull-toolchain add` command.

### Windows (PowerShell 5.1 and PowerShell 7)

Prerequisites: `podman.exe` on `PATH`, WSL, and the `hull` Podman Machine that a hull wrapper's `--hull-install` or `--hull-setup` creates; Windows PowerShell 5.1 or PowerShell 7 allowing local scripts (for example `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`). Keep both the kit and the recipe directory on a local drive letter (UNC paths are refused).

#### Install from a release

From PowerShell, download the release into `C:\Kits`, compare the archive with its `SHA256SUMS` line, verify its attestation and extract it:

```powershell
New-Item -ItemType Directory -Force -Path C:\Kits | Out-Null
Set-Location -LiteralPath C:\Kits
Invoke-WebRequest -UseBasicParsing -OutFile powershell-toolchain-v1.1.0.zip -Uri https://github.com/yarilc/powershell-toolchain/releases/download/v1.1.0/powershell-toolchain-v1.1.0.zip
Invoke-WebRequest -UseBasicParsing -OutFile SHA256SUMS -Uri https://github.com/yarilc/powershell-toolchain/releases/download/v1.1.0/SHA256SUMS
$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath powershell-toolchain-v1.1.0.zip).Hash.ToLowerInvariant()
if (-not (Get-Content -LiteralPath SHA256SUMS | Where-Object { $_ -eq "$hash  powershell-toolchain-v1.1.0.zip" })) { throw 'powershell-toolchain-v1.1.0.zip does not match SHA256SUMS' }
gh attestation verify powershell-toolchain-v1.1.0.zip --repo yarilc/powershell-toolchain --signer-workflow yarilc/powershell-toolchain/.github/workflows/release.yml
Expand-Archive -LiteralPath powershell-toolchain-v1.1.0.zip -DestinationPath C:\Kits
```

If you downloaded the archive with a browser instead, Windows marks the extracted scripts as downloaded from the internet and `RemoteSigned` refuses to run them. After verifying the archive, unblock them once:

```powershell
Get-ChildItem -LiteralPath C:\Kits\powershell-toolchain-v1.1.0 -Recurse | Unblock-File
```

Then build from the extracted directory:

```powershell
Set-Location -LiteralPath C:\Kits\powershell-toolchain-v1.1.0
.\build.ps1
```

`build.ps1` joins the shared Windows `hull` machine lease, as hull describes it for host tools in [docs/templates/windows.md.tmpl](https://github.com/yarilc/hull/blob/main/docs/templates/windows.md.tmpl) (section "Machine lease for host tools"), delegates the build to `build.sh` inside the machine via `podman machine ssh`, verifies `%LOCALAPPDATA%\powershell-toolchain\powershell-1.1.0.json`, releases the lease, and prints the Windows PowerShell registration commands. With the kit in `C:\Kits\powershell-toolchain-v1.1.0` they read:

```powershell
Set-Location -LiteralPath 'C:\Kits\powershell-toolchain-v1.1.0'
hull-core --hull-toolchain add 'C:\Users\me\AppData\Local\powershell-toolchain\powershell-1.1.0.json'
```

Run them as printed, not from your home folder.

**After the Podman Machine is recreated**, the image and the `powershell` toolchain library inside it are gone, and `--hull-toolchain restore` cannot bring `powershell` back, because its image lived only in the machine. Build the image again: rerun `--hull-setup`, then `.\build.ps1`, and run the printed `--hull-toolchain add` command.

On Windows the build sets the read-only attribute on each toolchain recipe it publishes, because the sandbox sees DrvFS files without it as group- and world-writable and refuses them; run the printed `--hull-toolchain add` command as is, without changing attributes or permissions. A rebuild replaces a read-only recipe and leaves the new one read-only; if the build fails, an existing recipe keeps its attribute.

On networks that re-sign TLS, enable host CA trust in `--hull-install` / `--hull-setup`, which imports the Windows root certificates into the `hull` machine with Podman 6.0+, or import them once by hand while no sandbox session is running with `podman machine stop hull`, `podman machine set hull --import-native-ca` and `podman machine start hull`.

## Verifying an installation

After registration, the wrappers run the recipe's offline check, which imports `PSScriptAnalyzer` in the image without network. Run it again from the host with any wrapper:

```bash
hull-core --hull-toolchain verify powershell
```

## Upgrading and rolling back

- **Upgrading:** install the new release next to the current one, as in your platform's section, for example into `~/kits/powershell-toolchain-vX.Y.Z/` or `C:\Kits\powershell-toolchain-vX.Y.Z\`. Run its `./build.sh` or `.\build.ps1` and the printed `--hull-toolchain add` command; the new version replaces `powershell`. Close the sessions that have a container engine before registering a new version. Keep the previous directory until you no longer need to roll back, then delete it with its archive.
- **Rolling back:** in the previous version's directory, run `./build.sh` or `.\build.ps1` again, then its printed command. This registers the previous recipe again.

## Architecture and Pinned Inputs

| Component | Version / Tag | Architecture | Pinned SHA-256 |
| --- | --- | --- | --- |
| Kit (`VERSION`) | `1.1.0` | `x86_64`, `aarch64` | — |
| Base image (`mcr.microsoft.com/dotnet/runtime-deps:10.0-noble`) | `10.0-noble` (Ubuntu 24.04) | Multi-arch OCI index (`linux/amd64`, `linux/arm64`) | `sha256:77715ec065db6f182bcccc57fe46b35d526b81d31c0bb0ff951ade2d2adcd414` |
| PowerShell (`powershell-7.6.11-linux-x64.tar.gz`) | `7.6.11` LTS | `linux/amd64` (`x86_64`) | `8c0150127a24e1d2058b725d205fde9c64217934f9ff7bb1b5e14ccc68a2d798` |
| PowerShell (`powershell-7.6.11-linux-arm64.tar.gz`) | `7.6.11` LTS | `linux/arm64` (`aarch64`) | `92e565d57588b625d3f086b94101bc5b1250cc22d07f50b02b1f7313fee7ebb0` |
| `PSScriptAnalyzer` (`PSScriptAnalyzer.1.25.0.nupkg`) | `1.25.0` | Arch-independent | `14e634c828eb98efb9f40b2918ba90f139ed5eccdf663a2a747736d996995d60` |

Security and offline properties:

- `build.sh` downloads both archives on the host over HTTPS (`curl --proto '=https' --tlsv1.2`) and verifies their SHA-256 digests before invoking `podman build --network=none`.
- `Containerfile` mounts the archives read-only during `RUN`, verifies both SHA-256 digests a second time, extracts PowerShell to `/opt/microsoft/powershell/7` (`/usr/bin/pwsh`) and `PSScriptAnalyzer` to `/usr/local/share/powershell/Modules/PSScriptAnalyzer/1.25.0`, and runs an offline `Import-Module` + `Invoke-ScriptAnalyzer` check. No archives or CA bundles are left in any image layer.
- `POWERSHELL_TELEMETRY_OPTOUT=1` and `POWERSHELL_UPDATECHECK=Off` are set in the container environment.

## Maintainers: working from a clone

Kit maintainers work from a clone of `main`, which can hold unreleased changes:

```bash
git clone https://github.com/yarilc/powershell-toolchain.git ~/kits/powershell-toolchain
cd ~/kits/powershell-toolchain
```

Update the clone with `git pull`. Build and register from the clone as an operator does from a release. If the kit is cloned directly inside `~` (`~/powershell-toolchain`), the printed commands enter the kit's `tests` directory so that `add` passes the location check even with worktree scope enabled.

The host tests run a fake `podman` from temporary directories. Where the default temporary directory is mounted `noexec` or is shared, as in a sandbox session, point `POWERSHELL_TOOLCHAIN_TEST_TMPDIR`, or else `HULL_TEST_TMPDIR`, to a private directory that allows execution. The lease tests compare `tools/machine_lease.py` with the wrappers' own macOS code in a `hull` checkout named by `HULL_REFERENCE_DIR`, or in the sibling `../hull`.

### Session smoke test

After registering the recipe built from the clone, run the offline smoke test from the clone:

```bash
./tests/smoke.sh
```

### Updating pins and verification

1. Update `VERSION` for any image change.
2. **Base image digest.** Fetch the new multi-arch OCI index digest for `mcr.microsoft.com/dotnet/runtime-deps:10.0-noble` and update it in:
   - `Containerfile`: the `FROM ...@sha256:` line and `ARG BASE_DIGEST`;
   - `build.sh`: `BASE_DIGEST`;
   - `tests/smoke.sh`: `EXPECTED_BASE_DIGEST`;
   - the table under "Architecture and Pinned Inputs" in this README;
   - the `toolchain-image` spec scenario that names the digest.
3. **PowerShell.** Fetch the new PowerShell release `hashes.sha256` from GitHub Releases and update:
   - `Containerfile`: `ARG POWERSHELL_VERSION` (the archive digests are no `Containerfile` default: `build.sh` passes the one for the build's architecture as the `POWERSHELL_SHA256` build argument);
   - `build.sh`: `POWERSHELL_VERSION`, `PWSH_SHA256_X64` and `PWSH_SHA256_ARM64`;
   - `tests/smoke.sh`: `EXPECTED_PWSH_VERSION`;
   - `tests/test_build_sh.py`: the `PWSH_SHA256_X64` and `PWSH_SHA256_ARM64` constants and the archive names that the tests expect;
   - this README's lead and table;
   - the `toolchain-image` spec lines that name the version.
4. **`PSScriptAnalyzer`.** Fetch the new `.nupkg` SHA-256 from PowerShell Gallery and update:
   - `Containerfile`: `ARG PSSA_VERSION` and `ARG PSSA_SHA256`;
   - `build.sh`: `PSSA_VERSION` and `PSSA_SHA256`;
   - `tests/smoke.sh`: `EXPECTED_PSSA_VERSION`;
   - `tests/test_build_sh.py`: the `PSSA_SHA256` constant and the `PSScriptAnalyzer -RequiredVersion` check of the recipe;
   - this README's lead, table and module path;
   - the `toolchain-image` and `operator-kit` spec lines that name the version.

   CI checks the kit with its own `PSScriptAnalyzer` (`pssa_version` and `pssa_sha256` in `.github/workflows/ci.yml`). `hull`'s `toolchain-kit/.github/workflows/ci.yml` owns that pin: the kit takes it by adopting a `kit-ref` tag (see `hull`'s `docs/propagation.md`, section "Toolchain kits"), so do not edit it here.
5. Run the local test suite:
   ```bash
   python3 -B -m unittest discover -s tests
   pwsh -NoProfile -File tests/build_ps1_tests.ps1
   bash -n build.sh tests/smoke.sh
   git diff --check
   ```
6. On a host with network access, run `./build.sh` (or `.\build.ps1` on Windows), register the recipe, and run `./tests/smoke.sh`.
7. From the kit's root, run `python3 -I ../hull/tools/update-check.py inventory`. Its "Copies that differ" list must stay empty.

### Releasing

A release bumps `VERSION` and updates this README's release names, download paths and printed examples to the new version in the same commit: the release packaging refuses a README that names another version.

Before a version is tagged, an operator runs the offline smoke tests
(`tests/smoke.sh`) in Hull sessions on x86_64 and on aarch64 and records both runs in
`release-smoke.json`, committing only that file on the tested commit. The
release workflow publishes nothing unless that record confirms the tagged
version on both architectures with no other change since the tested commit.
The shared release files come from hull; see its `docs/propagation.md`,
section "Toolchain kits".
