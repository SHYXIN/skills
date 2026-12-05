#requires -Version 5.1
<#
  Restore the dsh-tui files a previous apply.ps1 replaced.

  Exit codes:
    0  restored
    2  refused (no backup, unreadable manifest, missing target)
    1  failure (a restored file does not match the hash recorded at backup time)
#>
[CmdletBinding()]
param(
  [string] $BackupDir,
  [string] $TargetDir
)

$ErrorActionPreference = 'Stop'

function Stop-Refused([string] $message, [int] $code) {
  Write-Host "[refused] $message" -ForegroundColor Yellow
  exit $code
}

if ($env:DSH_HOME) { $dshHome = $env:DSH_HOME } else { $dshHome = Join-Path $env:USERPROFILE '.dsh' }

if (-not $BackupDir) {
  $root = Join-Path $dshHome 'backups'
  if (Test-Path -LiteralPath $root) {
    $latest = Get-ChildItem -LiteralPath $root -Directory -Filter 'dsh-tui-image-fix-*' |
      Sort-Object Name -Descending |
      Select-Object -First 1
    if ($latest) { $BackupDir = $latest.FullName }
  }
}
if (-not $BackupDir -or -not (Test-Path -LiteralPath $BackupDir)) {
  Stop-Refused 'no dsh-tui-image-fix backup found; nothing to restore' 2
}

$manifestPath = Join-Path $BackupDir 'manifest.json'
if (-not (Test-Path -LiteralPath $manifestPath)) {
  Stop-Refused "manifest.json missing in $BackupDir" 2
}
$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json

if (-not $TargetDir) { $TargetDir = $manifest.target }
if (-not $TargetDir) { Stop-Refused 'backup records no target; pass -TargetDir' 2 }
if (-not (Test-Path -LiteralPath $TargetDir)) {
  Stop-Refused "target not found: $TargetDir" 2
}
$TargetDir = (Resolve-Path -LiteralPath $TargetDir).Path

$relatives = @($manifest.files.PSObject.Properties | ForEach-Object { $_.Name })
if ($relatives.Count -eq 0) { Stop-Refused 'backup manifest lists no files' 2 }

foreach ($rel in $relatives) {
  $source = Join-Path $BackupDir ('lib\types\' + $rel)
  if (-not (Test-Path -LiteralPath $source)) { Stop-Refused "backup file missing: $rel" 2 }
}

foreach ($rel in $relatives) {
  $source = Join-Path $BackupDir ('lib\types\' + $rel)
  $destination = Join-Path $TargetDir ('lib\types\' + $rel)
  $parent = Split-Path -Parent $destination
  if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
  Copy-Item -LiteralPath $source -Destination $destination -Force
}

$mismatched = @()
foreach ($rel in $relatives) {
  $expected = $manifest.files.$rel
  $actual = (Get-FileHash -LiteralPath (Join-Path $TargetDir ('lib\types\' + $rel)) -Algorithm SHA256).Hash
  if ($expected -ne $actual) { $mismatched += $rel }
}
if ($mismatched.Count -gt 0) {
  Write-Host ("[fail] restored files do not match the backup hashes: {0}" -f ($mismatched -join ', ')) -ForegroundColor Red
  exit 1
}

Write-Host "[ok] restored $($relatives.Count) files into $TargetDir" -ForegroundColor Green
Write-Host ("     backup used: {0} (recorded version {1})" -f $BackupDir, $manifest.version)
Write-Host '     Restart every dsh-tui window to pick up the original build.'
exit 0
