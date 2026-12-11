# syntax=docker/dockerfile:1.4
FROM mcr.microsoft.com/dotnet/runtime-deps@sha256:b1a0b1e8116082810ca5962a25a5fbbbc5c1254562305454f6747122dbf25545

ARG KIT_VERSION=1.0.0
ARG BASE_DIGEST=sha256:b1a0b1e8116082810ca5962a25a5fbbbc5c1254562305454f6747122dbf25545
ARG POWERSHELL_VERSION=7.6.11
ARG PSSA_VERSION=1.25.0
ARG POWERSHELL_SHA256
ARG PSSA_SHA256=14e634c828eb98efb9f40b2918ba90f139ed5eccdf663a2a747736d996995d60

ENV POWERSHELL_TELEMETRY_OPTOUT=1 \
    POWERSHELL_UPDATECHECK=Off

LABEL org.opencontainers.image.title="powershell" \
      org.opencontainers.image.version="${KIT_VERSION}" \
      org.opencontainers.image.base.name="mcr.microsoft.com/dotnet/runtime-deps:10.0-noble" \
      org.opencontainers.image.base.digest="${BASE_DIGEST}" \
      io.github.yarilc.powershell-toolchain.powershell-version="${POWERSHELL_VERSION}" \
      io.github.yarilc.powershell-toolchain.pssa-version="${PSSA_VERSION}"

RUN --mount=type=bind,source=powershell.tar.gz,target=/tmp/powershell.tar.gz,ro \
    --mount=type=bind,source=pssa.nupkg,target=/tmp/pssa.nupkg,ro \
    set -eu; \
    test -n "${POWERSHELL_SHA256}"; \
    test -n "${PSSA_SHA256}"; \
    printf '%s  /tmp/powershell.tar.gz\n%s  /tmp/pssa.nupkg\n' \
        "${POWERSHELL_SHA256}" "${PSSA_SHA256}" | sha256sum -c -; \
    mkdir -p /opt/microsoft/powershell/7; \
    tar -xzf /tmp/powershell.tar.gz -C /opt/microsoft/powershell/7; \
    chmod +x /opt/microsoft/powershell/7/pwsh; \
    ln -sf /opt/microsoft/powershell/7/pwsh /usr/bin/pwsh; \
    mkdir -p "/usr/local/share/powershell/Modules/PSScriptAnalyzer/${PSSA_VERSION}"; \
    pwsh -NoProfile -NonInteractive -Command "\
        \$ErrorActionPreference = 'Stop'; \
        Add-Type -AssemblyName System.IO.Compression.FileSystem; \
        [System.IO.Compression.ZipFile]::ExtractToDirectory('/tmp/pssa.nupkg', '/usr/local/share/powershell/Modules/PSScriptAnalyzer/${PSSA_VERSION}'); \
        Import-Module PSScriptAnalyzer -RequiredVersion '${PSSA_VERSION}'; \
        \$null = Invoke-ScriptAnalyzer -ScriptDefinition 'Write-Output 1' -Severity Warning,Error"

CMD ["pwsh"]
