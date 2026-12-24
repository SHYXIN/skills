# Install/update OfficeCLI, its base skill and all 10 specialized agent skills on Windows.
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-officecli.ps1
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-officecli.ps1 -ProxyUrl http://127.0.0.1:7897
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-officecli.ps1 -Version v1.0.166
#   ... -LocalBinary C:\path\to\officecli-win-x64.exe -SkipExtraSkills / -SkipSkills / -SkipSmoke
#
# Behavior:
#   - Resolves the latest GitHub release (or -Version), downloads asset + SHA256SUMS.
#   - Verifies SHA256, backs up an existing binary, installs to ~/.local/bin.
#   - Ensures ~/.local/bin is on the user PATH.
#   - Runs `officecli --version`.
#   - Runs `officecli skills install` (base) and installs all 10 specialized skills
#     (pptx, word, excel, word-form, morph-ppt, morph-ppt-3d, pitch-deck,
#     academic-paper, data-dashboard, financial-model); -SkipExtraSkills skips the 10.
#   - Runs scripts/smoke-officecli.ps1 (docx / xlsx / pptx).
#   - ASCII-only output for Windows PowerShell 5.1 compatibility.

param(
  [string] $Version = '',
  [string] $ProxyUrl = '',
  [string] $LocalBinary = '',
  [switch] $SkipExtraSkills,
  [switch] $SkipSkills,
  [switch] $SkipSmoke
)

$ErrorActionPreference = 'Stop'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$homeDir = $env:USERPROFILE
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$warnings = @()
$repo = 'iOfficeAI/OfficeCLI'
$extraSkills = @('pptx', 'word', 'excel', 'word-form', 'morph-ppt', 'morph-ppt-3d', 'pitch-deck', 'academic-paper', 'data-dashboard', 'financial-model')

function Get-SystemProxyUrl {
  try {
    $reg = Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings' -ErrorAction Stop
    if ([int]$reg.ProxyEnable -eq 1 -and -not [string]::IsNullOrWhiteSpace([string]$reg.ProxyServer)) {
      $server = [string]$reg.ProxyServer
      if ($server -match '=') {
        $parts = @{}
        foreach ($part in ($server -split ';')) {
          if ($part -match '^([^=]+)=(.+)$') { $parts[$Matches[1].Trim().ToLower()] = $Matches[2].Trim() }
        }
        if ($parts.ContainsKey('https')) { $server = $parts['https'] }
        elseif ($parts.ContainsKey('http')) { $server = $parts['http'] }
        else { $server = '' }
      }
      if (-not [string]::IsNullOrWhiteSpace($server)) {
        if ($server -notmatch '^https?://') { $server = 'http://' + $server }
        return $server
      }
    }
  } catch { }
  return ''
}

