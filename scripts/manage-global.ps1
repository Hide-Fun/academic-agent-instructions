[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('Inspect', 'DryRun', 'Install', 'Validate', 'Rollback')]
    [string]$Mode,

    [string]$CodexHome,

    [string]$BackupDirectory
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ScriptDirectory = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepositoryRoot = Split-Path -Parent $ScriptDirectory
$Validator = Join-Path -Path $ScriptDirectory -ChildPath 'validate-global-install.ps1'
$SourceAgents = Join-Path -Path $RepositoryRoot -ChildPath 'global\AGENTS.md.in'
$SourceDocs = Join-Path -Path $RepositoryRoot -ChildPath 'global\docs'
$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Stop-Management {
    param([Parameter(Mandatory = $true)][string]$Message)

    throw "Global instruction management failed: $Message"
}

function Test-IsWindows {
    return $env:OS -eq 'Windows_NT' -or [System.Environment]::OSVersion.Platform -eq [System.PlatformID]::Win32NT
}

function Get-NormalizedFullPath {
    param([Parameter(Mandatory = $true)][string]$Path)

    if ([string]::IsNullOrWhiteSpace($Path) -or $Path.IndexOf([char]0) -ge 0 -or $Path.Contains("`r") -or $Path.Contains("`n")) {
        Stop-Management 'a path is empty or contains a null or newline character'
    }
    if ($Path -match '(^|[\\/])\.\.?([\\/]|$)') {
        Stop-Management "ambiguous path components are not allowed: $Path"
    }
    if ($Path.StartsWith('\\') -or $Path.StartsWith('//')) {
        Stop-Management "UNC and extended device paths are not allowed: $Path"
    }
    if (Test-IsWindows) {
        if ($Path -notmatch '^[A-Za-z]:[\\/]') {
            Stop-Management "the Windows path must be drive-qualified and absolute: $Path"
        }
    }
    elseif (-not [System.IO.Path]::IsPathRooted($Path)) {
        Stop-Management "the path must be absolute: $Path"
    }

    $fullPath = [System.IO.Path]::GetFullPath($Path)
    $root = [System.IO.Path]::GetPathRoot($fullPath)
    if ($fullPath.Equals($root, [System.StringComparison]::OrdinalIgnoreCase)) {
        return $root
    }
    return $fullPath.TrimEnd([System.IO.Path]::DirectorySeparatorChar, [System.IO.Path]::AltDirectorySeparatorChar)
}

function Test-PathEquals {
    param(
        [Parameter(Mandatory = $true)][string]$Left,
        [Parameter(Mandatory = $true)][string]$Right
    )

    return $Left.Equals($Right, [System.StringComparison]::OrdinalIgnoreCase)
}

