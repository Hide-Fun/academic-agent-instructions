[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet("Inspect", "DryRun", "Install", "Validate", "Rollback", "retire-inspect", "retire-dry-run", "retire", "retire-validate", "retire-rollback")]
    [string]$Mode,

    [string]$CodexHome,

    [string]$Backup,

    # Exact names only; omitted means the complete repository skill set.
    [string[]]$Skill,

    # Retirement only: explicit checkout from the same Git repository.
    [string]$SourceRepo
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = [System.IO.Path]::GetFullPath((Join-Path $ScriptDir ".."))
$SourceRoot = Join-Path $RepoRoot ".agents\skills"

function Stop-Management {
    param([string]$Message)
    throw "personal skill management failed: $Message"
}

# All retirement modes use the same cross-platform transaction implementation.
if ($Mode.ToLowerInvariant() -in @("retire-inspect", "retire-dry-run", "retire", "retire-validate", "retire-rollback")) {
    $python = Get-Command python3 -ErrorAction SilentlyContinue
    if (-not $python) { $python = Get-Command python -ErrorAction SilentlyContinue }
    if (-not $python) { Stop-Management "Python 3 is required for retired-link management" }
    $retirementArgs = @((Join-Path $ScriptDir "manage-retired-skill-links.py"), $Mode.ToLowerInvariant())
    if ($CodexHome) { $retirementArgs += @("--codex-home", $CodexHome) }
    if ($Backup) { $retirementArgs += @("--backup", $Backup) }
    if ($SourceRepo) { $retirementArgs += @("--source-repo", $SourceRepo) }
    foreach ($name in $Skill) { $retirementArgs += @("--skill", $name) }
    & $python.Source @retirementArgs
    exit $LASTEXITCODE
}

if ($SourceRepo) { Stop-Management "-SourceRepo is valid only with retirement modes" }

function Get-ExistingItem {
    param([string]$Path)
    return Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
}