function Test-PathEntry([string] $pathValue, [string] $dir) {
  if ([string]::IsNullOrWhiteSpace($pathValue)) { return $false }
  $norm = $dir.TrimEnd([char]'\').TrimEnd([char]'/').ToLowerInvariant()
  foreach ($p in ($pathValue -split ';')) {
    $q = $p.Trim().TrimEnd([char]'\').TrimEnd([char]'/').ToLowerInvariant()
    if ($q -eq $norm) { return $true }
  }
  return $false
}

if ($env:OS -ne 'Windows_NT') {
  Write-Output 'OFFICECLI_ENV_FAILED: this script targets Windows. On macOS/Linux use the official installer: curl -fsSL https://raw.githubusercontent.com/iOfficeAI/OfficeCLI/main/install.sh | bash'
  exit 1
}

$proxy = $ProxyUrl
if ([string]::IsNullOrWhiteSpace($proxy)) { $proxy = Get-SystemProxyUrl }
$iwrParams = @{ UseBasicParsing = $true; Headers = @{ 'User-Agent' = 'set-officecli' } }
if (-not [string]::IsNullOrWhiteSpace($proxy)) {
  $iwrParams['Proxy'] = $proxy
  Write-Output ('proxy: ' + $proxy)
}

$arch = [string]$env:PROCESSOR_ARCHITECTURE
try {
  if ($PSVersionTable.PSVersion.Major -ge 6) {
    $arch = [string][System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture
  }
} catch { }
if ($arch -match 'ARM64|Arm64') { $assetName = 'officecli-win-arm64.exe' } else { $assetName = 'officecli-win-x64.exe' }
Write-Output ('arch: ' + $arch + ' -> ' + $assetName)

try {
  if ([string]::IsNullOrWhiteSpace($Version)) {
    $latest = Invoke-RestMethod -Uri ('https://api.github.com/repos/' + $repo + '/releases/latest') @iwrParams
    $tag = [string]$latest.tag_name
  } else {
    $tag = $Version.Trim()
    if ($tag -notmatch '^v') { $tag = 'v' + $tag }
  }
  if ([string]::IsNullOrWhiteSpace($tag)) { throw 'could not resolve release tag' }
  Write-Output ('release: ' + $tag)
} catch {
  Write-Output ('OFFICECLI_ENV_FAILED: cannot resolve release: ' + $_.Exception.Message)
  exit 1
}

$tmp = Join-Path $env:TEMP ('officecli-setup-' + $stamp)
New-Item -ItemType Directory -Path $tmp -Force | Out-Null
$binary = Join-Path $tmp $assetName

try {
  if (-not [string]::IsNullOrWhiteSpace($LocalBinary)) {
    if (-not (Test-Path -LiteralPath $LocalBinary)) { throw ('local binary not found: ' + $LocalBinary) }
    Copy-Item -LiteralPath $LocalBinary -Destination $binary -Force
    $warnings += 'local binary used; SHA256 not checked'
    Write-Output ('using local binary: ' + $LocalBinary)
  } else {
    $base = 'https://github.com/' + $repo + '/releases/download/' + $tag
    $sumsUrl = $base + '/SHA256SUMS'
    $binUrl = $base + '/' + $assetName
    Write-Output ('downloading: ' + $binUrl)
    Invoke-WebRequest -Uri $sumsUrl @iwrParams -OutFile (Join-Path $tmp 'SHA256SUMS')
    Invoke-WebRequest -Uri $binUrl @iwrParams -OutFile $binary
    $sums = Get-Content -LiteralPath (Join-Path $tmp 'SHA256SUMS')
    $line = $sums | Where-Object { $_ -match ([regex]::Escape($assetName)) } | Select-Object -First 1
    if (-not $line) { throw ('SHA256SUMS has no entry for ' + $assetName) }
    $expected = ($line -split '\s+')[0].ToLower()
    $actual = (Get-FileHash -LiteralPath $binary -Algorithm SHA256).Hash.ToLower()
    if ($actual -ne $expected) { throw ('SHA256 mismatch for ' + $assetName) }
    Write-Output ('sha256 ok: ' + $actual)
  }
} catch {
  Write-Output ('OFFICECLI_ENV_FAILED: ' + $_.Exception.Message)
  Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue
  exit 1
}

$binDir = Join-Path $homeDir '.local\bin'
if (-not (Test-Path -LiteralPath $binDir)) { New-Item -ItemType Directory -Path $binDir -Force | Out-Null }
$target = Join-Path $binDir 'officecli.exe'
if (Test-Path -LiteralPath $target) {
  $backupDir = Join-Path $env:TEMP ('officecli-backup-' + $stamp)
  New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
  Copy-Item -LiteralPath $target -Destination (Join-Path $backupDir 'officecli.exe') -Force
  Write-Output ('backup: ' + (Join-Path $backupDir 'officecli.exe'))
}
Copy-Item -LiteralPath $binary -Destination $target -Force
Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue

$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
if (-not (Test-PathEntry $userPath $binDir)) {
  $newPath = $binDir
  if (-not [string]::IsNullOrWhiteSpace($userPath)) { $newPath = $userPath.TrimEnd(';') + ';' + $binDir }
  [Environment]::SetEnvironmentVariable('Path', $newPath, 'User')
  Write-Output ('added to user PATH: ' + $binDir)
}
if (-not (Test-PathEntry $env:PATH $binDir)) { $env:PATH = $binDir + ';' + $env:PATH }

$versionOut = & $target --version 2>&1
$versionCode = $LASTEXITCODE
if ($versionCode -ne 0) {
  Write-Output ('OFFICECLI_ENV_FAILED: officecli --version failed: ' + (($versionOut | ForEach-Object { [string]$_ }) -join ' '))
  exit 1
}
Write-Output ('officecli --version: ' + (($versionOut | ForEach-Object { [string]$_ }) -join ' '))

if ($SkipSkills) {
  Write-Output 'skills install: skipped (-SkipSkills)'
} else {
  $skillOut = & $target skills install 2>&1
  $skillCode = $LASTEXITCODE
  $skillOut | ForEach-Object { Write-Output ('skills: ' + [string]$_) }
  if ($skillCode -ne 0) { $warnings += 'officecli skills install failed' }

  if ($SkipExtraSkills) {
    Write-Output 'extra skills: skipped (-SkipExtraSkills)'
  } else {
    foreach ($extraSkill in $extraSkills) {
      $extraOut = & $target skills install $extraSkill 2>&1
      $extraCode = $LASTEXITCODE
      $extraOut | ForEach-Object { Write-Output ('skills[' + $extraSkill + ']: ' + [string]$_) }
      if ($extraCode -ne 0) { $warnings += ('officecli skills install failed: ' + $extraSkill) }
    }
  }
}

if ($SkipSmoke) {
  Write-Output 'smoke: skipped (-SkipSmoke)'
} else {
  $smoke = Join-Path $scriptDir 'smoke-officecli.ps1'
  if (-not (Test-Path -LiteralPath $smoke)) {
    $warnings += ('smoke script missing: ' + $smoke)
  } else {
    & $smoke -OfficeCli $target 2>&1 | ForEach-Object { Write-Output ([string]$_) }
    if ($LASTEXITCODE -ne 0) { $warnings += 'smoke failed' }
  }
}

foreach ($w in $warnings) { Write-Output ('WARNING: ' + $w) }
if ($warnings -contains 'smoke failed') {
  Write-Output 'OFFICECLI_ENV_FAILED: binary installed but smoke failed'
  exit 1
}
Write-Output 'OFFICECLI_ENV_READY'
exit 0
