# Configure Sheet MCP for Claude Code, Codex, OpenCode, and DSH profiles.
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File configure-mcp.ps1
#   powershell -NoProfile -ExecutionPolicy Bypass -File configure-mcp.ps1 -DshProfiles dsh-tui,web
#   powershell -NoProfile -ExecutionPolicy Bypass -File configure-mcp.ps1 -Url http://127.0.0.1:4100/mcp
#
# Contracts:
#   - Backs up each config file to <file>.bak-setsheet-<time> before writing.
#   - Claude Code and Codex use their official CLIs (user scope / global).
#   - OpenCode gets mcp.sheet { type: remote, url, enabled: true }.
#   - DSH profiles get an idempotent mcp-sheet stdio entry using sheet-mcp.exe --stdio.
#   - ASCII only for Windows PowerShell 5.1 compatibility.

param(
  [string] $Url = 'http://127.0.0.1:4100/mcp',
  [string] $InstallDir = '',
  [string[]] $DshProfiles = @('dsh-tui')
)

$ErrorActionPreference = 'Stop'
if ([string]::IsNullOrWhiteSpace($InstallDir)) {
  $InstallDir = Join-Path $env:LOCALAPPDATA 'Programs\Sheet'
}
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$homeDir = $env:USERPROFILE
$warnings = @()

function Backup-File([string] $Path) {
  if (Test-Path -LiteralPath $Path) {
    $bak = $Path + '.bak-setsheet-' + $stamp
    Copy-Item -LiteralPath $Path -Destination $bak -Force
    Write-Output ('backup: ' + $bak)
  }
}

$claude = Get-Command claude -ErrorAction SilentlyContinue
if ($null -ne $claude) {
  $claudeConfig = Join-Path $homeDir '.claude.json'
  Backup-File $claudeConfig
  & $claude.Source mcp remove sheet -s user 2>$null | Out-Null
  & $claude.Source mcp add --transport http --scope user sheet $Url 2>&1 | ForEach-Object { Write-Output ('claude: ' + [string]$_) }
  if ($LASTEXITCODE -ne 0) { $warnings += 'claude mcp add failed' }
  Write-Output ('claude_code: configured ' + $Url)
} else {
  Write-Output 'claude_code: SKIP (claude command not found)'
}

$codex = Get-Command codex -ErrorAction SilentlyContinue
if ($null -ne $codex) {
  $codexConfig = Join-Path $homeDir '.codex\config.toml'
  Backup-File $codexConfig
  & $codex.Source mcp remove sheet 2>$null | Out-Null
  & $codex.Source mcp add sheet --url $Url 2>&1 | ForEach-Object { Write-Output ('codex: ' + [string]$_) }
  if ($LASTEXITCODE -ne 0) { $warnings += 'codex mcp add failed' }
  Write-Output ('codex: configured ' + $Url)
} else {
  Write-Output 'codex: SKIP (codex command not found)'
}

$opencodeDir = Join-Path $homeDir '.config\opencode'
$opencodePath = Join-Path $opencodeDir 'opencode.json'
if (Test-Path -LiteralPath $opencodeDir) {
  Backup-File $opencodePath
  if (Test-Path -LiteralPath $opencodePath) {
    $raw = [IO.File]::ReadAllText($opencodePath)
    if ([string]::IsNullOrWhiteSpace($raw)) {
      $cfg = [pscustomobject]@{}
    } else {
      $cfg = $raw | ConvertFrom-Json
    }
  } else {
    $cfg = [pscustomobject]@{}
  }
  if ($null -eq $cfg) { $cfg = [pscustomobject]@{} }
  if ($null -eq $cfg.PSObject.Properties['mcp']) {
    $cfg | Add-Member -NotePropertyName mcp -NotePropertyValue ([pscustomobject]@{}) -Force
  }
  $mcp = $cfg.mcp
  if ($null -eq $mcp) {
    $mcp = [pscustomobject]@{}
    $cfg.mcp = $mcp
  }
  $sheetEntry = [pscustomobject]@{
    type = 'remote'
    url = $Url
    enabled = $true
  }
  if ($null -ne $mcp.PSObject.Properties['sheet']) {
    $mcp.sheet = $sheetEntry
  } else {
    $mcp | Add-Member -NotePropertyName sheet -NotePropertyValue $sheetEntry
  }
  $json = $cfg | ConvertTo-Json -Depth 20
  [IO.File]::WriteAllText($opencodePath, $json + "`n", (New-Object System.Text.UTF8Encoding($false)))
  Write-Output ('opencode: configured ' + $opencodePath + ' url=' + $Url)
} else {
  Write-Output ('opencode: SKIP (' + $opencodeDir + ' not found)')
  $warnings += 'opencode dir missing'
}

$sheetMcp = Join-Path $InstallDir 'sheet-mcp.exe'
if (-not (Test-Path -LiteralPath $sheetMcp)) {
  Write-Output ('dsh: SKIP (missing ' + $sheetMcp + ')')
  $warnings += 'sheet-mcp.exe missing'
} else {
  $sheetMcpYaml = $sheetMcp -replace '\\', '/'
  foreach ($dshProfile in $DshProfiles) {
    $patchPath = Join-Path $homeDir ('.dsh\profiles\' + $dshProfile + '\cordis.patch.yml')
    if (-not (Test-Path -LiteralPath $patchPath)) {
      Write-Output ('dsh[' + $dshProfile + ']: SKIP (missing ' + $patchPath + ')')
      $warnings += ('dsh profile missing: ' + $dshProfile)
      continue
    }
    $text = [IO.File]::ReadAllText($patchPath)
    if ($text -match '(?m)^\s*serverName:\s*sheet\s*$') {
      Write-Output ('dsh[' + $dshProfile + ']: already configured (serverName: sheet)')
      continue
    }
    Backup-File $patchPath
    $block = @(
      '',
      '# Sheet MCP: local-first design canvas over stdio (works even when the desktop window is closed)',
      '- insert:',
      '    - id: mcp-sheet',
      "      name: '@deepseek-ai/dsh-mcp-client'",
      '      config:',
      '        serverName: sheet',
      '        transport: stdio',
      ('        command: ' + $sheetMcpYaml),
      '        args: [ "--stdio" ]',
      '        cwd: !!js process.cwd()',
      ''
    ) -join "`n"
    if (-not $text.EndsWith("`n")) { $text += "`n" }
    $text += $block
    [IO.File]::WriteAllText($patchPath, $text, (New-Object System.Text.UTF8Encoding($false)))
    Write-Output ('dsh[' + $dshProfile + ']: configured ' + $patchPath)
    $dsh = Get-Command dsh -ErrorAction SilentlyContinue
    if ($null -ne $dsh) {
      try {
        $dump = @(& $dsh.Source --profile $dshProfile --dump-config 2>&1 | Out-String)
        if (($dump -join "`n") -match 'sheet-mcp') {
          Write-Output ('dsh[' + $dshProfile + ']: dump-config check OK')
        } else {
          Write-Output ('dsh[' + $dshProfile + ']: dump-config check did not show sheet-mcp')
          $warnings += ('dsh dump-config check failed: ' + $dshProfile)
        }
      } catch {
        Write-Output ('dsh[' + $dshProfile + ']: dump-config check skipped (' + $_.Exception.Message + ')')
      }
    }
  }
}

if ($warnings.Count -gt 0) {
  Write-Output ('MCP_CONFIGURED_WITH_WARNINGS: ' + ($warnings -join '; '))
  exit 1
}
Write-Output 'MCP_CONFIGURED'
