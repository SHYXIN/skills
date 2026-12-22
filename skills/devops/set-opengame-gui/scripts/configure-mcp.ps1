# Configure OpenGame Game UI Database MCP for DSH profiles.
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File configure-mcp.ps1
#   powershell -NoProfile -ExecutionPolicy Bypass -File configure-mcp.ps1 -DshProfiles dsh-tui,web
#   powershell -NoProfile -ExecutionPolicy Bypass -File configure-mcp.ps1 -ProxyUrl http://127.0.0.1:7897
#   powershell -NoProfile -ExecutionPolicy Bypass -File configure-mcp.ps1 -SkipProxy
#
# Behavior:
#   - Idempotently adds mcp-opengame-gui (streamable-http, https://gui.opengame.io/mcp) to each
#     ~/.dsh/profiles/<profile>/cordis.patch.yml, backing up first.
#   - Writes HTTPS_PROXY/HTTP_PROXY/NO_PROXY to ~/.dsh/.env for DSH's dsh-http-proxy, unless
#     -SkipProxy. Proxy URL defaults to the Windows system proxy (registry).
#   - Validates each patched profile with `dsh --profile <p> --dump-config` when dsh is on PATH.
#   - ASCII only for Windows PowerShell 5.1 compatibility.

param(
  [string[]] $DshProfiles = @('dsh-tui'),
  [string] $Url = 'https://gui.opengame.io/mcp',
  [string] $ProxyUrl = '',
  [switch] $SkipProxy
)

$ErrorActionPreference = 'Stop'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$dshHome = $env:DSH_HOME
if ([string]::IsNullOrWhiteSpace($dshHome)) { $dshHome = Join-Path $env:USERPROFILE '.dsh' }
$warnings = @()

function Backup-File([string] $Path) {
  if (Test-Path -LiteralPath $Path) {
    $bak = $Path + '.bak-opengame-gui-' + $stamp
    Copy-Item -LiteralPath $Path -Destination $bak -Force
    Write-Output ('backup: ' + $bak)
  }
}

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
  } catch {
  }
  return ''
}

