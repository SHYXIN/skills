# Install/upgrade reverse-api-engineer (rae) and its official agent skill on Windows.
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-reverse-api.ps1
#   ... -SkipSkill    (do not sync the official reverse-api-engineer skill)
#   ... -SkipSmoke    (do not run smoke-reverse-api.ps1)
#   ... -Ref main     (git ref of kalil0321/reverse-api-engineer for the skill)
#
# Behavior:
#   - Checks node/npm/git/uv, installs/upgrades `reverse-api-engineer` with uv tool.
#   - Ensures ~/.local/bin (uv tool bin dir) is on the user PATH.
#   - Warns when Node.js < 20.19 or Chrome < 146 (required by agent mode).
#   - Sparse-clones kalil0321/reverse-api-engineer and copies skills/reverse-api-engineer
#     (SKILL.md + references/) into ~/.agents/skills and detected agent skill dirs.
#   - Runs scripts/smoke-reverse-api.ps1 (--version + list --json + agent --dry-run --headless).
#   - ASCII-only output for Windows PowerShell 5.1 compatibility.

param(
  [string] $Ref = 'main',
  [string] $SkillRepoUrl = 'https://github.com/kalil0321/reverse-api-engineer.git',
  [switch] $SkipSkill,
  [switch] $SkipSmoke
)

$ErrorActionPreference = 'Continue'
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$homeDir = $env:USERPROFILE
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backupRoot = Join-Path $env:TEMP ('reverse-api-skill-backup-' + $stamp)
$warnings = @()

