# T3 Code relay client (cloudflared) diagnosis and repair for Windows.
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File fix-relay-client.ps1
#   powershell -NoProfile -ExecutionPolicy Bypass -File fix-relay-client.ps1 -Fix
#   powershell -NoProfile -ExecutionPolicy Bypass -File fix-relay-client.ps1 -Fix -Proxy http://127.0.0.1:7897
#   powershell -NoProfile -ExecutionPolicy Bypass -File fix-relay-client.ps1 -BaseDir D:\t3
#
# Contract:
#   - Default (no -Fix): READ-ONLY. Reads the T3 Code trace log, the installed server.asar,
#     the managed binary, and proxy hints. Never downloads, writes, or deletes.
#   - -Fix: only handles reason=download_failed (or no failure record yet, e.g. a fresh machine).
#     Downloads the pinned cloudflared release through -Proxy / env proxy / Windows system proxy /
#     direct, verifies the pinned sha256 and version, then installs it into T3's managed directory.
#     Refuses when the latest recorded failure is a different reason.
#   - Windows only. Windows PowerShell 5.1 compatible. ASCII output only (BOM-less .ps1).

param(
  [switch] $Fix,
  [string] $Proxy = '',
  [string] $BaseDir = '',
  [string] $ServerAsar = ''
)

$ErrorActionPreference = 'Stop'

# Fallback constants: T3 Code 0.1.18, cloudflared 2026.12.2. The installed server.asar is preferred.
$FallbackVersion = '2026.12.2'
$MinOverrideVersion = '2026.10.3'
$FallbackAssets = @{
  'win32-x64' = @{
    Url = 'https://github.com/cloudflare/cloudflared/releases/download/2026.12.2/cloudflared-windows-amd64.exe'
    Sha256 = '6957105acaf646bd45a85f651057bde93738a7124dc41d6324f8abfe530a7264'
  }
  'win32-arm64' = @{
    Url = 'https://github.com/cloudflare/cloudflared/releases/download/2026.12.2/cloudflared-windows-amd64.exe'
    Sha256 = '6957105acaf646bd45a85f651057bde93738a7124dc41d6324f8abfe530a7264'
  }
}

function Write-Section([string] $Title) {
  Write-Output ''
  Write-Output ('== ' + $Title + ' ==')
}

function Resolve-BaseDir {
  if (-not [string]::IsNullOrWhiteSpace($BaseDir)) { return [System.IO.Path]::GetFullPath($BaseDir) }
  if (-not [string]::IsNullOrWhiteSpace($env:T3CODE_HOME)) { return [System.IO.Path]::GetFullPath($env:T3CODE_HOME) }
  $userHome = [Environment]::GetEnvironmentVariable('T3CODE_HOME', 'User')
  if (-not [string]::IsNullOrWhiteSpace($userHome)) { return [System.IO.Path]::GetFullPath($userHome) }
  return (Join-Path $HOME '.t3')
}

function Get-PlatformKey {
  $arch = 'x64'
  if ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64' -or $env:PROCESSOR_ARCHITEW6432 -eq 'ARM64') { $arch = 'arm64' }
  return ('win32-' + $arch)
}

function Find-ServerAsar {
  $candidates = @()
  if (-not [string]::IsNullOrWhiteSpace($ServerAsar)) {
    $candidates += $ServerAsar
  } else {
    $programs = Join-Path $env:LOCALAPPDATA 'Programs'
    $candidates += (Join-Path (Join-Path (Join-Path $programs 't3code') 'resources') 'server.asar')
    if (Test-Path -LiteralPath $programs) {
      Get-ChildItem -LiteralPath $programs -Directory -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match '^t3' } |
        ForEach-Object {
          $candidates += (Join-Path (Join-Path $_.FullName 'resources') 'server.asar')
        }
    }
  }
  foreach ($candidate in $candidates) {
    if (Test-Path -LiteralPath $candidate) { return $candidate }
  }
  return $null
}