$dsh = Get-Command dsh -ErrorAction SilentlyContinue
foreach ($profile in $DshProfiles) {
  $patchPath = Join-Path $dshHome ('profiles\' + $profile + '\cordis.patch.yml')
  if (-not (Test-Path -LiteralPath $patchPath)) {
    Write-Output ('dsh[' + $profile + ']: SKIP (missing ' + $patchPath + ')')
    $warnings += ('dsh profile missing: ' + $profile)
    continue
  }
  $text = [IO.File]::ReadAllText($patchPath)
  if ($text -match '(?m)^\s*serverName:\s*opengame-gui\s*$') {
    Write-Output ('dsh[' + $profile + ']: already configured (serverName: opengame-gui)')
  } else {
    Backup-File $patchPath
    $block = @(
      '',
      '# OpenGame Game UI Database MCP (remote streamable-http; no API key)',
      '- insert:',
      '    - id: mcp-opengame-gui',
      "      name: '@deepseek-ai/dsh-mcp-client'",
      '      config:',
      '        serverName: opengame-gui',
      '        transport: streamable-http',
      ('        url: ' + $Url),
      ''
    ) -join "`n"
    if (-not $text.EndsWith("`n")) { $text += "`n" }
    $text += $block
    [IO.File]::WriteAllText($patchPath, $text, (New-Object System.Text.UTF8Encoding($false)))
    Write-Output ('dsh[' + $profile + ']: configured ' + $patchPath)
  }
  if ($null -ne $dsh) {
    try {
      $oldErrorAction = $ErrorActionPreference
      $ErrorActionPreference = 'Continue'
      $dump = @(& $dsh.Source --profile $profile --dump-config 2>&1 | Out-String)
      $ErrorActionPreference = $oldErrorAction
      if (($dump -join "`n") -match 'opengame-gui') {
        Write-Output ('dsh[' + $profile + ']: dump-config check OK')
      } else {
        Write-Output ('dsh[' + $profile + ']: dump-config check did not show opengame-gui')
        $warnings += ('dsh dump-config check failed: ' + $profile)
      }
    } catch {
      Write-Output ('dsh[' + $profile + ']: dump-config check skipped (' + $_.Exception.Message + ')')
    }
  }
}

if ($SkipProxy) {
  Write-Output 'proxy: skipped (-SkipProxy)'
} else {
  $effectiveProxy = $ProxyUrl
  if ([string]::IsNullOrWhiteSpace($effectiveProxy)) { $effectiveProxy = Get-SystemProxyUrl }
  if ([string]::IsNullOrWhiteSpace($effectiveProxy)) {
    Write-Output 'proxy: no -ProxyUrl and no Windows system proxy found; .env untouched'
    $warnings += 'no proxy URL for DSH .env (direct connection to gui.opengame.io may time out)'
  } else {
    if ($effectiveProxy -notmatch '^https?://') { $effectiveProxy = 'http://' + $effectiveProxy }
    $envPath = Join-Path $dshHome '.env'
    $envText = ''
    if (Test-Path -LiteralPath $envPath) {
      $envText = [IO.File]::ReadAllText($envPath)
      Backup-File $envPath
    }
    $lines = New-Object System.Collections.Generic.List[string]
    foreach ($line in ($envText -split "`r?`n")) { $lines.Add($line) }
    while ($lines.Count -gt 0 -and [string]::IsNullOrWhiteSpace($lines[$lines.Count - 1])) { $lines.RemoveAt($lines.Count - 1) }
    $keys = @{}
    for ($i = 0; $i -lt $lines.Count; $i++) {
      if ($lines[$i] -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$') { $keys[$Matches[1]] = $i }
    }
    $changed = $false
    foreach ($key in @('HTTPS_PROXY', 'HTTP_PROXY')) {
      if (-not $keys.ContainsKey($key)) {
        $lines.Add($key + '=' + $effectiveProxy)
        $changed = $true
        Write-Output ('proxy: added ' + $key + '=' + $effectiveProxy)
      } elseif ($lines[$keys[$key]].Trim() -ne ($key + '=' + $effectiveProxy)) {
        Write-Output ('proxy: kept existing ' + $key + '=' + ($lines[$keys[$key]] -split '=', 2)[1])
      }
    }
    $requiredNoProxy = @('*.deepexi.com', '*.deepexios.cn', '*.deepexiworks.cn', 'localhost', '127.0.0.1')
    if (-not $keys.ContainsKey('NO_PROXY')) {
      $lines.Add('NO_PROXY=' + ($requiredNoProxy -join ','))
      $changed = $true
      Write-Output ('proxy: added NO_PROXY=' + ($requiredNoProxy -join ','))
    } else {
      $existing = ($lines[$keys['NO_PROXY']] -split '=', 2)[1]
      $items = @($existing -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne '' })
      $missing = @($requiredNoProxy | Where-Object { $items -notcontains $_ })
      if ($missing.Count -gt 0) {
        $lines[$keys['NO_PROXY']] = 'NO_PROXY=' + (($items + $missing) -join ',')
        $changed = $true
        Write-Output ('proxy: merged NO_PROXY missing=' + ($missing -join ','))
      }
    }
    if ($changed) {
      $out = ($lines -join "`n") + "`n"
      [IO.File]::WriteAllText($envPath, $out, (New-Object System.Text.UTF8Encoding($false)))
      Write-Output ('proxy: wrote ' + $envPath + ' using ' + $effectiveProxy)
    } else {
      Write-Output ('proxy: already configured in ' + $envPath)
    }
  }
}

if ($warnings.Count -gt 0) {
  Write-Output ('OPENGAME_MCP_CONFIGURED_WITH_WARNINGS: ' + ($warnings -join '; '))
  exit 1
}
Write-Output 'OPENGAME_MCP_CONFIGURED'
