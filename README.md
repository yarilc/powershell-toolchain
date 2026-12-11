# powershell-toolchain

Standalone, dual-architecture (`x86_64` and `aarch64`) image-only Hull toolchain kit that builds `localhost/powershell:1.0.0` locally without an image registry.

The image provides **PowerShell 7.6.11 LTS** and **PSScriptAnalyzer 1.25.0** on Ubuntu 24.04 (`.NET 10` runtime-deps) so offline Hull sandbox sessions can run PowerShell static analysis and shim logic tests without network access.

## Trust Boundary

Keep this kit and its generated recipes **outside** any sandbox workspace:

- Clone `powershell-toolchain` in an operator directory outside your sandbox workspaces (for example `~/kits/powershell-toolchain` on Linux/macOS or `C:\Kits\powershell-toolchain` on Windows).
- Build scripts refuse `--recipe-dir` / `-RecipeDir` paths inside the kit or backed by symlinks.
- The build scripts never mutate the sandbox toolchain library; they write `powershell-<version>.json` and print the exact `hull-core --hull-toolchain add` registration command.

## Operators

### Linux and WSL2 (`x86_64` / `aarch64`)

Prerequisites: rootless `podman`, `curl`, `sha256sum`, `python3`, and network access to `mcr.microsoft.com`, `github.com`, and `www.powershellgallery.com`.

```bash
./build.sh
```

Options:

- `--recipe-dir DIR` — output directory for `powershell-1.0.0.json` (default: `${XDG_CONFIG_HOME:-$HOME/.config}/powershell-toolchain`).
- `--ca-bundle FILE` — custom CA bundle passed to `curl --cacert` for HTTPS downloads behind a TLS-inspecting proxy.

Register the generated recipe using the command printed at the end of `./build.sh`, then verify the image offline:

```bash
./tests/smoke.sh
```

### macOS (Apple Silicon)

Prerequisites: Podman installed and the `hull` Podman Machine initialized via `--hull-setup`.

```bash
./build.sh
```

`build.sh` joins the shared `hull` machine lease (`tools/machine_lease.py`), starts the machine if stopped, runs the Linux build inside the machine via `podman machine ssh`, verifies `${XDG_CONFIG_HOME:-$HOME/.config}/powershell-toolchain/powershell-1.0.0.json`, releases the lease, and prints the macOS registration command.

Pass `--machine NAME` (or set `HULL_CORE_MACOS_MACHINE`) if your wrappers use a non-default machine name.

### Windows (PowerShell 5.1 and PowerShell 7)

Prerequisites: Podman Desktop installed and the `hull` Podman Machine initialized via `--hull-install` / `--hull-setup`. Keep both the kit and the recipe directory on a local drive letter (UNC paths are refused).

```powershell
.\build.ps1
```

`build.ps1` joins the shared Windows `hull` machine lease, delegates the build to `build.sh` inside the machine via `podman machine ssh`, verifies `%LOCALAPPDATA%\powershell-toolchain\powershell-1.0.0.json`, releases the lease, and prints the Windows PowerShell registration commands.

On Windows the build sets the read-only attribute on each toolchain recipe it publishes, because the sandbox sees DrvFS files without it as group- and world-writable and refuses them; run the printed `--hull-toolchain add` command as is, without changing attributes or permissions. A rebuild replaces a read-only recipe and leaves the new one read-only; if the build fails, an existing recipe keeps its attribute.

On networks that re-sign TLS, import the Windows root certificates into the machine once with `podman machine set --import-native-ca`.

## Architecture and Pinned Inputs

