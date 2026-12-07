[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string]$Repository
)

$ErrorActionPreference = 'Stop'

$repositoryRoot = git -C $Repository rev-parse --show-toplevel
if ($LASTEXITCODE -ne 0) {
    throw 'Pass the path to a Git working tree with -Repository.'
}

$reportHooks = (Get-Item -LiteralPath (Join-Path $PSScriptRoot '.MR/hooks')).FullName
$configuredHooks = git -C $repositoryRoot config --get core.hooksPath
$configExitCode = $LASTEXITCODE
if ($configExitCode -gt 1) {
    throw 'Could not read the Git hook configuration.'
}

$hooksPath = git -C $repositoryRoot rev-parse --path-format=absolute --git-path hooks
if ($LASTEXITCODE -ne 0) {
    throw 'Could not locate the repository hooks.'
}

$activeHooks = if (Test-Path -LiteralPath $hooksPath -PathType Container) {
    Get-Item -LiteralPath $hooksPath
}
if ($activeHooks -and $activeHooks.FullName -eq $reportHooks) {
    Write-Output "Commit reports are already enabled in $repositoryRoot"
    return
}

if ($configExitCode -eq 0) {
    throw "Git already has core.hooksPath set to '$configuredHooks'. Add the report hook to your existing hook setup."
}

if ($activeHooks) {
    $existingHook = Get-ChildItem -LiteralPath $activeHooks.FullName -File -Force |
        Where-Object { $_.Name -notlike '*.sample' } |
        Select-Object -First 1
    if ($existingHook) {
        throw "Found '$($existingHook.Name)' in '$hooksPath'. Add the report hook to your existing hook setup."
    }
}

git -C $repositoryRoot config --local core.hooksPath $reportHooks
if ($LASTEXITCODE -ne 0) {
    throw 'Could not enable commit reports in this repository.'
}

Write-Output "Commit reports enabled in $repositoryRoot"
