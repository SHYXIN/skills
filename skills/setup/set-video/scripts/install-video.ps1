# Install/upgrade the agent video editing + voiceover toolchain on Windows:
#   splice-cli (agent-first video editing CLI, MIT, bundled splice skill)
#   edge-tts   (free Microsoft Edge neural TTS CLI, mp3 + srt, no API key)
# and sync the bundled splice skill to every detected agent skill directory.
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-video.ps1
#   ... -SkipSmoke
#   ... -SkipSkillSync
#
# Behavior:
#   - Checks node/npm/uv/python, installs/upgrades splice-cli (npm -g) and edge-tts (uv tool).
#   - Ensures ~/.local/bin (uv tool bin dir) is on the user PATH.
#   - Runs splice --version and splice doctor (tries `splice ffmpeg install` once if unusable).
#   - Runs splice-skill plus `--dir` for detected agent skill dirs (codebuddy/workbuddy/...).
#   - Runs scripts/smoke-video.ps1 (edge-tts -> split_srt.py -> splice render -> ffprobe).
#   - ASCII-only output for Windows PowerShell 5.1 compatibility.

param(
  [string] $NpmPackage = 'splice-cli',
  [string] $EdgeTtsPackage = 'edge-tts',
  [switch] $SkipSmoke,
  [switch] $SkipSkillSync
)

$ErrorActionPreference = 'Continue'
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$homeDir = $env:USERPROFILE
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
  Write-Output 'VIDEO_ENV_FAILED: install-video.ps1 targets Windows. On macOS/Linux run the manual steps in SKILL.md (npm i -g splice-cli; uv tool install edge-tts; splice-skill; pwsh scripts/smoke-video.ps1).'
  exit 1
}

foreach ($tool in @('node', 'npm')) {
  if ($null -eq (Get-Command $tool -ErrorAction SilentlyContinue)) {
    Write-Output ('VIDEO_ENV_FAILED: ' + $tool + ' not found on PATH (Node.js is required for splice-cli)')
    exit 1
  }
}
if ($null -eq (Get-Command 'uv' -ErrorAction SilentlyContinue)) {
  Write-Output 'VIDEO_ENV_FAILED: uv not found on PATH (required to install edge-tts; see https://docs.astral.sh/uv/)'
  exit 1
}
if ($null -eq (Get-Command 'python' -ErrorAction SilentlyContinue) -and $null -eq (Get-Command 'py' -ErrorAction SilentlyContinue)) {
  $warnings += 'python not found on PATH; split_srt.py smoke needs Python 3'
}

# 1. splice-cli via npm
Write-Output ('== npm install -g ' + $NpmPackage)
$npmOut = & npm install -g $NpmPackage 2>&1
$npmCode = $LASTEXITCODE
Write-Output ('npm: ' + (Get-ExitText $npmOut))
if ($npmCode -ne 0) {
  Write-Output ('VIDEO_ENV_FAILED: npm install -g ' + $NpmPackage + ' failed (exit ' + $npmCode + ')')
  exit 1
}
$spliceCmd = Get-Command 'splice' -ErrorAction SilentlyContinue
if ($null -eq $spliceCmd) {
  Write-Output 'VIDEO_ENV_FAILED: splice not found on PATH after npm install; check your npm global prefix is on PATH'
  exit 1
}
$versionOut = & splice --version 2>&1
Write-Output ('splice --version: ' + (Get-ExitText $versionOut))

# 2. edge-tts via uv tool
Write-Output ('== uv tool install/upgrade ' + $EdgeTtsPackage)
$uvOut = & uv tool install $EdgeTtsPackage 2>&1
$uvCode = $LASTEXITCODE
Write-Output ('uv: ' + (Get-ExitText $uvOut))
if ($uvCode -ne 0) {
  Write-Output ('VIDEO_ENV_FAILED: uv tool install ' + $EdgeTtsPackage + ' failed (exit ' + $uvCode + ')')
  exit 1
}
$uvUp = & uv tool upgrade $EdgeTtsPackage 2>&1
if ($LASTEXITCODE -ne 0) { $warnings += ('uv tool upgrade ' + $EdgeTtsPackage + ' failed; using installed version') }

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

