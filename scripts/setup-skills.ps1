[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet("Inspect", "DryRun", "Install", "Validate")]
    [string]$Mode,

    [string]$CodexHome,

    [string]$SourceCache,

    [switch]$Offline
)

$ErrorActionPreference = "Stop"
$ScriptDirectory = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonScript = Join-Path $ScriptDirectory "manage-locked-skills.py"
$PersonalScript = Join-Path $ScriptDirectory "manage-personal-skills.ps1"

$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) {
    throw "python is required for locked Skill setup"
}
if ($Offline -and -not $SourceCache) {
    throw "-Offline requires -SourceCache"
}

$PythonMode = switch ($Mode) {
    "Inspect" { "inspect" }
    "DryRun" { "dry-run" }
    "Install" { "install" }
    "Validate" { "validate" }
}
$LockedArguments = @($PythonScript, $PythonMode)
$PersonalArguments = @{ Mode = $Mode }
if ($CodexHome) {
    $LockedArguments += @("--codex-home", $CodexHome)
    $PersonalArguments["CodexHome"] = $CodexHome
}
if ($SourceCache) {
    $LockedArguments += @("--source-cache", $SourceCache)
}
if ($Offline) {
    $LockedArguments += "--offline"
}

"locked_skills"
& $Python.Source @LockedArguments
if ($LASTEXITCODE -ne 0) {
    throw "locked Skill setup failed with exit code $LASTEXITCODE"
}

"personal_skills"
& $PersonalScript @PersonalArguments
if ($LASTEXITCODE -ne 0) {
    throw "personal Skill setup failed with exit code $LASTEXITCODE"
}