function Get-PinnedFromServerAsar([string] $Path, [string] $PlatformKey) {
  if ([string]::IsNullOrWhiteSpace($Path) -or -not (Test-Path -LiteralPath $Path)) { return $null }
  try {
    $encoding = [System.Text.Encoding]::GetEncoding(28591)
    $pattern = '"' + [regex]::Escape($PlatformKey) + '":\{url:`([^`]+)`,sha256:`([0-9a-f]{64})`,archive:`([^`]+)`\}'
    $versionPattern = 'releases/download/(\d{4}\.\d{1,2}\.\d+)/'
    $chunkSize = 8 * 1024 * 1024
    $overlap = 8192
    $stream = [System.IO.File]::Open($Path, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
    try {
      $length = $stream.Length
      $start = 0L
      while ($start -lt $length) {
        $readLength = [int][Math]::Min([long]($chunkSize + $overlap), $length - $start)
        $buffer = New-Object byte[] $readLength
        $stream.Position = $start
        $read = 0
        while ($read -lt $readLength) {
          $n = $stream.Read($buffer, $read, $readLength - $read)
          if ($n -le 0) { break }
          $read += $n
        }
        $text = $encoding.GetString($buffer, 0, $read)
        $match = [regex]::Match($text, $pattern)
        if ($match.Success) {
          $url = $match.Groups[1].Value
          $sha = $match.Groups[2].Value
          $versionMatch = [regex]::Match($url, $versionPattern)
          if ($versionMatch.Success) {
            return @{
              Version = $versionMatch.Groups[1].Value
              Url = $url
              Sha256 = $sha
              Source = 'server.asar'
            }
          }
        }
        $start += $chunkSize
      }
    } finally {
      $stream.Close()
    }
  } catch {
    return $null
  }
  return $null
}

function Get-Pinned([string] $PlatformKey) {
  $asarPath = Find-ServerAsar
  $fromAsar = Get-PinnedFromServerAsar $asarPath $PlatformKey
  if ($null -ne $fromAsar) { return $fromAsar }
  $asset = $FallbackAssets[$PlatformKey]
  if ($null -eq $asset) { return $null }
  return @{
    Version = $FallbackVersion
    Url = $asset.Url
    Sha256 = $asset.Sha256
    Source = 'built-in fallback'
  }
}

function Invoke-NativeQuiet([string] $FilePath, [string[]] $Arguments) {
  $old = $ErrorActionPreference
  $ErrorActionPreference = 'Continue'
  try {
    $output = & $FilePath @Arguments 2>&1 | Out-String
    return @{ Output = $output; ExitCode = $LASTEXITCODE }
  } catch {
    return @{ Output = ''; ExitCode = -1 }
  } finally {
    $ErrorActionPreference = $old
  }
}

function Get-ExecutableVersion([string] $Path) {
  if ([string]::IsNullOrWhiteSpace($Path) -or -not (Test-Path -LiteralPath $Path)) { return $null }
  $result = Invoke-NativeQuiet $Path @('--version')
  $match = [regex]::Match([string]$result.Output, '(\d{4})\.(\d{1,2})\.(\d+)')
  if ($match.Success) {
    return ($match.Groups[1].Value + '.' + $match.Groups[2].Value + '.' + $match.Groups[3].Value)
  }
  return $null
}

function Compare-Version([string] $Left, [string] $Right) {
  try { return ([version]$Left).CompareTo([version]$Right) } catch { return -1 }
}

function Get-ReasonFromMessage([string] $Message) {
  if ([string]::IsNullOrWhiteSpace($Message)) { return 'unknown' }
  if ($Message -match 'Could not download the relay client') { return 'download_failed' }
  if ($Message -match 'Could not read the downloaded relay client binary') { return 'download_failed' }
  if ($Message -match 'checksum did not match') { return 'invalid_checksum' }
  if ($Message -match 'Could not verify the downloaded relay client checksum') { return 'validation_failed' }
  if ($Message -match 'Another relay client installation is still in progress') { return 'install_locked' }
  if ($Message -match 'does not provide a managed relay client binary') { return 'unsupported_platform' }
  if ($Message -match 'T3CODE_CLOUDFLARED_PATH must point to') { return 'override_missing' }
  if ($Message -match 'did not run') { return 'validation_failed' }
  if ($Message -match 'reports version') { return 'validation_failed' }
  if ($Message -match '^Could not ') { return 'write_failed' }
  return 'unknown'
}

function Convert-UnixNanoToMs([string] $Value) {
  if ($Value -match '^\d+$') {
    if ($Value.Length -gt 13) { $Value = $Value.Substring(0, 13) }
    try { return [long]$Value } catch { return $null }
  }
  return $null
}

function Get-LatestInstallFailure([string] $BaseDir) {
  $logsDir = Join-Path (Join-Path $BaseDir 'userdata') 'logs'
  if (-not (Test-Path -LiteralPath $logsDir)) { return $null }
  # Trace files rotate (server.trace.ndjson.1, .2, ...); the newest file with a match holds the latest failure.
  $files = @()
  try {
    $files = @(Get-ChildItem -LiteralPath $logsDir -File -ErrorAction SilentlyContinue |
      Where-Object { $_.Name -match 'trace\.ndjson' } |
      Sort-Object LastWriteTime -Descending)
  } catch {
    return $null
  }
  foreach ($file in $files) {
    $text = $null
    try { $text = [System.IO.File]::ReadAllText($file.FullName) } catch { continue }
    $marker = 'RelayClientInstallFailedError'
    $idx = $text.LastIndexOf($marker)
    if ($idx -lt 0) { continue }
    $lineStart = $text.LastIndexOf("`n", $idx)
    if ($lineStart -lt 0) { $lineStart = 0 } else { $lineStart = $lineStart + 1 }
    $lineEnd = $text.IndexOf("`n", $idx)
    if ($lineEnd -lt 0) { $lineEnd = $text.Length }
    $line = $text.Substring($lineStart, $lineEnd - $lineStart).Trim()
    if ([string]::IsNullOrWhiteSpace($line)) { continue }
    $message = $null
    $nano = $null
    try {
      $obj = $line | ConvertFrom-Json
      if ($null -ne $obj.events) {
        foreach ($event in @($obj.events)) {
          $attrs = $event.attributes
          if ($null -eq $attrs) { continue }
          if ([string]$attrs.'exception.type' -ne 'RelayClientInstallFailedError') { continue }
          $message = [string]$attrs.'exception.message'
          $nano = [string]$event.timeUnixNano
          break
        }
      }
      if ([string]::IsNullOrWhiteSpace($nano)) { $nano = [string]$obj.endTimeUnixNano }
    } catch {
      $m = [regex]::Match($line, '"exception\.message":"((?:[^"\\]|\\.)*)"')
      if ($m.Success) { $message = $m.Groups[1].Value }
      $t = [regex]::Match($line, '"endTimeUnixNano":"?(\d+)')
      if ($t.Success) { $nano = $t.Groups[1].Value }
    }
    if ([string]::IsNullOrWhiteSpace($message)) { continue }
    $ms = Convert-UnixNanoToMs $nano
    if ($null -eq $ms) { $ms = 0L }
    return @{
      Ms = $ms
      Message = $message
      Reason = (Get-ReasonFromMessage $message)
      File = $file.Name
    }
  }
  return $null
}

function Normalize-Proxy([string] $Value) {
  if ([string]::IsNullOrWhiteSpace($Value)) { return '' }
  $v = $Value.Trim()
  if ($v -notmatch '^[a-zA-Z][a-zA-Z0-9+.-]*://') { $v = 'http://' + $v }
  return $v.TrimEnd('/')
}

function Protect-ProxyForDisplay([string] $Value) {
  return ($Value -replace '://[^/@]+@', '://***@')
}

function Get-RegistryProxy {
  try {
    $settings = Get-ItemProperty -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings' -ErrorAction Stop
    if ([int]$settings.ProxyEnable -ne 1) { return '' }
    $server = [string]$settings.ProxyServer
    if ([string]::IsNullOrWhiteSpace($server)) { return '' }
    if ($server -match '=') {
      $map = @{}
      foreach ($part in $server.Split(';')) {
        $eq = $part.IndexOf('=')
        if ($eq -gt 0) {
          $map[$part.Substring(0, $eq).Trim().ToLowerInvariant()] = $part.Substring($eq + 1).Trim()
        }
      }
      if ($map.ContainsKey('https')) { return (Normalize-Proxy $map['https']) }
      if ($map.ContainsKey('http')) { return (Normalize-Proxy $map['http']) }
      return ''
    }
    return (Normalize-Proxy $server)
  } catch {
    return ''
  }
}

function Get-ProxyCandidates {
  $list = @()
  $explicit = Normalize-Proxy $Proxy
  if ($explicit.Length -gt 0) {
    $list += @{ Label = '-Proxy'; Value = $explicit }
  } else {
    if (-not [string]::IsNullOrWhiteSpace($env:HTTPS_PROXY)) {
      $list += @{ Label = 'env HTTPS_PROXY'; Value = (Normalize-Proxy $env:HTTPS_PROXY) }
    }
    if (-not [string]::IsNullOrWhiteSpace($env:HTTP_PROXY)) {
      $value = Normalize-Proxy $env:HTTP_PROXY
      $known = $false
      foreach ($entry in $list) { if ($entry.Value -eq $value) { $known = $true } }
      if (-not $known) { $list += @{ Label = 'env HTTP_PROXY'; Value = $value } }
    }
    $registry = Get-RegistryProxy
    if ($registry.Length -gt 0) {
      $known = $false
      foreach ($entry in $list) { if ($entry.Value -eq $registry) { $known = $true } }
      if (-not $known) { $list += @{ Label = 'registry'; Value = $registry } }
    }
  }
  $list += @{ Label = 'direct'; Value = '' }
  return $list
}

function Format-ProxyCandidates($Candidates) {
  $parts = @()
  foreach ($entry in $Candidates) {
    if ($entry.Value.Length -eq 0) { $parts += $entry.Label }
    else { $parts += ($entry.Label + '=' + (Protect-ProxyForDisplay $entry.Value)) }
  }
  return ($parts -join ' | ')
}

function Get-Sha256([string] $Path) {
  return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Invoke-Download([string] $Url, [string] $OutFile, [string] $ProxyUrl) {
  $curl = Get-Command curl.exe -ErrorAction SilentlyContinue
  if ($null -ne $curl) {
    $curlArgs = @('-fsSL', '--connect-timeout', '20', '--max-time', '600', '--retry', '1', '-o', $OutFile)
    if ($ProxyUrl.Length -gt 0) { $curlArgs += @('-x', $ProxyUrl) }
    $curlArgs += $Url
    $result = Invoke-NativeQuiet 'curl.exe' $curlArgs
    if ($result.ExitCode -eq 0 -and (Test-Path -LiteralPath $OutFile) -and (Get-Item -LiteralPath $OutFile).Length -gt 0) {
      return $true
    }
    $detail = (([string]$result.Output) -replace '\s+', ' ').Trim()
    if ($detail.Length -gt 300) { $detail = $detail.Substring(0, 300) }
    Write-Output ('  curl failed (exit ' + $result.ExitCode + '): ' + $detail)
    return $false
  }
  try {
    [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor [System.Net.SecurityProtocolType]::Tls12
    $request = @{ Uri = $Url; OutFile = $OutFile; UseBasicParsing = $true; TimeoutSec = 600 }
    if ($ProxyUrl.Length -gt 0) { $request['Proxy'] = $ProxyUrl }
    Invoke-WebRequest @request | Out-Null
    return ((Test-Path -LiteralPath $OutFile) -and (Get-Item -LiteralPath $OutFile).Length -gt 0)
  } catch {
    Write-Output ('  Invoke-WebRequest failed: ' + $_.Exception.Message)
    return $false
  }
}

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if ($env:OS -ne 'Windows_NT') {
  Write-Output 'ERROR: this script supports Windows only.'
  exit 1
}

$platformKey = Get-PlatformKey
$baseDir = Resolve-BaseDir
$pinned = Get-Pinned $platformKey

Write-Section 'T3 Code relay client diagnosis'
Write-Output ('BASE_DIR: ' + $baseDir)
Write-Output ('PLATFORM: ' + $platformKey)

if ($null -eq $pinned) {
  Write-Output ('PINNED_RELEASE: not available for ' + $platformKey)
  Write-Output 'VERDICT: unsupported_platform (T3 Code publishes no managed cloudflared binary for this platform)'
  exit 0
}

$managedDir = Join-Path (Join-Path (Join-Path (Join-Path $baseDir 'tools') 'cloudflared') $pinned.Version) $platformKey
$managedPath = Join-Path $managedDir 'cloudflared.exe'
$managedStatus = 'missing'
$managedVersion = $null
if (Test-Path -LiteralPath $managedPath) {
  $managedVersion = Get-ExecutableVersion $managedPath
  if ($managedVersion -eq $pinned.Version) { $managedStatus = 'available' } else { $managedStatus = 'invalid' }
}

$override = $env:T3CODE_CLOUDFLARED_PATH
if ([string]::IsNullOrWhiteSpace($override)) { $override = [Environment]::GetEnvironmentVariable('T3CODE_CLOUDFLARED_PATH', 'User') }
if ([string]::IsNullOrWhiteSpace($override)) { $override = [Environment]::GetEnvironmentVariable('T3CODE_CLOUDFLARED_PATH', 'Machine') }
$overrideVersion = $null
$overrideUsable = $false
if (-not [string]::IsNullOrWhiteSpace($override)) {
  $overrideVersion = Get-ExecutableVersion $override
  if ($null -ne $overrideVersion -and (Compare-Version $overrideVersion $MinOverrideVersion) -ge 0) { $overrideUsable = $true }
}

$failure = Get-LatestInstallFailure $baseDir
$proxyCandidates = Get-ProxyCandidates

Write-Output ('PINNED_VERSION: ' + $pinned.Version + ' (source: ' + $pinned.Source + ')')
Write-Output ('PINNED_URL: ' + $pinned.Url)
Write-Output ('PINNED_SHA256: ' + $pinned.Sha256)
Write-Output ('MANAGED_PATH: ' + $managedPath)
if ($managedStatus -eq 'missing') {
  Write-Output ('MANAGED_STATUS: missing')
} else {
  $shownVersion = '(unreadable)'
  if ($null -ne $managedVersion) { $shownVersion = $managedVersion }
  Write-Output ('MANAGED_STATUS: ' + $managedStatus + ' (version ' + $shownVersion + ')')
}
if ([string]::IsNullOrWhiteSpace($override)) {
  Write-Output 'OVERRIDE_ENV: (not set)'
} else {
  $shownOverrideVersion = '(unreadable)'
  if ($null -ne $overrideVersion) { $shownOverrideVersion = $overrideVersion }
  Write-Output ('OVERRIDE_ENV: ' + $override + ' (version ' + $shownOverrideVersion + ', usable=' + $overrideUsable + ')')
}
if ($null -eq $failure) {
  Write-Output 'LATEST_INSTALL_FAILURE: (none found in trace)'
} else {
  $timeText = '(unknown time)'
  if ($failure.Ms -gt 0) {
    try { $timeText = [DateTimeOffset]::FromUnixTimeMilliseconds($failure.Ms).LocalDateTime.ToString('yyyy-MM-dd HH:mm:ss') } catch {}
  }
  Write-Output ('LATEST_INSTALL_FAILURE: ' + $timeText + ' reason=' + $failure.Reason + ' message="' + $failure.Message + '" [' + $failure.File + ']')
}
Write-Output ('PROXY_CANDIDATES: ' + (Format-ProxyCandidates $proxyCandidates))

$ready = ($managedStatus -eq 'available') -or $overrideUsable
$verdict = ''
if ($managedStatus -eq 'available') {
  $verdict = 'ready: managed relay client is installed'
} elseif ($overrideUsable) {
  $verdict = 'ready: T3CODE_CLOUDFLARED_PATH override is usable'
} elseif ($null -ne $failure -and $failure.Reason -eq 'download_failed') {
  $verdict = 'fixable: download_failed (run again with -Fix)'
} elseif ($null -ne $failure) {
  $verdict = 'needs-manual: reason=' + $failure.Reason + ' (-Fix does not handle this reason)'
} else {
  $verdict = 'unknown: no install failure in trace and managed binary is missing (trigger T3 Connect setup, then re-run)'
}
Write-Output ('VERDICT: ' + $verdict)

if (-not $Fix) {
  exit 0
}

Write-Section 'T3 Code relay client repair'

if ($managedStatus -eq 'available') {
  Write-Output 'RESULT: already installed; nothing to do.'
  exit 0
}
if ($overrideUsable) {
  Write-Output 'RESULT: already usable via T3CODE_CLOUDFLARED_PATH; nothing to do.'
  exit 0
}
if (-not [string]::IsNullOrWhiteSpace($override)) {
  Write-Output 'REFUSED: T3CODE_CLOUDFLARED_PATH is set but not usable. Fix or remove that environment variable first, then re-run.'
  exit 1
}
if ($null -ne $failure -and $failure.Reason -ne 'download_failed') {
  Write-Output ('REFUSED: latest install failure reason is ' + $failure.Reason + ', not download_failed. -Fix only handles download_failed.')
  exit 1
}

$tempDir = Join-Path $env:TEMP ('t3-relay-client-' + [guid]::NewGuid().ToString('N'))
$downloaded = $false
try {
  New-Item -ItemType Directory -Path $tempDir -Force | Out-Null
  $tempExe = Join-Path $tempDir 'cloudflared.exe'

  foreach ($entry in $proxyCandidates) {
    $label = $entry.Label
    $proxyUrl = $entry.Value
    if ($proxyUrl.Length -gt 0) {
      Write-Output ('Downloading ' + $pinned.Version + ' via ' + $label + ' (' + (Protect-ProxyForDisplay $proxyUrl) + ') ...')
    } else {
      Write-Output ('Downloading ' + $pinned.Version + ' via ' + $label + ' ...')
    }
    if (Test-Path -LiteralPath $tempExe) { Remove-Item -LiteralPath $tempExe -Force -ErrorAction SilentlyContinue }
    $ok = Invoke-Download $pinned.Url $tempExe $proxyUrl
    if (-not $ok) { continue }
    $actualSha = Get-Sha256 $tempExe
    if ($actualSha -ne $pinned.Sha256) {
      Write-Output ('  sha256 mismatch: got ' + $actualSha + ', expected ' + $pinned.Sha256 + '; trying next candidate.')
      Remove-Item -LiteralPath $tempExe -Force -ErrorAction SilentlyContinue
      continue
    }
    $downloaded = $true
    Write-Output '  download verified: sha256 matches the pinned release.'
    break
  }

  if (-not $downloaded) {
    Write-Output 'RESULT: failed to download the pinned relay client. Check the network or pass -Proxy <url>, then retry.'
    exit 1
  }

  $downloadedVersion = Get-ExecutableVersion $tempExe
  if ($downloadedVersion -ne $pinned.Version) {
    $shown = '(unreadable)'
    if ($null -ne $downloadedVersion) { $shown = $downloadedVersion }
    Write-Output ('RESULT: failed to validate the downloaded binary (version ' + $shown + ', expected ' + $pinned.Version + ').')
    exit 1
  }

  New-Item -ItemType Directory -Path $managedDir -Force | Out-Null
  $stagedPath = $managedPath + '.' + [guid]::NewGuid().ToString('N') + '.tmp'
  try {
    Copy-Item -LiteralPath $tempExe -Destination $stagedPath -Force
    Move-Item -LiteralPath $stagedPath -Destination $managedPath -Force
  } catch {
    if (Test-Path -LiteralPath $stagedPath) { Remove-Item -LiteralPath $stagedPath -Force -ErrorAction SilentlyContinue }
    Write-Output ('RESULT: failed to install into ' + $managedDir + ': ' + $_.Exception.Message)
    Write-Output 'Close T3 Code and retry, or check that the directory is writable.'
    exit 1
  }

  $installedSha = Get-Sha256 $managedPath
  $installedVersion = Get-ExecutableVersion $managedPath
  if ($installedSha -ne $pinned.Sha256 -or $installedVersion -ne $pinned.Version) {
    Write-Output ('RESULT: post-install verification failed (sha256=' + $installedSha + ', version=' + $installedVersion + ').')
    exit 1
  }

  Write-Output ('RESULT: installed ' + $managedPath)
  Write-Output 'NEXT: go back to T3 Code, open the T3 Connect setup dialog and click Continue. No restart needed.'
  exit 0
} finally {
  if (Test-Path -LiteralPath $tempDir) { Remove-Item -LiteralPath $tempDir -Recurse -Force -ErrorAction SilentlyContinue }
}