$edgeCmd = Get-Command 'edge-tts' -ErrorAction SilentlyContinue
if ($null -eq $edgeCmd) {
  $edgeExe = Join-Path $binDir 'edge-tts.exe'
  if (Test-Path -LiteralPath $edgeExe) { $edgeCmd = $edgeExe }
}
if ($null -eq $edgeCmd) {
  Write-Output 'VIDEO_ENV_FAILED: edge-tts not found on PATH after uv tool install; check ~/.local/bin'
  exit 1
}
$edgeVersion = & edge-tts --version 2>&1
Write-Output ('edge-tts --version: ' + (Get-ExitText $edgeVersion))

# 3. splice doctor
Write-Output '== splice doctor'
$doctorRaw = (& splice doctor 2>$null | Out-String).Trim()
try { $doctor = $doctorRaw | ConvertFrom-Json } catch {
  Write-Output ('VIDEO_ENV_FAILED: splice doctor did not print JSON: ' + $doctorRaw)
  exit 1
}
if ($doctor.ok -ne $true) {
  Write-Output 'splice doctor not ok; trying: splice ffmpeg install'
  & splice ffmpeg install 2>&1 | ForEach-Object { Write-Output ('ffmpeg: ' + [string]$_) }
  $doctorRaw = (& splice doctor 2>$null | Out-String).Trim()
  try { $doctor = $doctorRaw | ConvertFrom-Json } catch { }
  if ($null -eq $doctor -or $doctor.ok -ne $true) {
    Write-Output ('VIDEO_ENV_FAILED: splice doctor not ok after ffmpeg install: ' + $doctorRaw)
    exit 1
  }
}
Write-Output ('doctor ok: ffmpeg_source=' + $doctor.ffmpeg_source + ' libass=' + $doctor.filters.libass + ' font=' + $doctor.font)
if ($doctor.filters.libass -ne $true) { $warnings += 'ffmpeg lacks libass; text/captions will not render (run splice ffmpeg install)' }

# 4. sync the bundled splice skill to detected agent dirs
if ($SkipSkillSync) {
  Write-Output 'splice skill sync: skipped (-SkipSkillSync)'
} else {
  Write-Output '== sync splice skill to detected agent dirs'
  if ($null -eq (Get-Command 'splice-skill' -ErrorAction SilentlyContinue)) {
    $warnings += 'splice-skill not found; bundled splice skill was not synced'
  } else {
    $skillOut = & splice-skill 2>&1
    if ($LASTEXITCODE -ne 0) { $warnings += 'splice-skill failed for default agent dirs' }
    Write-Output ('splice-skill: ' + (Get-ExitText $skillOut))
    $extraRoots = @(
      (Join-Path $homeDir '.codebuddy\skills'),
      (Join-Path $homeDir '.workbuddy\skills'),
      (Join-Path $homeDir '.codex\skills'),
      (Join-Path $homeDir '.config\opencode\skills'),
      (Join-Path $homeDir '.cursor\skills'),
      (Join-Path $homeDir '.copilot\skills'),
      (Join-Path $homeDir '.gemini\antigravity\skills')
    )
    foreach ($root in $extraRoots) {
      if (Test-Path -LiteralPath $root) {
        & splice-skill --dir $root --quiet 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) { $warnings += ('splice-skill --dir failed: ' + $root) }
        else { Write-Output ('synced: ' + (Join-Path $root 'splice')) }
      }
    }
  }
}

# 5. smoke
if ($SkipSmoke) {
  Write-Output 'smoke: skipped (-SkipSmoke)'
} else {
  $smoke = Join-Path $scriptDir 'smoke-video.ps1'
  if (-not (Test-Path -LiteralPath $smoke)) {
    $warnings += ('smoke script missing: ' + $smoke)
  } else {
    & $smoke 2>&1 | ForEach-Object { Write-Output ([string]$_) }
    if ($LASTEXITCODE -ne 0) { $warnings += 'smoke failed' }
  }
}

foreach ($w in $warnings) { Write-Output ('WARNING: ' + $w) }
if ($warnings -contains 'smoke failed') {
  Write-Output 'VIDEO_ENV_FAILED: tools installed but smoke failed'
  exit 1
}
Write-Output 'VIDEO_ENV_READY'
exit 0
