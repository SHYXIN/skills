# Install generic Excel prerequisites: Python packages + Anthropic xlsx skill (learn-kit attachments/poster also use them).
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-excel-env.ps1
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-excel-env.ps1 -ProxyUrl http://127.0.0.1:7897
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-excel-env.ps1 -LocalSource C:\path\to\skills\xlsx
#   ... -SkipPython / -SkipSkill
#
# Behavior:
#   - Ensures Python packages openpyxl, pandas, xlsxwriter, markitdown import (pip --user for missing).
#   - Sparse-clones anthropics/skills and installs skills/xlsx into existing agent skill dirs.
#   - Backs up an existing xlsx skill copy to %TEMP%\xlsx-skill-backup-<stamp> before replacing.
#   - Detects Excel desktop and LibreOffice (LibreOffice is reported but NOT installed).
#   - Runs scripts/smoke_excel.py.
#   - ASCII-only output for Windows PowerShell 5.1 compatibility.

param(
  [string] $ProxyUrl = '',
  [string] $LocalSource = '',
  [switch] $SkipPython,
  [switch] $SkipSkill
)

$ErrorActionPreference = 'Stop'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$homeDir = $env:USERPROFILE
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$skillDir = Split-Path -Parent $scriptDir
$warnings = @()
$repoUrl = 'https://github.com/anthropics/skills.git'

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

$python = Get-Command python -ErrorAction SilentlyContinue
if ($null -eq $python) {
  Write-Output 'EXCEL_ENV_FAILED: python not found on PATH'
  exit 1
}

Write-Output ('python: ' + $python.Source)

# --- Python packages ---
$packages = @('openpyxl', 'pandas', 'xlsxwriter', 'markitdown', 'pillow')
if ($SkipPython) {
  Write-Output 'python packages: skipped (-SkipPython)'
} else {
  $oldEA = $ErrorActionPreference
  $ErrorActionPreference = 'Continue'
  $missing = @()
  foreach ($pkg in $packages) {
    & $python.Source -c "import $pkg" 2>$null | Out-Null
    if ($LASTEXITCODE -ne 0) { $missing += $pkg } else { Write-Output ('python package ok: ' + $pkg) }
  }
  if ($missing.Count -gt 0) {
    Write-Output ('installing missing packages: ' + ($missing -join ' '))
    & $python.Source -m pip install --user --disable-pip-version-check @missing 2>&1 | ForEach-Object { Write-Output ('pip: ' + [string]$_) }
    $installExit = $LASTEXITCODE
    if ($installExit -ne 0) {
      Write-Output 'pip install failed; trying uv fallback (uv pip install --python ...)'
      $uv = Get-Command uv -ErrorAction SilentlyContinue
      if ($null -ne $uv) {
        & $uv.Source pip install --python $python.Source --break-system-packages --disable-pip-version-check @missing 2>&1 | ForEach-Object { Write-Output ('uv: ' + [string]$_) }
        $installExit = $LASTEXITCODE
      } else {
        Write-Output 'uv not found; cannot fallback. Install uv (https://docs.astral.sh/uv/) or use a Python where pip install --user works.'
      }
    }
    if ($installExit -ne 0) {
      $warnings += ('pip install failed: ' + ($missing -join ' '))
    }
  } else {
    Write-Output 'python packages: all present'
  }
  $ErrorActionPreference = $oldEA
}

# --- xlsx skill ---
$targetParents = @()
$primary = Join-Path $homeDir '.agents\skills'
if (-not (Test-Path -LiteralPath $primary)) { New-Item -ItemType Directory -Force -Path $primary | Out-Null }
$targetParents += $primary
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
  if (Test-Path -LiteralPath $candidate) { $targetParents += $candidate }
}

function Install-XlsxSkill([string] $SourceDir) {
  $required = @('SKILL.md', 'LICENSE.txt', 'scripts\recalc.py')
  foreach ($rel in $required) {
    if (-not (Test-Path -LiteralPath (Join-Path $SourceDir $rel))) {
      throw ('xlsx skill source looks incomplete, missing ' + $rel + ': ' + $SourceDir)
    }
  }
  $backupRoot = Join-Path $env:TEMP ('xlsx-skill-backup-' + $stamp)
  $installed = 0
  foreach ($parent in $targetParents) {
    $dest = Join-Path $parent 'xlsx'
    if (Test-Path -LiteralPath $dest) {
      $name = Split-Path -Path $parent -Parent | Split-Path -Leaf
      $bak = Join-Path (Join-Path $backupRoot $name) 'xlsx'
      $bakParent = Split-Path -Path $bak -Parent
      if (-not (Test-Path -LiteralPath $bakParent)) { New-Item -ItemType Directory -Force -Path $bakParent | Out-Null }
      Move-Item -LiteralPath $dest -Destination $bak -Force
    }
    Copy-Item -LiteralPath $SourceDir -Destination $dest -Recurse -Force
    $count = @(Get-ChildItem -LiteralPath $dest -Recurse -File).Count
    Write-Output ('xlsx installed: ' + $dest + ' files=' + $count)
    $installed++
  }
  Write-Output ('XLSX_SKILL_INSTALLED dirs=' + $installed)
}

