# Install Sheet's bundled official design skill (sheet-design-guide).
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-design-guide.ps1
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-design-guide.ps1 -Ref main
#
# Copies skills/sheet-design-guide from the upstream repo into ~/.agents/skills and
# any existing documented agent skill folders. Backs up an existing destination to
# %TEMP%\sheet-design-guide-backup-<time> before replacing it.
# ASCII only for Windows PowerShell 5.1 compatibility.

param(
  [string] $Ref = 'main',
  [string] $RepoUrl = 'https://github.com/DeepanshuMishraa/sheet.git'
)

$ErrorActionPreference = 'Stop'
$cloneDir = Join-Path $env:TEMP ('sheet-design-guide-src-' + [guid]::NewGuid().ToString('N'))
$backupRoot = Join-Path $env:TEMP ('sheet-design-guide-backup-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
$homeDir = $env:USERPROFILE

try {
  $git = Get-Command git -ErrorAction SilentlyContinue
  if ($null -eq $git) { throw 'git is required to fetch sheet-design-guide' }
  $oldErrorAction = $ErrorActionPreference
  $ErrorActionPreference = 'Continue'
  & $git.Source clone --quiet --depth 1 --filter=blob:none --sparse --branch $Ref $RepoUrl $cloneDir 2>$null
  $cloneExit = $LASTEXITCODE
  if ($cloneExit -eq 0) {
    & $git.Source -C $cloneDir sparse-checkout set skills/sheet-design-guide 2>$null
    $sparseExit = $LASTEXITCODE
  } else {
    $sparseExit = -1
  }
  $ErrorActionPreference = $oldErrorAction
  if ($cloneExit -ne 0) { throw "git clone failed (exit $cloneExit)" }
  if ($sparseExit -ne 0) { throw "git sparse-checkout failed (exit $sparseExit)" }
  $src = Join-Path $cloneDir 'skills\sheet-design-guide'
  if (-not (Test-Path -LiteralPath (Join-Path $src 'SKILL.md'))) { throw 'sheet-design-guide/SKILL.md missing from clone' }

  $targets = @()
  $globalAgents = Join-Path $homeDir '.agents\skills'
  if (-not (Test-Path -LiteralPath $globalAgents)) { New-Item -ItemType Directory -Force -Path $globalAgents | Out-Null }
  $targets += $globalAgents
  foreach ($candidate in @(
    (Join-Path $homeDir '.claude\skills'),
    (Join-Path $homeDir '.cursor\skills'),
    (Join-Path $homeDir '.codex\skills'),
    (Join-Path $homeDir '.config\opencode\skills'),
    (Join-Path $homeDir '.copilot\skills'),
    (Join-Path $homeDir '.gemini\antigravity\skills')
  )) {
    if (Test-Path -LiteralPath $candidate) { $targets += $candidate }
  }

  $installed = 0
  foreach ($targetDir in $targets) {
    $dest = Join-Path $targetDir 'sheet-design-guide'
    if (Test-Path -LiteralPath $dest) {
      $backupDest = Join-Path $backupRoot (Split-Path -Path $targetDir -Parent | Split-Path -Leaf)
      $backupDest = Join-Path $backupDest 'sheet-design-guide'
      $backupParent = Split-Path -Path $backupDest -Parent
      if (-not (Test-Path -LiteralPath $backupParent)) { New-Item -ItemType Directory -Force -Path $backupParent | Out-Null }
      Move-Item -LiteralPath $dest -Destination $backupDest -Force
    }
    Copy-Item -LiteralPath $src -Destination $dest -Recurse -Force
    $count = @(Get-ChildItem -LiteralPath $dest -Recurse -File).Count
    Write-Output ('installed: ' + $dest + ' files=' + $count)
    $installed++
  }
  Write-Output ('DESIGN_GUIDE_INSTALLED dirs=' + $installed + ' ref=' + $Ref)
} finally {
  if (Test-Path -LiteralPath $cloneDir) { Remove-Item -LiteralPath $cloneDir -Recurse -Force -ErrorAction SilentlyContinue }
}
