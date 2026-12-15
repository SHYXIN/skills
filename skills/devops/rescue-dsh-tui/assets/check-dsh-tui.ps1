# dsh-tui fork status check (READ-ONLY).
#   powershell -NoProfile -File check-dsh-tui.ps1 -Repo <path to the dsh-tui source clone>
# Read-only by contract: it never writes, renames or deletes anything.
# ASCII only: Windows PowerShell 5.1 reads .ps1 as ANSI, so non-ASCII text garbles.
param(
  [string] $Repo = ''
)

$pkg = Join-Path $env:USERPROFILE '.dsh\profiles\dsh-tui\node_modules\@deepseek-harness-tui\dsh-tui'
$globalRoot = ''
try { $globalRoot = (Join-Path (npm root -g) '@deepseek-harness-tui\dsh-tui') } catch { $globalRoot = '' }

function Get-PkgVersion([string] $dir) {
  if ([string]::IsNullOrEmpty($dir)) { return 'UNKNOWN' }
  $p = Join-Path $dir 'package.json'
  if (-not (Test-Path $p)) { return 'MISSING' }
  try { return (Get-Content $p -Raw | ConvertFrom-Json).version } catch { return 'UNREADABLE' }
}

Write-Output '== dsh-tui status =='
$dshVersion = 'MISSING'
try { $dshVersion = ((& dsh --version 2>&1) -join ' ') } catch { $dshVersion = 'MISSING' }
Write-Output ('dsh        : ' + $dshVersion)
Write-Output ('launcher   : ' + (Get-PkgVersion $globalRoot))
Write-Output ('profile    : ' + (Get-PkgVersion $pkg))
Write-Output ('profileDir : ' + $pkg)

$libDir = Join-Path $pkg 'lib'
if (Test-Path $libDir) {
  Write-Output ('lib files  : ' + (Get-ChildItem $libDir -Recurse -File).Count)
} else {
  Write-Output 'lib files  : MISSING'
}
Write-Output ('nested lib : ' + (Test-Path (Join-Path $libDir 'lib')))

$binPkg = Join-Path $pkg 'bin\dsh-tui.js'
if ([string]::IsNullOrEmpty($Repo)) {
  Write-Output 'bin match  : SKIP (pass -Repo <source clone>)'
} elseif ((Test-Path $binPkg) -and (Test-Path (Join-Path $Repo 'bin\dsh-tui.js'))) {
  $same = (Get-FileHash $binPkg -Algorithm SHA256).Hash -eq (Get-FileHash (Join-Path $Repo 'bin\dsh-tui.js') -Algorithm SHA256).Hash
  Write-Output ('bin match  : ' + $same)
} else {
  Write-Output 'bin match  : SKIP (package bin or source bin missing)'
}

# The failure this guards against is `the dsh-tui profile has no dsh-tui row`,
# so assert that row specifically, not a fork-specific fingerprint.
$patch = Join-Path $pkg 'cordis.patch.yml'
if (Test-Path $patch) {
  Write-Output ('dsh-tui row: ' + (Select-String -Path $patch -Pattern '^\s*- id: dsh-tui\b' -Quiet))
} else {
  Write-Output 'dsh-tui row: MISSING (no cordis.patch.yml in the package)'
}

$profilePatch = Join-Path $env:USERPROFILE '.dsh\profiles\dsh-tui\cordis.patch.yml'
Write-Output ('user patch : ' + (Test-Path $profilePatch))
Write-Output ('ghost log  : ' + (Test-Path (Join-Path $env:USERPROFILE '.dsh-tui\ghost.log')))

Write-Output ''
Write-Output '== dsh-tui doctor =='
try { & dsh-tui doctor 2>&1 | Select-Object -First 8 } catch { Write-Output 'doctor FAILED to run' }
