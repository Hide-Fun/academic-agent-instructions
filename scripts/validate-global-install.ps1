[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$BundleRoot,

    [Parameter(Mandatory = $true)]
    [string]$ReferenceDocsRoot
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$MaxAgentsBytes = 8192
$RCodeJapanese = [string]::Concat([char]0x0052, [char]0x30b3, [char]0x30fc, [char]0x30c9)
$RSpecificPattern = '(?i)(?<![A-Za-z0-9_])(?:tidyverse|ggplot2|openxlsx|quarto|air\.toml|air\s+format|rscript|rmarkdown|knitr|renv|\.rproj|\.qmd|readr|dplyr|tidyr|purrr|RDS)(?![A-Za-z0-9_])|' + [regex]::Escape($RCodeJapanese)

function Stop-Validation {
    param([Parameter(Mandatory = $true)][string]$Message)

    throw "Global instruction validation failed: $Message"
}

function Test-IsWindows {
    return $env:OS -eq 'Windows_NT' -or [System.Environment]::OSVersion.Platform -eq [System.PlatformID]::Win32NT
}

function Get-NormalizedFullPath {
    param([Parameter(Mandatory = $true)][string]$Path)

    if ([string]::IsNullOrWhiteSpace($Path) -or $Path.IndexOf([char]0) -ge 0 -or $Path.Contains("`r") -or $Path.Contains("`n")) {
        Stop-Validation 'a path is empty or contains a null or newline character'
    }
    if ($Path.StartsWith('\\') -or $Path.StartsWith('//')) {
        Stop-Validation "UNC and extended device paths are not allowed: $Path"
    }
    if (Test-IsWindows) {
        if ($Path -notmatch '^[A-Za-z]:[\\/]') {
            Stop-Validation "the Windows path must be drive-qualified and absolute: $Path"
        }
    }
    elseif (-not [System.IO.Path]::IsPathRooted($Path)) {
        Stop-Validation "the path must be absolute: $Path"
    }

    return [System.IO.Path]::GetFullPath($Path).TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar,
        [System.IO.Path]::AltDirectorySeparatorChar
    )
}