| Component | Version / Tag | Architecture | Pinned SHA-256 |
| --- | --- | --- | --- |
| Kit (`VERSION`) | `1.0.0` | `x86_64`, `aarch64` | — |
| Base image (`mcr.microsoft.com/dotnet/runtime-deps:10.0-noble`) | `10.0-noble` (Ubuntu 24.04) | Multi-arch OCI index (`linux/amd64`, `linux/arm64`) | `sha256:b1a0b1e8116082810ca5962a25a5fbbbc5c1254562305454f6747122dbf25545` |
| PowerShell (`powershell-7.6.11-linux-x64.tar.gz`) | `7.6.11` LTS | `linux/amd64` (`x86_64`) | `8c0150127a24e1d2058b725d205fde9c64217934f9ff7bb1b5e14ccc68a2d798` |
| PowerShell (`powershell-7.6.11-linux-arm64.tar.gz`) | `7.6.11` LTS | `linux/arm64` (`aarch64`) | `92e565d57588b625d3f086b94101bc5b1250cc22d07f50b02b1f7313fee7ebb0` |
| `PSScriptAnalyzer` (`PSScriptAnalyzer.1.25.0.nupkg`) | `1.25.0` | Arch-independent | `14e634c828eb98efb9f40b2918ba90f139ed5eccdf663a2a747736d996995d60` |

Security and offline properties:

- `build.sh` downloads both archives on the host over HTTPS (`curl --proto '=https' --tlsv1.2`) and verifies their SHA-256 digests before invoking `podman build --network=none`.
- `Containerfile` mounts the archives read-only during `RUN`, verifies both SHA-256 digests a second time, extracts PowerShell to `/opt/microsoft/powershell/7` (`/usr/bin/pwsh`) and `PSScriptAnalyzer` to `/usr/local/share/powershell/Modules/PSScriptAnalyzer/1.25.0`, and runs an offline `Import-Module` + `Invoke-ScriptAnalyzer` check. No archives or CA bundles are left in any image layer.
- `POWERSHELL_TELEMETRY_OPTOUT=1` and `POWERSHELL_UPDATECHECK=Off` are set in the container environment.

## Maintainers: Updating Pins and Verification

1. Update `VERSION` for any image change.
2. Fetch the new multi-arch OCI index digest for `mcr.microsoft.com/dotnet/runtime-deps:10.0-noble` and update `Containerfile` and `build.sh` (`BASE_DIGEST`), plus `tests/smoke.sh`.
3. Fetch the new PowerShell release `hashes.sha256` from GitHub Releases and update `POWERSHELL_VERSION`, `PWSH_SHA256_X64`, and `PWSH_SHA256_ARM64` in `build.sh`, `Containerfile`, `tests/smoke.sh`, and `tests/test_build_sh.py`.
4. Fetch the new `PSScriptAnalyzer` `.nupkg` SHA-256 from PowerShell Gallery and update `PSSA_VERSION` and `PSSA_SHA256` in `build.sh`, `Containerfile`, `tests/smoke.sh`, and `tests/test_build_sh.py`.
5. Run the local test suite:
   ```bash
   python3 -B -m unittest discover -s tests
   bash -n build.sh tests/smoke.sh
   git diff --check
   ```
6. On a host with network access, run `./build.sh` (or `.\build.ps1` on Windows), register the recipe, and run `./tests/smoke.sh`.

## Releases

Each kit version is published as a GitHub Release of
[`yarilc/powershell-toolchain`](https://github.com/yarilc/powershell-toolchain/releases) with a source
archive in two formats (`powershell-toolchain-vX.Y.Z.tar.gz` and `.zip`), `SHA256SUMS` and
a build provenance attestation for each file. Download the archive and
`SHA256SUMS`, then verify them before use:

```bash
sha256sum -c --ignore-missing SHA256SUMS
gh attestation verify powershell-toolchain-vX.Y.Z.tar.gz --repo yarilc/powershell-toolchain
```

The archive holds the files an operator needs to build and register the
toolchain; tests, planning files and CI configuration stay in the repository.

Before a version is tagged, an operator runs the offline smoke tests
(`tests/smoke.sh`) in Hull sessions on x86_64 and on aarch64 and records both runs in
`release-smoke.json`, committing only that file on the tested commit. The
release workflow publishes nothing unless that record confirms the tagged
version on both architectures with no other change since the tested commit.
Mirror smoke tests are manual checks outside this gate. The shared release
files come from hull-core; see its `docs/propagation.md`, section "Toolchain
kits".