function Test-PathEntry([string] $pathValue, [string] $dir) {
  if ([string]::IsNullOrWhiteSpace($pathValue)) { return $false }
  $norm = $dir.TrimEnd([char]'\').TrimEnd([char]'/').ToLowerInvariant()
  foreach ($p in ($pathValue -split ';')) {
    $q = $p.Trim().TrimEnd([char]'\').TrimEnd([char]'/').ToLowerInvariant()
    if ($q -eq $norm) { return $true }
  }
  return $false
}

function Get-ExitText {
  param($Output)
  return (($Output | ForEach-Object { [string]$_ }) -join "`n")
}

if ($env:OS -ne 'Windows_NT') {
  Write-Output 'REVERSE_API_FAILED: install-reverse-api.ps1 targets Windows. On macOS/Linux use the manual steps in SKILL.md (uv tool install reverse-api-engineer; copy skills/reverse-api-engineer or npx skills add kalil0321/reverse-api-engineer).'
  exit 1
}

if ($null -eq (Get-Command 'uv' -ErrorAction SilentlyContinue)) {
  Write-Output 'REVERSE_API_FAILED: uv not found on PATH (required to install reverse-api-engineer; see https://docs.astral.sh/uv/)'
  exit 1
}
if (-not $SkipSkill -and $null -eq (Get-Command 'git' -ErrorAction SilentlyContinue)) {
  Write-Output 'REVERSE_API_FAILED: git not found on PATH (needed to sync the official skill; rerun with -SkipSkill to skip)'
  exit 1
}

# 1. CLI via uv tool (uv picks/downloads a compatible Python >= 3.11 automatically)
Write-Output '== uv tool install/upgrade reverse-api-engineer'
$uvOut = & uv tool install reverse-api-engineer 2>&1
$uvCode = $LASTEXITCODE
Write-Output ('uv: ' + (Get-ExitText $uvOut))
if ($uvCode -ne 0) {
  Write-Output ('REVERSE_API_FAILED: uv tool install reverse-api-engineer failed (exit ' + $uvCode + ')')
  exit 1
}
$uvUp = & uv tool upgrade reverse-api-engineer 2>&1
if ($LASTEXITCODE -ne 0) { $warnings += 'uv tool upgrade reverse-api-engineer failed; using installed version' }

$binDir = Join-Path $homeDir '.local\bin'
if (Test-Path -LiteralPath $binDir) {
  $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
  if (-not (Test-PathEntry $userPath $binDir)) {
    $newPath = $binDir
    if (-not [string]::IsNullOrWhiteSpace($userPath)) { $newPath = $userPath.TrimEnd(';') + ';' + $binDir }
    [Environment]::SetEnvironmentVariable('Path', $newPath, 'User')
    Write-Output ('added to user PATH: ' + $binDir)
  }
  if (-not (Test-PathEntry $env:PATH $binDir)) { $env:PATH = $binDir + ';' + $env:PATH }
}

$cliCmd = Get-Command 'reverse-api-engineer' -ErrorAction SilentlyContinue
if ($null -eq $cliCmd) {
  $cliExe = Join-Path $binDir 'reverse-api-engineer.exe'
  if (Test-Path -LiteralPath $cliExe) { $cliCmd = $cliExe }
}
if ($null -eq $cliCmd) {
  Write-Output 'REVERSE_API_FAILED: reverse-api-engineer not found on PATH after uv tool install; check ~/.local/bin'
  exit 1
}
$cliPath = $cliCmd.Source
if ([string]::IsNullOrWhiteSpace($cliPath)) { $cliPath = [string]$cliCmd }
$verOut = & $cliPath --version 2>&1
Write-Output ('reverse-api-engineer --version: ' + (Get-ExitText $verOut))
if ($LASTEXITCODE -ne 0) {
  Write-Output 'REVERSE_API_FAILED: reverse-api-engineer --version failed'
  exit 1
}

# 2. Environment checks (warnings only)
$node = Get-Command 'node' -ErrorAction SilentlyContinue
if ($null -eq $node) {
  $warnings += 'node not found on PATH; agent mode needs Node.js 20.19+'
} else {
  $nodeVer = (& node --version 2>$null | Out-String).Trim()
  if ($nodeVer -match '^v?(\d+)\.(\d+)') {
    $major = [int]$Matches[1]; $minor = [int]$Matches[2]
    if ($major -lt 20 -or ($major -eq 20 -and $minor -lt 19)) {
      $warnings += ('node ' + $nodeVer + ' is too old for agent mode (needs 20.19+)')
    } else {
      Write-Output ('node ok: ' + $nodeVer)
    }
  }
}
$chromeCandidates = @(
  (Join-Path ${env:ProgramFiles} 'Google\Chrome\Application\chrome.exe'),
  (Join-Path ${env:ProgramFiles(x86)} 'Google\Chrome\Application\chrome.exe'),
  (Join-Path $env:LOCALAPPDATA 'Google\Chrome\Application\chrome.exe')
)
$chrome = $null
foreach ($c in $chromeCandidates) {
  if (-not [string]::IsNullOrWhiteSpace($c) -and (Test-Path -LiteralPath $c)) { $chrome = $c; break }
}
if ($null -eq $chrome) {
  $warnings += 'Chrome not found in standard paths; headed chrome-mcp and manual mode need Chrome 146+, or use --headless'
} else {
  try {
    $chromeVer = (Get-Item -LiteralPath $chrome).VersionInfo.ProductVersion
    $chromeMajor = 0
    if ($chromeVer -match '^(\d+)') { $chromeMajor = [int]$Matches[1] }
    if ($chromeMajor -gt 0 -and $chromeMajor -lt 146) {
      $warnings += ('Chrome ' + $chromeVer + ' is older than 146 required by headed chrome-mcp')
    } else {
      Write-Output ('chrome ok: ' + $chromeVer)
    }
  } catch {
    Write-Output ('chrome found: ' + $chrome)
  }
}

# 3. Official skill: sparse clone skills/reverse-api-engineer -> detected agent dirs
if ($SkipSkill) {
  Write-Output 'reverse-api-engineer skill sync: skipped (-SkipSkill)'
} else {
  Write-Output '== sync official reverse-api-engineer skill'
  $cloneDir = Join-Path $env:TEMP ('reverse-api-skill-src-' + [guid]::NewGuid().ToString('N'))
  try {
    $git = (Get-Command 'git').Source
    $oldEap = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    & $git -c http.version=HTTP/1.1 clone --quiet --depth 1 --filter=blob:none --sparse --branch $Ref $SkillRepoUrl $cloneDir 2>$null
    $cloneExit = $LASTEXITCODE
    if ($cloneExit -eq 0) {
      & $git -C $cloneDir -c http.version=HTTP/1.1 sparse-checkout set skills/reverse-api-engineer 2>$null
      $sparseExit = $LASTEXITCODE
    } else {
      $sparseExit = -1
    }
    $ErrorActionPreference = $oldEap
    if ($cloneExit -ne 0) { throw ('git clone failed (exit ' + $cloneExit + ')') }
    if ($sparseExit -ne 0) { throw ('git sparse-checkout failed (exit ' + $sparseExit + ')') }
    $src = Join-Path $cloneDir 'skills\reverse-api-engineer'
    if (-not (Test-Path -LiteralPath (Join-Path $src 'SKILL.md'))) { throw 'reverse-api-engineer/SKILL.md missing from clone' }
    $head = (& $git -C $cloneDir rev-parse --short HEAD 2>$null | Out-String).Trim()
    Write-Output ('skill source: ' + $SkillRepoUrl + ' @ ' + $Ref + ' (' + $head + ')')

    $targets = @()
    $primary = Join-Path $homeDir '.agents\skills'
    if (-not (Test-Path -LiteralPath $primary)) { New-Item -ItemType Directory -Force -Path $primary | Out-Null }
    $targets += $primary
    foreach ($candidate in @(
      (Join-Path $homeDir '.claude\skills'),
      (Join-Path $homeDir '.codex\skills'),
      (Join-Path $homeDir '.codebuddy\skills'),
      (Join-Path $homeDir '.workbuddy\skills'),
      (Join-Path $homeDir '.config\opencode\skills'),
      (Join-Path $homeDir '.cursor\skills'),
      (Join-Path $homeDir '.copilot\skills'),
      (Join-Path $homeDir '.gemini\antigravity\skills')
    )) {
      if (Test-Path -LiteralPath $candidate) { $targets += $candidate }
    }

    $installed = 0
    foreach ($targetDir in $targets) {
      $dest = Join-Path $targetDir 'reverse-api-engineer'
      if (Test-Path -LiteralPath $dest) {
        $agentLabel = Split-Path -Path $targetDir -Parent | Split-Path -Leaf
        $backupDest = Join-Path (Join-Path $backupRoot $agentLabel) 'reverse-api-engineer'
        $backupParent = Split-Path -Path $backupDest -Parent
        if (-not (Test-Path -LiteralPath $backupParent)) { New-Item -ItemType Directory -Force -Path $backupParent | Out-Null }
        Move-Item -LiteralPath $dest -Destination $backupDest -Force
      }
      Copy-Item -LiteralPath $src -Destination $dest -Recurse -Force
      $count = @(Get-ChildItem -LiteralPath $dest -Recurse -File).Count
      Write-Output ('installed: ' + $dest + ' files=' + $count)
      $installed++
    }
    Write-Output ('SKILL_INSTALLED dirs=' + $installed + ' ref=' + $Ref)
  } catch {
    $warnings += ('official reverse-api-engineer skill sync failed: ' + $_.Exception.Message)
  } finally {
    if (Test-Path -LiteralPath $cloneDir) { Remove-Item -LiteralPath $cloneDir -Recurse -Force -ErrorAction SilentlyContinue }
  }
}

# 4. Smoke
if ($SkipSmoke) {
  Write-Output 'smoke: skipped (-SkipSmoke)'
} else {
  $smoke = Join-Path $scriptDir 'smoke-reverse-api.ps1'
  if (-not (Test-Path -LiteralPath $smoke)) {
    $warnings += ('smoke script missing: ' + $smoke)
  } else {
    $smokeArgs = @{ Cli = $cliPath }
    if (-not $SkipSkill) { $smokeArgs['RequireSkill'] = $true }
    & $smoke @smokeArgs 2>&1 | ForEach-Object { Write-Output ([string]$_) }
    if ($LASTEXITCODE -ne 0) { $warnings += 'smoke failed' }
  }
}

foreach ($w in $warnings) { Write-Output ('WARNING: ' + $w) }
if ($warnings -contains 'smoke failed') {
  Write-Output 'REVERSE_API_FAILED: tools installed but smoke failed'
  exit 1
}
Write-Output 'REVERSE_API_READY'
exit 0
