#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
KIT_DIR="$(cd -- "${SCRIPT_DIR}/.." && pwd)"
KIT_VERSION="$(tr -d '[:space:]' < "${KIT_DIR}/VERSION")"
IMAGE="${1:-localhost/powershell:${KIT_VERSION}}"

EXPECTED_PWSH_VERSION="7.6.11"
EXPECTED_PSSA_VERSION="1.25.0"
EXPECTED_BASE_DIGEST="sha256:77715ec065db6f182bcccc57fe46b35d526b81d31c0bb0ff951ade2d2adcd414"

echo "Running offline smoke tests against ${IMAGE}..."

# 1. Verify OCI labels
labels_json="$(podman image inspect --format '{{json .Config.Labels}}' "${IMAGE}")"
python3 - "${labels_json}" "${KIT_VERSION}" "${EXPECTED_BASE_DIGEST}" "${EXPECTED_PWSH_VERSION}" "${EXPECTED_PSSA_VERSION}" <<'PY'
import json
import sys

labels = json.loads(sys.argv[1])
expected = {
    "org.opencontainers.image.title": "powershell",
    "org.opencontainers.image.version": sys.argv[2],
    "org.opencontainers.image.base.name": "mcr.microsoft.com/dotnet/runtime-deps:10.0-noble",
    "org.opencontainers.image.base.digest": sys.argv[3],
    "io.github.yarilc.powershell-toolchain.powershell-version": sys.argv[4],
    "io.github.yarilc.powershell-toolchain.pssa-version": sys.argv[5],
}
for key, want in expected.items():
    got = labels.get(key)
    if got != want:
        raise SystemExit(f"label {key}: expected {want!r}, got {got!r}")
print("OCI labels OK")
PY

# 2. Verify pwsh version, telemetry/update env vars, PSScriptAnalyzer import,
#    static analysis finding detection, POSIX stub execution in /tmp, and no leftover archives.
podman run --rm --network=none --pull=never \
    --env "EXPECTED_PWSH_VERSION=${EXPECTED_PWSH_VERSION}" \
    --env "EXPECTED_PSSA_VERSION=${EXPECTED_PSSA_VERSION}" \
    "${IMAGE}" \
    pwsh -NoProfile -NonInteractive -Command '
$ErrorActionPreference = "Stop"

if ($PSVersionTable.PSVersion.ToString() -ne $env:EXPECTED_PWSH_VERSION) {
    throw "Unexpected PowerShell version: $($PSVersionTable.PSVersion)"
}
if ($env:POWERSHELL_TELEMETRY_OPTOUT -ne "1") {
    throw "Expected POWERSHELL_TELEMETRY_OPTOUT=1, got $($env:POWERSHELL_TELEMETRY_OPTOUT)"
}
if ($env:POWERSHELL_UPDATECHECK -ne "Off") {
    throw "Expected POWERSHELL_UPDATECHECK=Off, got $($env:POWERSHELL_UPDATECHECK)"
}

Import-Module PSScriptAnalyzer -RequiredVersion $env:EXPECTED_PSSA_VERSION
$findings = Invoke-ScriptAnalyzer -ScriptDefinition "function Test-Unused { `$unused = 1; Write-Output 2 }" -Severity Warning,Error
$matched = $findings | Where-Object { $_.RuleName -eq "PSUseDeclaredVarsMoreThanAssignments" }
if (-not $matched) {
    throw "Expected PSUseDeclaredVarsMoreThanAssignments finding, got none"
}

if ((Test-Path "/tmp/powershell.tar.gz") -or (Test-Path "/tmp/pssa.nupkg")) {
    throw "Leftover archive found in /tmp"
}

$stubDir = "/tmp/smoke-stub-$([guid]::NewGuid().ToString())"
mkdir -p $stubDir
try {
    $stubPath = Join-Path $stubDir "hello.sh"
    $payload = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("#!/bin/sh`necho stub-ok`n"))
    /bin/sh -c "printf %s `"$payload`" | base64 -d | tr -d `"\r`" > `"$stubPath`" && chmod +x `"$stubPath`""
    $out = & $stubPath
    if ($out -ne "stub-ok") {
        throw "POSIX stub failed: expected stub-ok, got $out"
    }
} finally {
    Remove-Item -Recurse -Force $stubDir
}

Write-Output "PowerShell $env:EXPECTED_PWSH_VERSION + PSScriptAnalyzer $env:EXPECTED_PSSA_VERSION + POSIX stub smoke test OK"
'
