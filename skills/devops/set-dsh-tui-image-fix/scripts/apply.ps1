#requires -Version 5.1
<#
  Apply the "skill gestures carry composer images" fix to an installed dsh-tui.

  Transitional: drop this skill once ccch1mneyyy/dsh-TUI#2174 ships in a release.
  Only the profile copy runs, so only the profile copy is patched.

  Exit codes:
    0  applied, or already present
    2  refused by a guard (version drift, missing target, missing asset)
    1  failure (the copy step auto-rolls back from the backup it just wrote)
#>
[CmdletBinding()]
param(
  [string] $TargetDir,
  [switch] $Force
)

$ErrorActionPreference = 'Stop'

$ExpectedVersion = '0.20.2'
$Files = @(
  'i18n.js',
  'dsh-adapter\channel\skill-catalog.js',
  'dsh-adapter\channel\composer-images.js',
  'dsh-adapter\channel\extensions.js'
)

$SkillRoot = Split-Path -Parent $PSScriptRoot
$AssetRoot = Join-Path $SkillRoot 'assets\lib\types'

function Stop-Refused([string] $message, [int] $code) {
  Write-Host "[refused] $message" -ForegroundColor Yellow
  exit $code
}

if ($env:DSH_HOME) { $dshHome = $env:DSH_HOME } else { $dshHome = Join-Path $env:USERPROFILE '.dsh' }

if (-not (Test-Path -LiteralPath $AssetRoot)) {
  Stop-Refused "assets missing: $AssetRoot" 2
}

if (-not $TargetDir) {
  $TargetDir = Join-Path $dshHome 'profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui'
}
if (-not (Test-Path -LiteralPath $TargetDir)) {
  Stop-Refused "dsh-tui profile install not found: $TargetDir. Install dsh-tui first, or pass -TargetDir." 2
}
$TargetDir = (Resolve-Path -LiteralPath $TargetDir).Path

$pkgPath = Join-Path $TargetDir 'package.json'
if (-not (Test-Path -LiteralPath $pkgPath)) {
  Stop-Refused "not a dsh-tui install (no package.json): $TargetDir" 2
}
$installedVersion = (Get-Content -LiteralPath $pkgPath -Raw | ConvertFrom-Json).version
if ($installedVersion -ne $ExpectedVersion -and -not $Force) {
  $message = "installed dsh-tui is $installedVersion, but these assets were built for $ExpectedVersion."
  $message = $message + ' Wait for this skill to follow the new version, build from source, or pass -Force after checking the file layout.'
  Stop-Refused $message 2
}

foreach ($rel in $Files) {
  if (-not (Test-Path -LiteralPath (Join-Path $TargetDir ('lib\types\' + $rel)))) {
    Stop-Refused "missing target file: lib\types\$rel" 2
  }
  if (-not (Test-Path -LiteralPath (Join-Path $AssetRoot $rel))) {
    Stop-Refused "missing asset: $rel" 2
  }
}

$extensionsPath = Join-Path $TargetDir 'lib\types\dsh-adapter\channel\extensions.js'
if (Select-String -LiteralPath $extensionsPath -Pattern 'bindAdmittedImages' -Quiet) {
  Write-Host "[ok] already patched: $TargetDir" -ForegroundColor Green
  Write-Host '     Nothing to do. Restart dsh-tui if you have not since applying.'
  exit 0
}

# Back up every file before the first write, with a machine-readable manifest.
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backupRoot = Join-Path $dshHome ('backups\dsh-tui-image-fix-' + $stamp)
if (-not (Test-Path -LiteralPath $backupRoot)) { New-Item -ItemType Directory -Force -Path $backupRoot | Out-Null }

$manifest = @{ target = $TargetDir; version = $installedVersion; files = @{} }
foreach ($rel in $Files) {
  $source = Join-Path $TargetDir ('lib\types\' + $rel)
  $destination = Join-Path $backupRoot ('lib\types\' + $rel)
  $parent = Split-Path -Parent $destination
  if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
  Copy-Item -LiteralPath $source -Destination $destination -Force
  $manifest.files[$rel] = (Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash
}
$manifest | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $backupRoot 'manifest.json') -Encoding UTF8

try {
  foreach ($rel in $Files) {
    Copy-Item -LiteralPath (Join-Path $AssetRoot $rel) -Destination (Join-Path $TargetDir ('lib\types\' + $rel)) -Force
  }
  foreach ($rel in $Files) {
    $want = (Get-FileHash -LiteralPath (Join-Path $AssetRoot $rel) -Algorithm SHA256).Hash
    $got = (Get-FileHash -LiteralPath (Join-Path $TargetDir ('lib\types\' + $rel)) -Algorithm SHA256).Hash
    if ($want -ne $got) { throw "hash mismatch after copy: $rel" }
  }
  $skillCatalogPath = Join-Path $TargetDir 'lib\types\dsh-adapter\channel\skill-catalog.js'
  $hasAdmission = Select-String -LiteralPath $skillCatalogPath -Pattern 'attachments: true' -Quiet
  $hasForwarding = Select-String -LiteralPath $extensionsPath -Pattern 'bindAdmittedImages' -Quiet
  if (-not ($hasAdmission -and $hasForwarding)) { throw 'patched files do not carry the expected markers' }
}
catch {
  Write-Host ("[fail] {0}" -f $_) -ForegroundColor Red
  Write-Host "       restoring the original files from $backupRoot" -ForegroundColor Yellow
  foreach ($rel in $Files) {
    Copy-Item -LiteralPath (Join-Path $backupRoot ('lib\types\' + $rel)) -Destination (Join-Path $TargetDir ('lib\types\' + $rel)) -Force
  }
  Write-Host '[rollback] original files restored' -ForegroundColor Yellow
  exit 1
}

Write-Host "[ok] patched: $TargetDir" -ForegroundColor Green
Write-Host ("     installed version: {0} (assets built for {1})" -f $installedVersion, $ExpectedVersion)
Write-Host "     backup: $backupRoot"
Write-Host '     Now RESTART every dsh-tui window, then paste an image into a skill gesture.'
exit 0
