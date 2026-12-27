# Host tests for build.ps1 using a fake podman.exe stub.
# Run on Windows (Windows PowerShell 5.1 or PowerShell 7) or PowerShell 7 on Linux.
Set-StrictMode -Version 3
$ErrorActionPreference = 'Stop'

$kitDir = Split-Path -Parent $PSScriptRoot
$buildPs1 = Join-Path $kitDir 'build.ps1'
# The Hull wrappers that the registration hint names, as in build.sh and README.md.
$expectedWrappers = 'hull-core, hull-amber, hull-cobalt, hull-jade, hull-opal, hull-quartz or hull-slate'
$pwshExe = (Get-Process -Id $PID).Path
$onWindows = ([IO.Path]::DirectorySeparatorChar -eq '\')

$passed = 0
$failed = 0

function Assert-True([bool]$Condition, [string]$Message) {
    if (-not $Condition) {
        throw $Message
    }
}

function Invoke-TestCase([string]$Name, [scriptblock]$Body) {
    try {
        & $Body
        $script:passed++
        Write-Output ('PASS: ' + $Name)
    } catch {
        $script:failed++
        Write-Output ('FAIL: ' + $Name + ' -> ' + $_.Exception.Message)
    }
}

function Initialize-TempWorkdir {
    $dir = Join-Path ([IO.Path]::GetTempPath()) ('ps-tc-test-' + [guid]::NewGuid().ToString('N'))
    [void][IO.Directory]::CreateDirectory($dir)
    return $dir
}

function Invoke-BuildPs1([string[]]$Arguments, [hashtable]$EnvOverrides, [string]$Script = $script:buildPs1) {
    $info = New-Object System.Diagnostics.ProcessStartInfo
    $info.FileName = $pwshExe
    $escaped = @('-NoProfile', '-NonInteractive', '-File', ('"' + $Script + '"'))
    foreach ($arg in $Arguments) {
        $escaped += ('"' + $arg + '"')
    }
    $info.Arguments = ($escaped -join ' ')
    $info.UseShellExecute = $false
    $info.RedirectStandardOutput = $true
    $info.RedirectStandardError = $true
    foreach ($key in $EnvOverrides.Keys) {
        $info.EnvironmentVariables[$key] = [string]$EnvOverrides[$key]
    }
    $proc = [System.Diagnostics.Process]::Start($info)
    try {
        $stdout = $proc.StandardOutput.ReadToEnd()
        $stderr = $proc.StandardError.ReadToEnd()
        $proc.WaitForExit()
        return [pscustomobject]@{
            Code = $proc.ExitCode
            Stdout = $stdout
            Stderr = $stderr
        }
    } finally {
        $proc.Dispose()
    }
}

Invoke-TestCase 'Refuses recipe directory inside kit' {
    $work = Initialize-TempWorkdir
    try {
        $res = Invoke-BuildPs1 @('-RecipeDir', (Join-Path $kitDir 'nested')) @{ LOCALAPPDATA = $work }
        Assert-True ($res.Code -ne 0) 'Expected non-zero exit code'
        Assert-True ($res.Stderr.Contains('inside the kit')) ('Unexpected stderr: ' + $res.Stderr)
    } finally {
        Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    }
}

# UNC paths exist only on Windows; elsewhere the path is relative to the kit.
if ($onWindows) {
    Invoke-TestCase 'Refuses UNC recipe directory' {
        $work = Initialize-TempWorkdir
        try {
            $res = Invoke-BuildPs1 @('-RecipeDir', '\\server\share\recipes') @{ LOCALAPPDATA = $work }
            Assert-True ($res.Code -ne 0) 'Expected non-zero exit code'
            Assert-True ($res.Stderr.Contains('drive letter')) ('Unexpected stderr: ' + $res.Stderr)
        } finally {
            Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
        }
    }
}

Invoke-TestCase 'Refuses invalid machine name' {
    $work = Initialize-TempWorkdir
    try {
        $recipeDir = Join-Path $work 'recipes'
        $res = Invoke-BuildPs1 @('-Machine', 'bad name!', '-RecipeDir', $recipeDir) @{ LOCALAPPDATA = $work }
        Assert-True ($res.Code -ne 0) 'Expected non-zero exit code'
    } finally {
        Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    }
}

Invoke-TestCase 'Refuses a kit placed directly in the home directory without tests' {
    $work = Initialize-TempWorkdir
    try {
        $fakeHome = Join-Path $work 'home'
        $kitCopy = Join-Path $fakeHome 'powershell-toolchain-v1.1.0'
        [void][IO.Directory]::CreateDirectory($kitCopy)
        foreach ($name in @('build.ps1', 'build.sh', 'VERSION')) {
            Copy-Item -LiteralPath (Join-Path $kitDir $name) -Destination $kitCopy
        }
        $localAppData = Join-Path (Join-Path $fakeHome 'AppData') 'Local'
        $res = Invoke-BuildPs1 @() @{ LOCALAPPDATA = $localAppData } (Join-Path $kitCopy 'build.ps1')
        $expected = 'the kit has no tests directory (' + (Join-Path $kitCopy 'tests') + '); move the kit into a subdirectory such as C:\Kits\ and run the build again'
        Assert-True ($res.Code -ne 0) 'Expected non-zero exit code'
        Assert-True ($res.Stderr.Contains($expected)) ('Unexpected stderr: ' + $res.Stderr)
        Assert-True (-not (Test-Path -LiteralPath (Join-Path $localAppData 'powershell-toolchain'))) 'recipe directory written'
    } finally {
        Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    }
}

if (-not $onWindows) {
    Invoke-TestCase 'Machine build prints the registration command naming every Hull wrapper' {
        $work = Initialize-TempWorkdir
        try {
            $fakeBin = Join-Path $work 'bin'
            [void][IO.Directory]::CreateDirectory($fakeBin)
            $recipeDir = Join-Path $work 'recipes'
            [void][IO.Directory]::CreateDirectory($recipeDir)
            $recipePath = Join-Path $recipeDir 'powershell-1.1.0.json'
            $fakePodman = Join-Path $fakeBin 'podman.exe'
            $fakeText = @'
#!/bin/sh
case "$1 $2" in
    'machine list')
        printf '[{"Name":"hull","Running":true,"Starting":false}]'
        ;;
    'machine inspect')
        printf '[{"Name":"hull","State":"running","Rootful":false}]'
        ;;
    'machine start'|'machine stop')
        exit 0
        ;;
    'machine ssh')
        printf '{"schema": 2}\n' > "$FAKE_RECIPE_PATH"
        ;;
    *)
        exit 1
        ;;
esac
'@
            [IO.File]::WriteAllText($fakePodman, $fakeText.Replace("`r`n", "`n"))
            & chmod 0755 $fakePodman
            $path = $fakeBin + [IO.Path]::PathSeparator + $env:PATH
            $res = Invoke-BuildPs1 @('-RecipeDir', $recipeDir) @{
                LOCALAPPDATA = $work
                PATH = $path
                FAKE_RECIPE_PATH = $recipePath
            }
            Assert-True ($res.Code -eq 0) ('exit code ' + $res.Code + ': ' + $res.Stderr)
            Assert-True ($res.Stdout.Contains('any sandbox wrapper (' + $expectedWrappers + ')')) 'registration hint does not name all seven Hull wrappers'
        } finally {
            Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
        }
    }
}

Write-Output ''
Write-Output ('Summary: ' + $passed + ' passed, ' + $failed + ' failed')
if ($failed -gt 0) {
    exit 1
}