function Assert-NoReparsePoints {
    param([Parameter(Mandatory = $true)][string]$Root)

    $rootItem = Get-Item -LiteralPath $Root -Force
    if (($rootItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
        Stop-Validation "reparse points are not allowed in the bundle: $($rootItem.FullName)"
    }

    if (-not $rootItem.PSIsContainer) {
        return
    }

    $pending = New-Object 'System.Collections.Generic.Stack[string]'
    $pending.Push($rootItem.FullName)
    while ($pending.Count -gt 0) {
        $directory = $pending.Pop()
        foreach ($item in Get-ChildItem -LiteralPath $directory -Force) {
            if (($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
                Stop-Validation "reparse points are not allowed in the bundle: $($item.FullName)"
            }
            if ($item.PSIsContainer) {
                $pending.Push($item.FullName)
            }
        }
    }
}

$bundleRootPath = Get-NormalizedFullPath -Path $BundleRoot
$referenceDocsRootPath = Get-NormalizedFullPath -Path $ReferenceDocsRoot
if (-not (Test-Path -LiteralPath $bundleRootPath -PathType Container)) {
    Stop-Validation "bundle root does not exist: $bundleRootPath"
}

$agentsFile = Join-Path -Path $bundleRootPath -ChildPath 'AGENTS.md'
$libraryDirectory = Join-Path -Path $bundleRootPath -ChildPath 'academic-agent-instructions'
$docsDirectory = Join-Path -Path $libraryDirectory -ChildPath 'docs'
if (-not (Test-Path -LiteralPath $agentsFile -PathType Leaf)) {
    Stop-Validation "AGENTS.md is missing: $agentsFile"
}
if (-not (Test-Path -LiteralPath $libraryDirectory -PathType Container)) {
    Stop-Validation "instruction library is missing: $libraryDirectory"
}
if (-not (Test-Path -LiteralPath $docsDirectory -PathType Container)) {
    Stop-Validation "docs library is missing: $docsDirectory"
}

Assert-NoReparsePoints -Root $agentsFile
Assert-NoReparsePoints -Root $libraryDirectory

$markdownFiles = @($agentsFile) + @(
    Get-ChildItem -LiteralPath $docsDirectory -Filter '*.md' -File -Recurse |
        ForEach-Object { $_.FullName }
)
$libraryMarkdownCount = $markdownFiles.Count - 1
if ($libraryMarkdownCount -le 0) {
    Stop-Validation 'the bundle must contain at least one library document'
}

$agentsBytes = (Get-Item -LiteralPath $agentsFile).Length
if ($agentsBytes -gt $MaxAgentsBytes) {
    Stop-Validation "AGENTS.md is $agentsBytes bytes; the limit is $MaxAgentsBytes bytes"
}

$placeholderPattern = '\{\{[^{}]+\}\}'
$relativeInstructionPattern = '(^|[^\p{L}\p{N}_./-])docs/instruction/'
$sourceRelativePattern = '(^|[^\p{L}\p{N}_./-])global/docs/'
$referencePattern = [regex]::Escape($referenceDocsRootPath) + '(?:[\\/][A-Za-z0-9_.-]+)+\.md'
$references = New-Object 'System.Collections.Generic.HashSet[string]' ([System.StringComparer]::OrdinalIgnoreCase)

foreach ($markdownFile in $markdownFiles) {
    $content = [System.IO.File]::ReadAllText($markdownFile)
    if ([regex]::IsMatch($content, $placeholderPattern)) {
        Stop-Validation "unresolved placeholder in: $markdownFile"
    }
    $contentWithoutGeneratedRoot = [regex]::Replace(
        $content,
        [regex]::Escape($referenceDocsRootPath),
        '',
        [System.Text.RegularExpressions.RegexOptions]::IgnoreCase
    )
    if ([regex]::IsMatch($contentWithoutGeneratedRoot, $relativeInstructionPattern)) {
        Stop-Validation "project-relative docs/instruction reference in: $markdownFile"
    }
    if ([regex]::IsMatch($contentWithoutGeneratedRoot, $sourceRelativePattern)) {
        Stop-Validation "source-relative global/docs reference in: $markdownFile"
    }
    $rCheckContent = $contentWithoutGeneratedRoot
    if ($markdownFile -eq $agentsFile) {
        $rCheckContent = [regex]::Replace($rCheckContent, '(?m)^\| xlsx/xls\u5f62\u5f0f\u306e\u8868\u30c7\u30fc\u30bf\u66f4\u65b0 \|[^\r\n]*', { param($m) $m.Value -creplace '\bopenxlsx\b', '' })
        $rCheckContent = [regex]::Replace($rCheckContent, '(?m)^\| report/book\u306e\u751f\u6210\u30fb\u4fee\u6b63 \|[^\r\n]*', { param($m) $m.Value -creplace '\bquarto\b', '' })
        $rCheckContent = [regex]::Replace($rCheckContent, '(?m)^\| \u4fdd\u5b58\u6e08\u307fRDS\u306esummary\u51fa\u529b \|[^\r\n]*', { param($m) $m.Value -creplace 'RDS', '' })
    }
    if ([regex]::IsMatch($rCheckContent, $RSpecificPattern)) {
        Stop-Validation "R-project-specific rule remains in the global bundle: $markdownFile"
    }
    foreach ($match in [regex]::Matches($content, $referencePattern)) {
        [void]$references.Add($match.Value)
    }
}

if ($references.Count -eq 0) {
    Stop-Validation "no absolute Markdown references found under: $referenceDocsRootPath"
}

$docsDirectoryPath = Get-NormalizedFullPath -Path $docsDirectory
$docsBoundary = $docsDirectoryPath + [System.IO.Path]::DirectorySeparatorChar
foreach ($reference in $references) {
    $relativePath = $reference.Substring($referenceDocsRootPath.Length).TrimStart('\', '/')
    if ([string]::IsNullOrWhiteSpace($relativePath)) {
        Stop-Validation "reference does not name a document: $reference"
    }
    $separator = [System.IO.Path]::DirectorySeparatorChar.ToString()
    $platformRelativePath = $relativePath.Replace('/', $separator).Replace('\', $separator)
    $candidate = Get-NormalizedFullPath -Path (Join-Path -Path $docsDirectoryPath -ChildPath $platformRelativePath)
    if (-not $candidate.StartsWith($docsBoundary, [System.StringComparison]::OrdinalIgnoreCase)) {
        Stop-Validation "reference escapes the configured docs root: $reference"
    }
    if (-not (Test-Path -LiteralPath $candidate -PathType Leaf)) {
        Stop-Validation "referenced document is missing: $reference"
    }
    Assert-NoReparsePoints -Root $candidate
}

Write-Output 'Validated global instruction bundle:'
Write-Output "  AGENTS.md: $agentsBytes bytes"
Write-Output "  Library documents: $libraryMarkdownCount"
Write-Output "  Checked references: $($references.Count)"