function Test-IsWithinPath {
    param(
        [Parameter(Mandatory = $true)][string]$Candidate,
        [Parameter(Mandatory = $true)][string]$Parent
    )

    if (Test-PathEquals -Left $Candidate -Right $Parent) {
        return $true
    }
    $boundary = $Parent.TrimEnd('\', '/') + [System.IO.Path]::DirectorySeparatorChar
    return $Candidate.StartsWith($boundary, [System.StringComparison]::OrdinalIgnoreCase)
}

function Assert-NotReparsePoint {
    param([Parameter(Mandatory = $true)][string]$Path)

    $item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if ($null -eq $item) {
        $parent = Split-Path -Parent $Path
        $leaf = Split-Path -Leaf $Path
        if (-not [string]::IsNullOrEmpty($parent) -and (Test-Path -LiteralPath $parent -PathType Container)) {
            $item = Get-ChildItem -LiteralPath $parent -Force |
                Where-Object { $_.Name.Equals($leaf, [System.StringComparison]::OrdinalIgnoreCase) } |
                Select-Object -First 1
        }
    }
    if ($null -ne $item -and ($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
        Stop-Management "symbolic links, junctions, and other reparse points are not allowed: $($item.FullName)"
    }
}

function Assert-NoReparseInExistingAncestors {
    param([Parameter(Mandatory = $true)][string]$Path)

    $current = $Path
    while (-not [string]::IsNullOrEmpty($current)) {
        Assert-NotReparsePoint -Path $current
        $parent = Split-Path -Parent $current
        if ([string]::IsNullOrEmpty($parent) -or (Test-PathEquals -Left $current -Right $parent)) {
            break
        }
        $current = $parent
    }
}

function Assert-NoReparseTree {
    param([Parameter(Mandatory = $true)][string]$Root)

    Assert-NotReparsePoint -Path $Root
    $rootItem = Get-Item -LiteralPath $Root -Force
    if (-not $rootItem.PSIsContainer) {
        return
    }

    $pending = New-Object 'System.Collections.Generic.Stack[string]'
    $pending.Push($rootItem.FullName)
    while ($pending.Count -gt 0) {
        $directory = $pending.Pop()
        foreach ($item in Get-ChildItem -LiteralPath $directory -Force) {
            if (($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
                Stop-Management "reparse points are not allowed in the source or installation: $($item.FullName)"
            }
            if ($item.PSIsContainer) {
                $pending.Push($item.FullName)
            }
        }
    }
}

function Open-ManagementLock {
    param([Parameter(Mandatory = $true)][string]$LockPath)

    if (Test-Path -LiteralPath $LockPath) {
        Stop-Management "another installation may be running: $LockPath"
    }
    try {
        return [System.IO.File]::Open(
            $LockPath,
            [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write,
            [System.IO.FileShare]::None
        )
    }
    catch {
        Stop-Management "could not acquire the installation lock: $LockPath"
    }
}

function Get-SourceGitState {
    $gitCommand = Get-Command git -ErrorAction SilentlyContinue
    if ($null -eq $gitCommand) {
        Stop-Management 'git is required'
    }

    $gitRootOutput = @(& git -C $RepositoryRoot rev-parse --show-toplevel 2>$null)
    if ($LASTEXITCODE -ne 0 -or $gitRootOutput.Count -ne 1) {
        Stop-Management 'the manager must run from a Git worktree'
    }
    $gitRoot = Get-NormalizedFullPath -Path $gitRootOutput[0]
    if (-not (Test-PathEquals -Left $gitRoot -Right (Get-NormalizedFullPath -Path $RepositoryRoot))) {
        Stop-Management "unexpected Git root: $gitRoot"
    }

    $status = @(& git -C $RepositoryRoot status --porcelain --untracked-files=normal 2>$null)
    if ($LASTEXITCODE -ne 0) {
        Stop-Management 'could not inspect the source worktree'
    }
    $commitOutput = @(& git -C $RepositoryRoot rev-parse --verify HEAD 2>$null)
    if ($LASTEXITCODE -ne 0 -or $commitOutput.Count -ne 1) {
        Stop-Management 'could not resolve the source commit'
    }

    return [pscustomobject]@{
        Commit = $commitOutput[0]
        Dirty = $status.Count -gt 0
        Status = $status
    }
}

function Assert-SourceBundle {
    if (-not (Test-Path -LiteralPath $Validator -PathType Leaf)) {
        Stop-Management "validator is missing: $Validator"
    }
    if (-not (Test-Path -LiteralPath $SourceAgents -PathType Leaf)) {
        Stop-Management "source template is missing: $SourceAgents"
    }
    if (-not (Test-Path -LiteralPath $SourceDocs -PathType Container)) {
        Stop-Management "source library is missing: $SourceDocs"
    }
    Assert-NoReparseInExistingAncestors -Path $Validator
    Assert-NoReparseInExistingAncestors -Path $SourceAgents
    Assert-NoReparseInExistingAncestors -Path $SourceDocs
    Assert-NoReparseTree -Root $Validator
    Assert-NoReparseTree -Root (Split-Path -Parent $SourceAgents)
}

function Assert-CleanSource {
    param([Parameter(Mandatory = $true)]$GitState)

    if ($GitState.Dirty) {
        Stop-Management 'the source worktree is dirty; commit or remove all changes before installation'
    }
}

function Get-CodexHomePath {
    $rawPath = $CodexHome
    if ([string]::IsNullOrWhiteSpace($rawPath)) {
        $rawPath = $env:CODEX_HOME
    }
    if ([string]::IsNullOrWhiteSpace($rawPath)) {
        $userProfile = [System.Environment]::GetFolderPath([System.Environment+SpecialFolder]::UserProfile)
        if ([string]::IsNullOrWhiteSpace($userProfile)) {
            Stop-Management 'the user profile is unavailable and CODEX_HOME was not provided'
        }
        $rawPath = Join-Path -Path $userProfile -ChildPath '.codex'
    }

    $resolved = Get-NormalizedFullPath -Path $rawPath
    $parent = Split-Path -Parent $resolved
    if ([string]::IsNullOrWhiteSpace($parent) -or -not (Test-Path -LiteralPath $parent -PathType Container)) {
        Stop-Management "the parent of CODEX_HOME does not exist: $parent"
    }

    $userProfilePath = Get-NormalizedFullPath -Path ([System.Environment]::GetFolderPath([System.Environment+SpecialFolder]::UserProfile))
    $systemDriveRoot = [System.IO.Path]::GetPathRoot($resolved)
    $dangerousPaths = New-Object 'System.Collections.Generic.List[string]'
    [void]$dangerousPaths.Add($systemDriveRoot)
    [void]$dangerousPaths.Add($userProfilePath)
    foreach ($candidate in @(
        $env:SystemRoot,
        $env:ProgramFiles,
        ${env:ProgramFiles(x86)},
        $env:ProgramData,
        (Join-Path -Path $systemDriveRoot -ChildPath 'Users')
    )) {
        if (-not [string]::IsNullOrWhiteSpace($candidate)) {
            [void]$dangerousPaths.Add((Get-NormalizedFullPath -Path $candidate))
        }
    }
    foreach ($dangerousPath in $dangerousPaths) {
        if (Test-PathEquals -Left $resolved -Right $dangerousPath) {
            Stop-Management "CODEX_HOME is too broad or protected: $resolved"
        }
    }

    $repositoryPath = Get-NormalizedFullPath -Path $RepositoryRoot
    if ((Test-IsWithinPath -Candidate $resolved -Parent $repositoryPath) -or (Test-IsWithinPath -Candidate $repositoryPath -Parent $resolved)) {
        Stop-Management 'CODEX_HOME and the source repository must not overlap'
    }
    if ((Test-Path -LiteralPath $resolved) -and -not (Test-Path -LiteralPath $resolved -PathType Container)) {
        Stop-Management "CODEX_HOME exists but is not a directory: $resolved"
    }
    Assert-NoReparseInExistingAncestors -Path $resolved
    return $resolved
}

function Get-InstallationPaths {
    param([Parameter(Mandatory = $true)][string]$Home)

    return [pscustomobject]@{
        Agents = Join-Path -Path $Home -ChildPath 'AGENTS.md'
        Library = Join-Path -Path $Home -ChildPath 'academic-agent-instructions'
        Docs = Join-Path -Path $Home -ChildPath 'academic-agent-instructions\docs'
        Override = Join-Path -Path $Home -ChildPath 'AGENTS.override.md'
        BackupParent = Join-Path -Path $Home -ChildPath 'backups\academic-agent-instructions'
        Lock = Join-Path -Path $Home -ChildPath '.academic-agent-install.lock'
    }
}

function Assert-InstallationTargetsSafe {
    param([Parameter(Mandatory = $true)]$Paths)

    if (Test-Path -LiteralPath $Paths.Override) {
        Stop-Management "AGENTS.override.md would mask the installation: $($Paths.Override)"
    }
    foreach ($path in @($Paths.Agents, $Paths.Library, $Paths.Override, $Paths.BackupParent, (Split-Path -Parent $Paths.BackupParent), $Paths.Lock)) {
        Assert-NoReparseInExistingAncestors -Path $path
    }
    if ((Test-Path -LiteralPath $Paths.Agents) -and -not (Test-Path -LiteralPath $Paths.Agents -PathType Leaf)) {
        Stop-Management "the existing AGENTS.md is not a regular file: $($Paths.Agents)"
    }
    if ((Test-Path -LiteralPath $Paths.Library) -and -not (Test-Path -LiteralPath $Paths.Library -PathType Container)) {
        Stop-Management "the existing instruction library is not a directory: $($Paths.Library)"
    }
    if (Test-Path -LiteralPath $Paths.Library -PathType Container) {
        Assert-NoReparseTree -Root $Paths.Library
    }
}

function New-RenderedBundle {
    param(
        [Parameter(Mandatory = $true)][string]$StageDirectory,
        [Parameter(Mandatory = $true)][string]$DocsTarget,
        [Parameter(Mandatory = $true)][string]$SourceCommit,
        [Parameter(Mandatory = $true)][string]$Home,
        [Parameter(Mandatory = $true)][string]$BackupRoot,
        [Parameter(Mandatory = $true)][bool]$PreviousAgents,
        [Parameter(Mandatory = $true)][bool]$PreviousLibrary
    )

    $bundleRoot = Join-Path -Path $StageDirectory -ChildPath 'bundle'
    $stagedLibrary = Join-Path -Path $bundleRoot -ChildPath 'academic-agent-instructions'
    $stagedDocs = Join-Path -Path $stagedLibrary -ChildPath 'docs'
    [void][System.IO.Directory]::CreateDirectory($bundleRoot)
    [void][System.IO.Directory]::CreateDirectory($stagedLibrary)
    Copy-Item -LiteralPath $SourceAgents -Destination (Join-Path -Path $bundleRoot -ChildPath 'AGENTS.md')
    Copy-Item -LiteralPath $SourceDocs -Destination $stagedDocs -Recurse

    foreach ($markdown in Get-ChildItem -LiteralPath $bundleRoot -Filter '*.md' -File -Recurse) {
        $content = [System.IO.File]::ReadAllText($markdown.FullName)
        $rendered = $content.Replace('{{GLOBAL_DOCS_ROOT}}', $DocsTarget)
        [System.IO.File]::WriteAllText($markdown.FullName, $rendered, $Utf8NoBom)
    }

    $metadata = @(
        "installed_at_utc=$([DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ'))"
        "source_commit=$SourceCommit"
        "source_repository=$RepositoryRoot"
        "codex_home=$Home"
        "backup_directory=$BackupRoot"
        "previous_agents=$($PreviousAgents.ToString().ToLowerInvariant())"
        "previous_library=$($PreviousLibrary.ToString().ToLowerInvariant())"
        ''
    ) -join "`r`n"
    [System.IO.File]::WriteAllText((Join-Path -Path $stagedLibrary -ChildPath 'install-metadata.txt'), $metadata, $Utf8NoBom)

    $validationOutput = @(& $Validator -BundleRoot $bundleRoot -ReferenceDocsRoot $DocsTarget)
    return [pscustomobject]@{
        Root = $bundleRoot
        Agents = Join-Path -Path $bundleRoot -ChildPath 'AGENTS.md'
        Library = $stagedLibrary
        ValidationOutput = $validationOutput
    }
}

function Invoke-Inspect {
    param(
        [Parameter(Mandatory = $true)][string]$Home,
        [Parameter(Mandatory = $true)]$Paths,
        [Parameter(Mandatory = $true)]$GitState
    )

    Write-Output 'Global academic instruction environment:'
    Write-Output "  Source repository: $RepositoryRoot"
    Write-Output "  Source commit: $($GitState.Commit)"
    Write-Output "  Source worktree: $(if ($GitState.Dirty) { 'dirty' } else { 'clean' })"
    Write-Output "  CODEX_HOME: $Home"
    Write-Output "  AGENTS.md: $(if (Test-Path -LiteralPath $Paths.Agents -PathType Leaf) { 'present' } else { 'absent' })"
    Write-Output "  Library: $(if (Test-Path -LiteralPath $Paths.Library -PathType Container) { 'present' } else { 'absent' })"
    Write-Output "  Override: $(if (Test-Path -LiteralPath $Paths.Override) { 'present (blocks installation)' } else { 'absent' })"
    Write-Output "  Lock: $(if (Test-Path -LiteralPath $Paths.Lock) { 'present' } else { 'absent' })"
    $metadataPath = Join-Path -Path $Paths.Library -ChildPath 'install-metadata.txt'
    if (Test-Path -LiteralPath $metadataPath -PathType Leaf) {
        Assert-NotReparsePoint -Path $Paths.Library
        Assert-NotReparsePoint -Path $metadataPath
        $metadata = Read-InstallMetadata -MetadataPath $metadataPath
        Write-Output "  Recorded source commit: $($metadata['source_commit'])"
        Write-Output "  Recorded installation time: $($metadata['installed_at_utc'])"
        Write-Output "  Recorded backup: $($metadata['backup_directory'])"
    }
    else {
        Write-Output '  Installation metadata: absent'
    }
    if (Test-Path -LiteralPath $Paths.BackupParent -PathType Container) {
        $backups = @(Get-ChildItem -LiteralPath $Paths.BackupParent -Directory -Force | Sort-Object Name -Descending)
        Write-Output "  Backups: $($backups.Count)"
        if ($backups.Count -gt 0) {
            Write-Output "  Latest backup: $($backups[0].FullName)"
        }
    }
    else {
        Write-Output '  Backups: 0'
    }
}

function Invoke-ValidateInstallation {
    param(
        [Parameter(Mandatory = $true)][string]$Home,
        [Parameter(Mandatory = $true)]$Paths
    )

    Assert-InstallationTargetsSafe -Paths $Paths
    $bundleValidationOutput = @(& $Validator -BundleRoot $Home -ReferenceDocsRoot $Paths.Docs)
    [void](Get-ValidatedInstallMetadataState -Home $Home -Paths $Paths)
    $bundleValidationOutput | Write-Output
    Write-Output '  Installation metadata: valid'
}

function Invoke-StageOrInstall {
    param(
        [Parameter(Mandatory = $true)][bool]$DryRun,
        [Parameter(Mandatory = $true)][string]$Home,
        [Parameter(Mandatory = $true)]$Paths,
        [Parameter(Mandatory = $true)]$GitState
    )

    Assert-CleanSource -GitState $GitState
    Assert-InstallationTargetsSafe -Paths $Paths
    $previousAgents = Test-Path -LiteralPath $Paths.Agents
    $previousLibrary = Test-Path -LiteralPath $Paths.Library
    $timestamp = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ')
    $backupRoot = Join-Path -Path $Paths.BackupParent -ChildPath $timestamp
    if (Test-Path -LiteralPath $backupRoot) {
        Stop-Management "backup path already exists: $backupRoot"
    }

    $createdHome = $false
    $lockHandle = $null
    $stageDirectory = $null
    $installationStarted = $false
    $oldAgentsMoved = $false
    $oldLibraryMoved = $false
    $newAgentsPlaced = $false
    $newLibraryPlaced = $false
    $preserveStage = $false
    try {
        if ($DryRun) {
            $stageParent = Split-Path -Parent $Home
            $stageDirectory = Join-Path -Path $stageParent -ChildPath ('.academic-agent-dry-run-' + [guid]::NewGuid().ToString('N'))
            [void][System.IO.Directory]::CreateDirectory($stageDirectory)
        }
        else {
            if (-not (Test-Path -LiteralPath $Home)) {
                [void][System.IO.Directory]::CreateDirectory($Home)
                $createdHome = $true
            }
            $lockHandle = Open-ManagementLock -LockPath $Paths.Lock
            $stageDirectory = Join-Path -Path $Home -ChildPath ('.academic-agent-stage-' + [guid]::NewGuid().ToString('N'))
            [void][System.IO.Directory]::CreateDirectory($stageDirectory)
        }

        $bundle = New-RenderedBundle -StageDirectory $stageDirectory -DocsTarget $Paths.Docs -SourceCommit $GitState.Commit -Home $Home -BackupRoot $backupRoot -PreviousAgents $previousAgents -PreviousLibrary $previousLibrary
        $bundle.ValidationOutput | Write-Output
        if ($DryRun) {
            Write-Output 'Dry run completed; CODEX_HOME was not changed.'
            Write-Output "  Target AGENTS.md: $($Paths.Agents)"
            Write-Output "  Target library: $($Paths.Library)"
            Write-Output "  Future backup: $backupRoot"
            return
        }

        [void][System.IO.Directory]::CreateDirectory($Paths.BackupParent)
        Assert-NoReparseInExistingAncestors -Path $Paths.BackupParent
        [void][System.IO.Directory]::CreateDirectory($backupRoot)
        $installationStarted = $true
        if ($previousAgents) {
            Move-Item -LiteralPath $Paths.Agents -Destination (Join-Path -Path $backupRoot -ChildPath 'AGENTS.md')
            $oldAgentsMoved = $true
        }
        if ($previousLibrary) {
            Move-Item -LiteralPath $Paths.Library -Destination (Join-Path -Path $backupRoot -ChildPath 'academic-agent-instructions')
            $oldLibraryMoved = $true
        }
        Move-Item -LiteralPath $bundle.Agents -Destination $Paths.Agents
        $newAgentsPlaced = $true
        Move-Item -LiteralPath $bundle.Library -Destination $Paths.Library
        $newLibraryPlaced = $true
        Invoke-ValidateInstallation -Home $Home -Paths $Paths
        $installationStarted = $false

        Write-Output 'Installed global academic instructions.'
        Write-Output "  AGENTS.md: $($Paths.Agents)"
        Write-Output "  Library: $($Paths.Library)"
        Write-Output "  Backup: $backupRoot"
        Write-Output 'Start a new Codex run to load the new instruction chain.'
    }
    catch {
        $originalError = $_
        if ($installationStarted) {
            Write-Warning 'Installation failed; restoring the previous installation.'
            try {
                if ($newAgentsPlaced -and (Test-Path -LiteralPath $Paths.Agents)) {
                    Move-Item -LiteralPath $Paths.Agents -Destination (Join-Path -Path $stageDirectory -ChildPath 'failed-AGENTS.md')
                }
                if ($newLibraryPlaced -and (Test-Path -LiteralPath $Paths.Library)) {
                    Move-Item -LiteralPath $Paths.Library -Destination (Join-Path -Path $stageDirectory -ChildPath 'failed-library')
                }
                $backupAgents = Join-Path -Path $backupRoot -ChildPath 'AGENTS.md'
                $backupLibrary = Join-Path -Path $backupRoot -ChildPath 'academic-agent-instructions'
                if ($oldAgentsMoved -and (Test-Path -LiteralPath $backupAgents)) {
                    Move-Item -LiteralPath $backupAgents -Destination $Paths.Agents
                }
                if ($oldLibraryMoved -and (Test-Path -LiteralPath $backupLibrary)) {
                    Move-Item -LiteralPath $backupLibrary -Destination $Paths.Library
                }
            }
            catch {
                $preserveStage = $true
                Write-Warning "Automatic restoration was incomplete; preserve and inspect: $backupRoot and $stageDirectory"
            }
        }
        throw $originalError
    }
    finally {
        $cleanupFailures = New-Object 'System.Collections.Generic.List[string]'
        if ($null -ne $lockHandle) {
            try {
                $lockHandle.Dispose()
            }
            catch {
                [void]$cleanupFailures.Add("could not close the install lock handle: $($_.Exception.Message)")
            }
            try {
                if (Test-Path -LiteralPath $Paths.Lock) {
                    Remove-Item -LiteralPath $Paths.Lock -Force
                }
            }
            catch {
                [void]$cleanupFailures.Add("could not remove the install lock: $($Paths.Lock)")
            }
        }
        try {
            if (-not $preserveStage -and $null -ne $stageDirectory -and (Test-Path -LiteralPath $stageDirectory)) {
                Remove-Item -LiteralPath $stageDirectory -Recurse -Force
            }
        }
        catch {
            [void]$cleanupFailures.Add("could not remove the staging directory: $stageDirectory")
        }
        try {
            if ($createdHome -and (Test-Path -LiteralPath $Home -PathType Container)) {
                $remaining = @(Get-ChildItem -LiteralPath $Home -Force)
                if ($remaining.Count -eq 0) {
                    Remove-Item -LiteralPath $Home -Force
                }
            }
        }
        catch {
            [void]$cleanupFailures.Add("could not remove the empty CODEX_HOME created by this run: $Home")
        }
        if ($cleanupFailures.Count -gt 0) {
            Stop-Management ('cleanup was incomplete: ' + ($cleanupFailures -join '; '))
        }
    }
}

function Read-InstallMetadata {
    param([Parameter(Mandatory = $true)][string]$MetadataPath)

    if (-not (Test-Path -LiteralPath $MetadataPath -PathType Leaf)) {
        Stop-Management "installation metadata is missing: $MetadataPath"
    }
    $metadata = @{}
    foreach ($line in [System.IO.File]::ReadAllLines($MetadataPath)) {
        if ([string]::IsNullOrWhiteSpace($line)) {
            continue
        }
        $separator = $line.IndexOf('=')
        if ($separator -le 0) {
            Stop-Management "invalid installation metadata line: $line"
        }
        $key = $line.Substring(0, $separator)
        if ($metadata.ContainsKey($key)) {
            Stop-Management "installation metadata contains a duplicate key: $key"
        }
        $metadata[$key] = $line.Substring($separator + 1)
    }
    return $metadata
}

function Get-MetadataBoolean {
    param(
        [Parameter(Mandatory = $true)][hashtable]$Metadata,
        [Parameter(Mandatory = $true)][string]$Name
    )

    if (-not $Metadata.ContainsKey($Name)) {
        Stop-Management "installation metadata is missing: $Name"
    }
    $value = [string]$Metadata[$Name]
    if ($value.Equals('true', [System.StringComparison]::OrdinalIgnoreCase)) {
        return $true
    }
    if ($value.Equals('false', [System.StringComparison]::OrdinalIgnoreCase)) {
        return $false
    }
    Stop-Management "installation metadata must record true or false for: $Name"
}

function Get-ValidatedInstallMetadataState {
    param(
        [Parameter(Mandatory = $true)][string]$Home,
        [Parameter(Mandatory = $true)]$Paths
    )

    $metadataPath = Join-Path -Path $Paths.Library -ChildPath 'install-metadata.txt'
    Assert-NotReparsePoint -Path $metadataPath
    $metadata = Read-InstallMetadata -MetadataPath $metadataPath
    $requiredKeys = @(
        'installed_at_utc',
        'source_commit',
        'source_repository',
        'codex_home',
        'backup_directory',
        'previous_agents',
        'previous_library'
    )
    foreach ($requiredKey in $requiredKeys) {
        if (-not $metadata.ContainsKey($requiredKey)) {
            Stop-Management "installation metadata is missing: $requiredKey"
        }
        if ([string]::IsNullOrWhiteSpace([string]$metadata[$requiredKey])) {
            Stop-Management "installation metadata has an empty value: $requiredKey"
        }
    }

    [void](Get-NormalizedFullPath -Path $metadata['source_repository'])
    $metadataHome = Get-NormalizedFullPath -Path $metadata['codex_home']
    if (-not (Test-PathEquals -Left $metadataHome -Right $Home)) {
        Stop-Management 'installation metadata belongs to a different CODEX_HOME'
    }

    $backupParentPath = Get-NormalizedFullPath -Path $Paths.BackupParent
    $backupRoot = Get-NormalizedFullPath -Path $metadata['backup_directory']
    if (-not (Test-PathEquals -Left (Split-Path -Parent $backupRoot) -Right $backupParentPath)) {
        Stop-Management "installation metadata names a backup outside the managed backup area: $backupRoot"
    }
    if (-not (Test-Path -LiteralPath $backupRoot -PathType Container)) {
        Stop-Management "the recorded backup directory does not exist: $backupRoot"
    }
    Assert-NoReparseTree -Root $backupRoot

    $previousAgents = Get-MetadataBoolean -Metadata $metadata -Name 'previous_agents'
    $previousLibrary = Get-MetadataBoolean -Metadata $metadata -Name 'previous_library'
    $backupAgents = Join-Path -Path $backupRoot -ChildPath 'AGENTS.md'
    $backupLibrary = Join-Path -Path $backupRoot -ChildPath 'academic-agent-instructions'
    if ($previousAgents) {
        if (-not (Test-Path -LiteralPath $backupAgents -PathType Leaf)) {
            Stop-Management "metadata requires a backed-up AGENTS.md: $backupAgents"
        }
    }
    elseif (Test-Path -LiteralPath $backupAgents) {
        Stop-Management "metadata says no prior AGENTS.md existed, but the backup contains one: $backupAgents"
    }
    if ($previousLibrary) {
        if (-not (Test-Path -LiteralPath $backupLibrary -PathType Container)) {
            Stop-Management "metadata requires a backed-up instruction library: $backupLibrary"
        }
    }
    elseif (Test-Path -LiteralPath $backupLibrary) {
        Stop-Management "metadata says no prior instruction library existed, but the backup contains one: $backupLibrary"
    }

    return [pscustomobject]@{
        Metadata = $metadata
        BackupRoot = $backupRoot
        BackupAgents = $backupAgents
        BackupLibrary = $backupLibrary
        PreviousAgents = $previousAgents
        PreviousLibrary = $previousLibrary
    }
}

function Assert-RollbackResult {
    param(
        [Parameter(Mandatory = $true)]$Paths,
        [Parameter(Mandatory = $true)][bool]$PreviousAgents,
        [Parameter(Mandatory = $true)][bool]$PreviousLibrary,
        [Parameter(Mandatory = $true)][string]$BackupAgents,
        [Parameter(Mandatory = $true)][string]$BackupLibrary
    )

    if ($PreviousAgents) {
        if (-not (Test-Path -LiteralPath $Paths.Agents -PathType Leaf)) {
            Stop-Management "rollback did not restore AGENTS.md as a regular file: $($Paths.Agents)"
        }
        Assert-NoReparseTree -Root $Paths.Agents
    }
    elseif (Test-Path -LiteralPath $Paths.Agents) {
        Stop-Management "rollback should have left AGENTS.md absent: $($Paths.Agents)"
    }
    if ($PreviousLibrary) {
        if (-not (Test-Path -LiteralPath $Paths.Library -PathType Container)) {
            Stop-Management "rollback did not restore the instruction library as a directory: $($Paths.Library)"
        }
        Assert-NoReparseTree -Root $Paths.Library
    }
    elseif (Test-Path -LiteralPath $Paths.Library) {
        Stop-Management "rollback should have left the instruction library absent: $($Paths.Library)"
    }
    if (Test-Path -LiteralPath $BackupAgents) {
        Stop-Management "rollback left the restored AGENTS.md in the backup: $BackupAgents"
    }
    if (Test-Path -LiteralPath $BackupLibrary) {
        Stop-Management "rollback left the restored instruction library in the backup: $BackupLibrary"
    }
}

function Invoke-Rollback {
    param(
        [Parameter(Mandatory = $true)][string]$Home,
        [Parameter(Mandatory = $true)]$Paths
    )

    if ([string]::IsNullOrWhiteSpace($BackupDirectory)) {
        Stop-Management '-BackupDirectory is required for Rollback'
    }
    Assert-InstallationTargetsSafe -Paths $Paths

    $backupRoot = Get-NormalizedFullPath -Path $BackupDirectory
    $backupParentPath = Get-NormalizedFullPath -Path $Paths.BackupParent
    if (-not (Test-IsWithinPath -Candidate $backupRoot -Parent $backupParentPath) -or (Test-PathEquals -Left $backupRoot -Right $backupParentPath)) {
        Stop-Management "the rollback backup must be directly below the managed backup area: $backupRoot"
    }
    if (-not (Test-PathEquals -Left (Split-Path -Parent $backupRoot) -Right $backupParentPath)) {
        Stop-Management "the rollback backup must be a direct child of: $backupParentPath"
    }
    if (-not (Test-Path -LiteralPath $backupRoot -PathType Container)) {
        Stop-Management "backup directory does not exist: $backupRoot"
    }
    Assert-NoReparseTree -Root $backupRoot

    $metadataState = Get-ValidatedInstallMetadataState -Home $Home -Paths $Paths
    if (-not (Test-PathEquals -Left $metadataState.BackupRoot -Right $backupRoot)) {
        Stop-Management 'the requested backup is not the backup recorded by the current installation'
    }
    $previousAgents = $metadataState.PreviousAgents
    $previousLibrary = $metadataState.PreviousLibrary
    $backupAgents = $metadataState.BackupAgents
    $backupLibrary = $metadataState.BackupLibrary
    $displacedName = 'rollback-current-' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ') + '-' + [guid]::NewGuid().ToString('N')
    $displaced = Join-Path -Path $backupParentPath -ChildPath $displacedName
    Assert-NotReparsePoint -Path $displaced
    if ($null -ne (Get-Item -LiteralPath $displaced -Force -ErrorAction SilentlyContinue)) {
        Stop-Management "rollback preservation path already exists: $displaced"
    }

    $lockHandle = $null
    $currentAgentsMoved = $false
    $currentLibraryMoved = $false
    $oldAgentsRestored = $false
    $oldLibraryRestored = $false
    try {
        $lockHandle = Open-ManagementLock -LockPath $Paths.Lock
        [void][System.IO.Directory]::CreateDirectory($displaced)

        if (Test-Path -LiteralPath $Paths.Agents) {
            Move-Item -LiteralPath $Paths.Agents -Destination (Join-Path -Path $displaced -ChildPath 'AGENTS.md')
            $currentAgentsMoved = $true
        }
        if (Test-Path -LiteralPath $Paths.Library) {
            Move-Item -LiteralPath $Paths.Library -Destination (Join-Path -Path $displaced -ChildPath 'academic-agent-instructions')
            $currentLibraryMoved = $true
        }
        if ($previousAgents) {
            Move-Item -LiteralPath $backupAgents -Destination $Paths.Agents
            $oldAgentsRestored = $true
        }
        if ($previousLibrary) {
            Move-Item -LiteralPath $backupLibrary -Destination $Paths.Library
            $oldLibraryRestored = $true
        }
        Assert-RollbackResult -Paths $Paths -PreviousAgents $previousAgents -PreviousLibrary $previousLibrary -BackupAgents $backupAgents -BackupLibrary $backupLibrary

        Write-Output 'Rolled back global academic instructions.'
        Write-Output "  CODEX_HOME: $Home"
        Write-Output "  Restored from: $backupRoot"
        Write-Output "  Replaced installation preserved at: $displaced"
        Write-Output 'Start a new Codex run to load the restored instruction chain.'
    }
    catch {
        $originalError = $_
        Write-Warning 'Rollback failed; restoring the installation that was active before rollback.'
        try {
            if ($oldAgentsRestored -and (Test-Path -LiteralPath $Paths.Agents)) {
                Move-Item -LiteralPath $Paths.Agents -Destination $backupAgents
            }
            if ($oldLibraryRestored -and (Test-Path -LiteralPath $Paths.Library)) {
                Move-Item -LiteralPath $Paths.Library -Destination $backupLibrary
            }
            $displacedAgents = Join-Path -Path $displaced -ChildPath 'AGENTS.md'
            $displacedLibrary = Join-Path -Path $displaced -ChildPath 'academic-agent-instructions'
            if ($currentAgentsMoved -and (Test-Path -LiteralPath $displacedAgents)) {
                Move-Item -LiteralPath $displacedAgents -Destination $Paths.Agents
            }
            if ($currentLibraryMoved -and (Test-Path -LiteralPath $displacedLibrary)) {
                Move-Item -LiteralPath $displacedLibrary -Destination $Paths.Library
            }
        }
        catch {
            Write-Warning "Automatic rollback recovery was incomplete; inspect: $backupRoot and $displaced"
        }
        throw $originalError
    }
    finally {
        $cleanupFailures = New-Object 'System.Collections.Generic.List[string]'
        if ($null -ne $lockHandle) {
            try {
                $lockHandle.Dispose()
            }
            catch {
                [void]$cleanupFailures.Add("could not close the rollback lock handle: $($_.Exception.Message)")
            }
            try {
                if (Test-Path -LiteralPath $Paths.Lock) {
                    Remove-Item -LiteralPath $Paths.Lock -Force
                }
            }
            catch {
                [void]$cleanupFailures.Add("could not remove the rollback lock: $($Paths.Lock)")
            }
        }
        if ($cleanupFailures.Count -gt 0) {
            Stop-Management ('rollback cleanup was incomplete: ' + ($cleanupFailures -join '; '))
        }
    }
}

if (-not (Test-IsWindows)) {
    Stop-Management 'this script is for native Windows; use scripts/manage-global.sh on macOS or Linux'
}
if ($Mode -ne 'Rollback' -and -not [string]::IsNullOrWhiteSpace($BackupDirectory)) {
    Stop-Management '-BackupDirectory is valid only with -Mode Rollback'
}

$codexHomePath = Get-CodexHomePath
$installationPaths = Get-InstallationPaths -Home $codexHomePath

switch ($Mode) {
    'Inspect' {
        Assert-SourceBundle
        $gitState = Get-SourceGitState
        Invoke-Inspect -Home $codexHomePath -Paths $installationPaths -GitState $gitState
    }
    'DryRun' {
        Assert-SourceBundle
        $gitState = Get-SourceGitState
        Invoke-StageOrInstall -DryRun $true -Home $codexHomePath -Paths $installationPaths -GitState $gitState
    }
    'Install' {
        Assert-SourceBundle
        $gitState = Get-SourceGitState
        Invoke-StageOrInstall -DryRun $false -Home $codexHomePath -Paths $installationPaths -GitState $gitState
    }
    'Validate' {
        if (-not (Test-Path -LiteralPath $Validator -PathType Leaf)) {
            Stop-Management "validator is missing: $Validator"
        }
        Assert-NoReparseInExistingAncestors -Path $Validator
        Invoke-ValidateInstallation -Home $codexHomePath -Paths $installationPaths
    }
    'Rollback' {
        Invoke-Rollback -Home $codexHomePath -Paths $installationPaths
    }
}