function Test-ExpectedLink {
    param(
        [string]$Target,
        [string]$Source
    )
    $item = Get-ExistingItem -Path $Target
    if ($null -eq $item -or -not ($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) {
        return $false
    }
    try {
        $linkTarget = @($item.Target)[0]
        if (-not $linkTarget) { return $false }
        if (-not [System.IO.Path]::IsPathRooted($linkTarget)) {
            $linkTarget = Join-Path (Split-Path -Parent $Target) $linkTarget
        }
        $resolvedTarget = (Resolve-Path -LiteralPath $linkTarget -ErrorAction Stop).Path.TrimEnd("\")
        $resolvedSource = (Resolve-Path -LiteralPath $Source -ErrorAction Stop).Path.TrimEnd("\")
        return $resolvedTarget -eq $resolvedSource
    }
    catch {
        return $false
    }
}

if ($Mode -ne "Rollback" -and $Backup) {
    Stop-Management "-Backup is valid only with Rollback"
}
if ($Mode -eq "Rollback" -and -not $Backup) {
    Stop-Management "-Backup is required for Rollback"
}
if ($Mode -eq "Rollback" -and $PSBoundParameters.ContainsKey("Skill")) {
    Stop-Management "-Skill is not valid with Rollback; the backup defines its scope"
}

if (-not $CodexHome) {
    if ($env:CODEX_HOME) {
        $CodexHome = $env:CODEX_HOME
    }
    else {
        $CodexHome = Join-Path $HOME ".codex"
    }
}
if (-not [System.IO.Path]::IsPathRooted($CodexHome)) {
    Stop-Management "CODEX_HOME must be an absolute path: $CodexHome"
}
$CodexHome = [System.IO.Path]::GetFullPath($CodexHome).TrimEnd("\")
$RepoRoot = $RepoRoot.TrimEnd("\")
$SourceRoot = [System.IO.Path]::GetFullPath($SourceRoot).TrimEnd("\")
$UserHome = [System.IO.Path]::GetFullPath($HOME).TrimEnd("\")
$FileSystemRoot = [System.IO.Path]::GetPathRoot($CodexHome).TrimEnd("\")

if ($CodexHome -eq $FileSystemRoot) {
    Stop-Management "CODEX_HOME cannot be a filesystem root"
}
if ($CodexHome -eq $UserHome) {
    Stop-Management "CODEX_HOME cannot be the user home directory"
}
if ($CodexHome -eq $RepoRoot -or $CodexHome.StartsWith($RepoRoot + "\", [System.StringComparison]::OrdinalIgnoreCase)) {
    Stop-Management "CODEX_HOME cannot be the source repository or one of its descendants"
}
if ($RepoRoot.StartsWith($CodexHome + "\", [System.StringComparison]::OrdinalIgnoreCase)) {
    Stop-Management "CODEX_HOME cannot contain the source repository"
}
$codexItem = Get-ExistingItem -Path $CodexHome
if ($codexItem -and ($codexItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) {
    Stop-Management "CODEX_HOME must not be a symbolic link or junction: $CodexHome"
}
if ($codexItem -and -not $codexItem.PSIsContainer) {
    Stop-Management "CODEX_HOME exists but is not a directory: $CodexHome"
}

$sourceItem = Get-ExistingItem -Path $SourceRoot
if ($null -eq $sourceItem -or -not $sourceItem.PSIsContainer) {
    Stop-Management "skill source is missing: $SourceRoot"
}
if ($sourceItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
    Stop-Management "skill source must not be a symbolic link or junction: $SourceRoot"
}
$sourceReparsePoint = Get-ChildItem -LiteralPath $SourceRoot -Force -Recurse |
    Where-Object { $_.Attributes -band [System.IO.FileAttributes]::ReparsePoint } |
    Select-Object -First 1
if ($sourceReparsePoint) {
    Stop-Management "repository skills must not contain symbolic links or junctions: $($sourceReparsePoint.FullName)"
}

$Skills = @(Get-ChildItem -LiteralPath $SourceRoot -Directory -Force |
    Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName "SKILL.md") -PathType Leaf } |
    Sort-Object Name)
if ($Skills.Count -eq 0) {
    Stop-Management "no skills found under $SourceRoot"
}
foreach ($sourceSkill in $Skills) {
    if ($sourceSkill.Name -cnotmatch '^[a-z0-9-]+$') {
        Stop-Management "invalid skill directory name: $($sourceSkill.Name)"
    }
}
if ($PSBoundParameters.ContainsKey("Skill")) {
    if ($null -eq $Skill -or $Skill.Count -eq 0) {
        Stop-Management "-Skill requires at least one exact skill name"
    }
    foreach ($name in $Skill) {
        if (-not $name -or $name -cnotmatch '^[a-z0-9-]+$') {
            Stop-Management "invalid selected skill name: $name"
        }
        if ($Skills.Name -cnotcontains $name) {
            Stop-Management "unknown repository skill: $name"
        }
    }
    $Skills = @($Skills | Where-Object { $Skill -ccontains $_.Name })
}

$SkillsTarget = Join-Path $CodexHome "skills"
$BackupParent = Join-Path $CodexHome "backups\personal-skills"

if ($Mode -eq "Inspect" -or $Mode -eq "DryRun") {
    "source_root=$SourceRoot"
    "codex_home=$CodexHome"
    "skills_target=$SkillsTarget"
    foreach ($sourceSkill in $Skills) {
        $target = Join-Path $SkillsTarget $sourceSkill.Name
        $targetItem = Get-ExistingItem -Path $target
        if (Test-ExpectedLink -Target $target -Source $sourceSkill.FullName) {
            if ($Mode -eq "Inspect") { "linked`t$($sourceSkill.Name)`t$($sourceSkill.FullName)" } else { "keep`t$($sourceSkill.Name)" }
        }
        elseif ($targetItem) {
            if ($Mode -eq "Inspect") {
                if ($targetItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
                    "different-link`t$($sourceSkill.Name)`t$target"
                }
                else {
                    "existing-path`t$($sourceSkill.Name)`t$target"
                }
            }
            else {
                "backup-and-link`t$($sourceSkill.Name)"
            }
        }
        else {
            if ($Mode -eq "Inspect") { "missing`t$($sourceSkill.Name)`t$target" } else { "link`t$($sourceSkill.Name)" }
        }
    }
    exit 0
}

if ($Mode -eq "Validate") {
    $failures = 0
    foreach ($sourceSkill in $Skills) {
        $target = Join-Path $SkillsTarget $sourceSkill.Name
        if (Test-ExpectedLink -Target $target -Source $sourceSkill.FullName) {
            "ok`t$($sourceSkill.Name)"
        }
        else {
            [Console]::Error.WriteLine("invalid`t$($sourceSkill.Name)")
            $failures++
        }
    }
    if ($failures -ne 0) {
        Stop-Management "$failures personal skill link(s) failed validation"
    }
    "validated=$($Skills.Count)"
    exit 0
}

if ($Mode -eq "Rollback") {
    $Backup = [System.IO.Path]::GetFullPath($Backup).TrimEnd("\")
    $backupItem = Get-ExistingItem -Path $Backup
    if ($null -eq $backupItem -or -not $backupItem.PSIsContainer -or ($backupItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) {
        Stop-Management "backup is missing or is a reparse point: $Backup"
    }
    $backupParentItem = Get-ExistingItem -Path $BackupParent
    if ($null -eq $backupParentItem -or -not $backupParentItem.PSIsContainer -or ($backupParentItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) {
        Stop-Management "personal skill backup directory is missing or is a reparse point: $BackupParent"
    }
    $Backup = (Resolve-Path -LiteralPath $Backup).Path.TrimEnd("\")
    $ExpectedBackupParent = (Resolve-Path -LiteralPath $BackupParent).Path.TrimEnd("\")
    if (-not $Backup.StartsWith($ExpectedBackupParent + "\", [System.StringComparison]::OrdinalIgnoreCase)) {
        Stop-Management "backup is outside the personal skill backup directory: $Backup"
    }
    foreach ($required in @("completed", "managed.txt", "replaced.txt")) {
        if (-not (Test-Path -LiteralPath (Join-Path $Backup $required) -PathType Leaf)) {
            Stop-Management "backup metadata is incomplete: $Backup"
        }
    }
    $managed = Get-Content -LiteralPath (Join-Path $Backup "managed.txt") | Where-Object { $_ }
    foreach ($name in $managed) {
        if ($name -notmatch '^[a-z0-9-]+$') { Stop-Management "invalid skill name in backup: $name" }
        $target = Join-Path $SkillsTarget $name
        $source = Join-Path $SourceRoot $name
        if (-not (Test-ExpectedLink -Target $target -Source $source)) {
            Stop-Management "refusing rollback because the current target changed: $target"
        }
    }
    foreach ($name in $managed) {
        $target = Join-Path $SkillsTarget $name
        Remove-Item -LiteralPath $target -Force
        $saved = Join-Path (Join-Path $Backup "existing") $name
        if (Get-ExistingItem -Path $saved) {
            Move-Item -LiteralPath $saved -Destination $target
        }
    }
    "rolled_back=$Backup"
    exit 0
}

if ($Mode -ne "Install") {
    Stop-Management "unsupported mode: $Mode"
}

if (-not (Test-Path -LiteralPath $CodexHome)) {
    New-Item -ItemType Directory -Path $CodexHome | Out-Null
}
$skillsTargetItem = Get-ExistingItem -Path $SkillsTarget
if ($skillsTargetItem) {
    if (-not $skillsTargetItem.PSIsContainer -or ($skillsTargetItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) {
        Stop-Management "skills target must be a real directory: $SkillsTarget"
    }
}
else {
    New-Item -ItemType Directory -Path $SkillsTarget | Out-Null
}

$changes = @($Skills | Where-Object {
    -not (Test-ExpectedLink -Target (Join-Path $SkillsTarget $_.Name) -Source $_.FullName)
})
if ($changes.Count -eq 0) {
    "already_linked=$($Skills.Count)"
    exit 0
}

New-Item -ItemType Directory -Path $BackupParent -Force | Out-Null
$backupParentItem = Get-ExistingItem -Path $BackupParent
if ($backupParentItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
    Stop-Management "backup directory must be a real directory: $BackupParent"
}
$timestamp = (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ")
$backupRoot = Join-Path $BackupParent $timestamp
$suffix = 0
while (Get-ExistingItem -Path $backupRoot) {
    $suffix++
    $backupRoot = Join-Path $BackupParent "$timestamp-$suffix"
}
$existingRoot = Join-Path $backupRoot "existing"
New-Item -ItemType Directory -Path $existingRoot -Force | Out-Null
$managedPath = Join-Path $backupRoot "managed.txt"
$replacedPath = Join-Path $backupRoot "replaced.txt"
$createdPath = Join-Path $backupRoot "created.txt"
$linkedPath = Join-Path $backupRoot "linked.txt"
$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
foreach ($manifestPath in @($managedPath, $replacedPath, $createdPath, $linkedPath)) {
    [System.IO.File]::WriteAllText($manifestPath, "", $Utf8NoBom)
}
[System.IO.File]::WriteAllText((Join-Path $backupRoot "source-root.txt"), $SourceRoot + [Environment]::NewLine, $Utf8NoBom)

$started = [System.Collections.Generic.List[string]]::new()
try {
    foreach ($sourceSkill in $changes) {
        $name = $sourceSkill.Name
        $target = Join-Path $SkillsTarget $name
        Add-Content -LiteralPath $managedPath -Value $name -Encoding UTF8
        $started.Add($name)
        if (Get-ExistingItem -Path $target) {
            Move-Item -LiteralPath $target -Destination (Join-Path $existingRoot $name)
            Add-Content -LiteralPath $replacedPath -Value $name -Encoding UTF8
        }
        else {
            Add-Content -LiteralPath $createdPath -Value $name -Encoding UTF8
        }
        New-Item -ItemType SymbolicLink -Path $target -Target $sourceSkill.FullName | Out-Null
        Add-Content -LiteralPath $linkedPath -Value $name -Encoding UTF8
    }
}
catch {
    $recoveryIncomplete = $false
    foreach ($name in $started) {
        $target = Join-Path $SkillsTarget $name
        if (Test-ExpectedLink -Target $target -Source (Join-Path $SourceRoot $name)) {
            Remove-Item -LiteralPath $target -Force
        }
        $saved = Join-Path $existingRoot $name
        if (Get-ExistingItem -Path $saved) {
            if (Get-ExistingItem -Path $target) {
                [Console]::Error.WriteLine("recovery target is occupied: $target")
                $recoveryIncomplete = $true
            }
            else {
                try { Move-Item -LiteralPath $saved -Destination $target }
                catch { $recoveryIncomplete = $true }
            }
        }
    }
    if ($recoveryIncomplete) {
        [Console]::Error.WriteLine("install failed and recovery was incomplete; preserved backup=$backupRoot")
    }
    else {
        [Console]::Error.WriteLine("install failed; prior targets were restored; preserved backup=$backupRoot")
    }
    throw
}

New-Item -ItemType File -Path (Join-Path $backupRoot "completed") | Out-Null
"linked=$($changes.Count)"
"backup=$backupRoot"
"source_root=$SourceRoot"
"codex_home=$CodexHome"
