# Install or update Sheet (Windows x64) from GitHub Releases.
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-sheet.ps1
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-sheet.ps1 -ZipPath C:\path\to\Sheet-windows-x64.zip
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-sheet.ps1 -ProxyUrl http://127.0.0.1:7897
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-sheet.ps1 -CheckOnly
#
# Contracts:
#   - Installs the official Sheet-windows-x64.zip release asset to %LOCALAPPDATA%\Programs\Sheet by default.
#   - Verifies SHA-256 against the release asset digest when available.
#   - Backs up an existing install to %TEMP%\sheet-install-backup-<time> before replacing it.
#   - Creates a Start Menu shortcut unless -NoShortcut is passed. Does not touch Sheet user data (%APPDATA%\Sheet).
#   - ASCII only for Windows PowerShell 5.1 compatibility.

param(
  [string] $Version = 'latest',
  [string] $InstallDir = '',
  [string] $ZipPath = '',
  [string] $ExpectedSha256 = '',
  [string] $ProxyUrl = '',
  [switch] $NoShortcut,
  [switch] $CheckOnly
)

$ErrorActionPreference = 'Stop'
try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12 } catch {}

if ([string]::IsNullOrWhiteSpace($InstallDir)) {
  $InstallDir = Join-Path $env:LOCALAPPDATA 'Programs\Sheet'
}

$repo = 'DeepanshuMishraa/sheet'
if ($Version -eq 'latest') {
  $api = "https://api.github.com/repos/$repo/releases/latest"
} else {
  $api = "https://api.github.com/repos/$repo/releases/tags/$Version"
}
$headers = @{ 'User-Agent' = 'set-sheet-skill' }
Write-Output ('release_api: ' + $api)
$release = $null
$metaError = ''
try {
  $release = Invoke-RestMethod -Uri $api -Headers $headers -Method Get
} catch {
  $metaError = $_.Exception.Message
  $gh = Get-Command gh -ErrorAction SilentlyContinue
  if ($null -ne $gh) {
    Write-Output 'release_api_fallback: gh api'
    try {
      if ($Version -eq 'latest') {
        $ghText = @(& gh api "repos/$repo/releases/latest" 2>$null | Out-String)
      } else {
        $ghText = @(& gh api "repos/$repo/releases/tags/$Version" 2>$null | Out-String)
      }
      $joined = ($ghText -join "`n").Trim()
      if ($joined.StartsWith('{')) { $release = $joined | ConvertFrom-Json }
    } catch {
    }
  }
  if ($null -eq $release) {
    Write-Output ('release_api_failed: ' + $metaError)
  }
}
if ($null -eq $release) {
  if ([string]::IsNullOrWhiteSpace($ZipPath) -and -not $CheckOnly) {
    throw ('Cannot read GitHub release metadata: ' + $metaError + '. Pass -ZipPath <local zip> (optionally -ExpectedSha256) or authenticate gh.')
  }
  $tag = 'unknown'
  $asset = $null
  $expectedHash = ''
  if (-not [string]::IsNullOrWhiteSpace($ExpectedSha256)) { $expectedHash = $ExpectedSha256.ToLower() }
  Write-Output 'latest_tag: UNKNOWN'
  Write-Output 'expected_sha256: <unavailable>'
} else {
  $tag = [string]$release.tag_name
  $assets = @($release.assets | Where-Object { $_.name -eq 'Sheet-windows-x64.zip' } | Select-Object -First 1)
  if ($assets.Count -eq 0) { throw "No Sheet-windows-x64.zip asset found in release $tag" }
  $asset = $assets[0]
  $expectedHash = ''
  $digest = [string]$asset.digest
  if ($digest -match '^sha256:([0-9a-fA-F]{64})$') { $expectedHash = $Matches[1].ToLower() }
  if (-not [string]::IsNullOrWhiteSpace($ExpectedSha256)) { $expectedHash = $ExpectedSha256.ToLower() }
  Write-Output ('latest_tag: ' + $tag)
  Write-Output ('asset: ' + $asset.name + ' bytes=' + $asset.size)
  Write-Output ('expected_sha256: ' + $(if ($expectedHash) { $expectedHash } else { '<not provided by API>' }))
}
Write-Output ('install_dir: ' + $InstallDir + ' exists=' + (Test-Path -LiteralPath $InstallDir))

if ($CheckOnly) {
  foreach ($file in @('Sheet.exe', 'sheet-mcp.exe')) {
    $p = Join-Path $InstallDir $file
    Write-Output ('installed_' + $file + ': ' + (Test-Path -LiteralPath $p))
  }
  Write-Output 'CHECK_ONLY_DONE'
  exit 0
}