if ($SkipSkill) {
  Write-Output 'xlsx skill: skipped (-SkipSkill)'
} else {
  $tmpClone = ''
  try {
    if (-not [string]::IsNullOrWhiteSpace($LocalSource)) {
      $src = $LocalSource
      Write-Output ('xlsx source: local ' + $src)
    } else {
      $git = Get-Command git -ErrorAction SilentlyContinue
      if ($null -eq $git) { throw 'git is required to fetch xlsx skill (or pass -LocalSource)' }
      $effectiveProxy = $ProxyUrl
      if ([string]::IsNullOrWhiteSpace($effectiveProxy)) { $effectiveProxy = Get-SystemProxyUrl }
      $tmpClone = Join-Path $env:TEMP ('xlsx-skill-src-' + [guid]::NewGuid().ToString('N'))
      $oldHttps = $env:HTTPS_PROXY; $oldHttp = $env:HTTP_PROXY
      if (-not [string]::IsNullOrWhiteSpace($effectiveProxy)) {
        $env:HTTPS_PROXY = $effectiveProxy; $env:HTTP_PROXY = $effectiveProxy
        Write-Output ('git proxy: ' + $effectiveProxy)
      }
      $oldEA = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
      & $git.Source -c http.version=HTTP/1.1 clone --quiet --depth 1 --filter=blob:none --sparse $repoUrl $tmpClone 2>$null
      $cloneExit = $LASTEXITCODE
      $sparseExit = -1
      if ($cloneExit -eq 0) {
        & $git.Source -C $tmpClone -c http.version=HTTP/1.1 sparse-checkout set skills/xlsx 2>$null
        $sparseExit = $LASTEXITCODE
      }
      $ErrorActionPreference = $oldEA
      if (-not [string]::IsNullOrWhiteSpace($effectiveProxy)) {
        $env:HTTPS_PROXY = $oldHttps; $env:HTTP_PROXY = $oldHttp
      }
      if ($cloneExit -ne 0) { throw "git clone failed (exit $cloneExit); retry with -ProxyUrl http://127.0.0.1:<port> or -LocalSource" }
      if ($sparseExit -ne 0) { throw "git sparse-checkout failed (exit $sparseExit)" }
      $src = Join-Path $tmpClone 'skills\xlsx'
      Write-Output ('xlsx source: ' + $repoUrl + ' @ ' + (& $git.Source -C $tmpClone rev-parse --short HEAD))
    }
    Install-XlsxSkill $src
  } catch {
    Write-Output ('[error] ' + $_.Exception.Message)
    $warnings += 'xlsx skill install failed'
  } finally {
    if (-not [string]::IsNullOrWhiteSpace($tmpClone) -and (Test-Path -LiteralPath $tmpClone)) {
      Remove-Item -LiteralPath $tmpClone -Recurse -Force -ErrorAction SilentlyContinue
    }
  }
}

# --- Excel / LibreOffice detection (report only) ---
$excelPath = ''
foreach ($regPath in @(
  'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\excel.exe',
  'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\App Paths\excel.exe',
  'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\excel.exe'
)) {
  if (Test-Path $regPath) {
    try { $excelPath = (Get-ItemProperty $regPath).'(default)' } catch { }
    if (-not [string]::IsNullOrWhiteSpace($excelPath)) { break }
  }
}
if ([string]::IsNullOrWhiteSpace($excelPath)) {
  $ex = Get-Command excel.exe -ErrorAction SilentlyContinue
  if ($null -ne $ex) { $excelPath = $ex.Source }
}
if ([string]::IsNullOrWhiteSpace($excelPath)) {
  Write-Output 'excel_desktop: not detected (optional; openpyxl still works)'
} else {
  Write-Output ('excel_desktop: ' + $excelPath)
}

$soffice = Get-Command soffice -ErrorAction SilentlyContinue
$librePath = ''
if ($null -ne $soffice) { $librePath = $soffice.Source }
if ([string]::IsNullOrWhiteSpace($librePath)) {
  foreach ($p in @(
    'C:\Program Files\LibreOffice\program\soffice.exe',
    'C:\Program Files (x86)\LibreOffice\program\soffice.exe'
  )) { if (Test-Path -LiteralPath $p) { $librePath = $p; break } }
}
if ([string]::IsNullOrWhiteSpace($librePath)) {
  Write-Output 'libreoffice: not found - xlsx scripts/recalc.py needs soffice on PATH; install later if you want automatic recalc'
} else {
  Write-Output ('libreoffice: ' + $librePath)
}

# --- Smoke test ---
$smoke = Join-Path $scriptDir 'smoke_excel.py'
if (Test-Path -LiteralPath $smoke) {
  Write-Output 'running smoke_excel.py ...'
  $oldEA = $ErrorActionPreference
  $ErrorActionPreference = 'Continue'
  & $python.Source $smoke 2>&1 | ForEach-Object { Write-Output ([string]$_) }
  $smokeExit = $LASTEXITCODE
  $ErrorActionPreference = $oldEA
  if ($smokeExit -ne 0) { $warnings += 'smoke_excel.py failed' }
} else {
  $warnings += 'smoke_excel.py missing'
}

if ($warnings.Count -gt 0) {
  Write-Output ('EXCEL_ENV_READY_WITH_WARNINGS: ' + ($warnings -join '; '))
  exit 1
}
Write-Output 'EXCEL_ENV_READY'