$download = ''
if (-not [string]::IsNullOrWhiteSpace($ZipPath)) {
  if (-not (Test-Path -LiteralPath $ZipPath)) { throw "ZipPath not found: $ZipPath" }
  $download = $ZipPath
  Write-Output ('using_local_zip: ' + $download)
} else {
  $download = Join-Path $env:TEMP ('Sheet-' + $tag + '-windows-x64.zip')
  $needDownload = $true
  if (Test-Path -LiteralPath $download) {
    $existingHash = (Get-FileHash -LiteralPath $download -Algorithm SHA256).Hash.ToLower()
    if ($expectedHash -and ($existingHash -eq $expectedHash)) {
      $needDownload = $false
      Write-Output ('reusing_cached_zip: ' + $download)
    }
  }
  if ($needDownload) {
    $curl = Get-Command curl.exe -ErrorAction SilentlyContinue
    $downloaded = $false
    if ($null -ne $curl) {
      $curlArgs = @('-L', '--fail', '--silent', '--show-error', '--retry', '3', '--retry-all-errors', '--connect-timeout', '20', '-o', $download)
      if (-not [string]::IsNullOrWhiteSpace($ProxyUrl)) { $curlArgs += @('-x', $ProxyUrl) }
      $curlArgs += [string]$asset.browser_download_url
      Write-Output ('downloading_with_curl: ' + [string]$asset.browser_download_url)
      & $curl.Source @curlArgs
      if ($LASTEXITCODE -eq 0) { $downloaded = $true }
    }
    if (-not $downloaded) {
      Write-Output ('downloading_with_invoke_webrequest: ' + [string]$asset.browser_download_url)
      if (-not [string]::IsNullOrWhiteSpace($ProxyUrl)) {
        Invoke-WebRequest -Uri ([string]$asset.browser_download_url) -OutFile $download -Proxy $ProxyUrl -UseBasicParsing
      } else {
        Invoke-WebRequest -Uri ([string]$asset.browser_download_url) -OutFile $download -UseBasicParsing
      }
    }
  }
}

if (-not (Test-Path -LiteralPath $download)) { throw 'Download did not produce a zip file' }
$actualHash = (Get-FileHash -LiteralPath $download -Algorithm SHA256).Hash.ToLower()
Write-Output ('actual_sha256: ' + $actualHash)
if ($expectedHash -and ($actualHash -ne $expectedHash)) {
  throw "SHA-256 mismatch: expected $expectedHash but got $actualHash. If the CDN is flaky, retry or pass -ProxyUrl/-ZipPath."
}

$extract = Join-Path $env:TEMP ('sheet-extract-' + [guid]::NewGuid().ToString('N'))
try {
  Expand-Archive -LiteralPath $download -DestinationPath $extract -Force
  $sourceRoot = Join-Path $extract 'Sheet'
  if (-not (Test-Path -LiteralPath (Join-Path $sourceRoot 'Sheet.exe'))) {
    if (Test-Path -LiteralPath (Join-Path $extract 'Sheet.exe')) {
      $sourceRoot = $extract
    } else {
      throw 'Sheet.exe not found inside the release archive'
    }
  }
  if (-not (Test-Path -LiteralPath (Join-Path $sourceRoot 'sheet-mcp.exe'))) {
    throw 'sheet-mcp.exe not found inside the release archive'
  }

  $backupDir = ''
  if (Test-Path -LiteralPath $InstallDir) {
    if (Test-Path -LiteralPath (Join-Path $InstallDir 'Sheet.exe')) {
      $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
      $backupDir = Join-Path $env:TEMP ('sheet-install-backup-' + $stamp)
      try {
        Move-Item -LiteralPath $InstallDir -Destination $backupDir -Force
      } catch {
        throw "Cannot replace existing install at $InstallDir (close Sheet and retry): $($_.Exception.Message)"
      }
      Write-Output ('backed_up_existing_install: ' + $backupDir)
    } else {
      Remove-Item -LiteralPath $InstallDir -Recurse -Force
    }
  }
  $parent = Split-Path -Path $InstallDir -Parent
  if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
  Move-Item -LiteralPath $sourceRoot -Destination $InstallDir
} finally {
  if (Test-Path -LiteralPath $extract) { Remove-Item -LiteralPath $extract -Recurse -Force -ErrorAction SilentlyContinue }
}

$shortcut = ''
if (-not $NoShortcut) {
  $shortcut = Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs\Sheet.lnk'
  $shortcutParent = Split-Path -Path $shortcut -Parent
  if (-not (Test-Path -LiteralPath $shortcutParent)) { New-Item -ItemType Directory -Force -Path $shortcutParent | Out-Null }
  $ws = New-Object -ComObject WScript.Shell
  $sc = $ws.CreateShortcut($shortcut)
  $sc.TargetPath = Join-Path $InstallDir 'Sheet.exe'
  $sc.WorkingDirectory = $InstallDir
  $sc.IconLocation = (Join-Path $InstallDir 'Sheet.exe') + ',0'
  $sc.Description = 'Sheet - local-first design canvas'
  $sc.Save()
  Write-Output ('shortcut: ' + $shortcut)
}

$ok = (Test-Path -LiteralPath (Join-Path $InstallDir 'Sheet.exe')) -and (Test-Path -LiteralPath (Join-Path $InstallDir 'sheet-mcp.exe'))
if (-not $ok) { throw "Install verification failed under $InstallDir" }
Write-Output ('SHEET_INSTALLED version=' + $tag + ' dir=' + $InstallDir + ' sha256=' + $actualHash)
