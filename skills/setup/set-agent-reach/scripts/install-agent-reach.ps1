# Install/upgrade Agent-Reach on Windows:
#   uv tool install <official GitHub Release zip> -> agent-reach setup -> skill sync -> smoke.
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File install-agent-reach.ps1
#   ... -SkipSetup  -SkipUpdate  -SkipAgentSync  -SkipSmoke

param(
  [switch] $SkipSetup,
  [switch] $SkipUpdate,
  [switch] $SkipAgentSync,
  [switch] $SkipSmoke
)

$ErrorActionPreference = 'Continue'
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$homeDir = $env:USERPROFILE
$releaseUrl = 'https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip'
$localBin = Join-Path $homeDir '.local\bin'

function Get-OutputText {
  param($Output)
  return (($Output | ForEach-Object { [string]$_ }) -join "`n")
}

function Add-LocalBin {
  if (Test-Path -LiteralPath $localBin) {
    $current = [string] $env:Path
    if (-not ($current -split ';' | Where-Object { $_.Trim().TrimEnd('\').ToLowerInvariant() -eq $localBin.TrimEnd('\').ToLowerInvariant() })) {
      $env:Path = $localBin + ';' + $env:Path
    }
  }
}

function Find-AgentReach {
  Add-LocalBin
  $cmd = Get-Command 'agent-reach' -ErrorAction SilentlyContinue
  if ($null -ne $cmd) { return $cmd.Source }
  $exe = Join-Path $localBin 'agent-reach.exe'
  if (Test-Path -LiteralPath $exe) { return $exe }
  return $null
}

if ($env:OS -ne 'Windows_NT') {
  Write-Output 'AGENT_REACH_ENV_FAILED: this installer targets Windows. On macOS/Linux run the commands in SKILL.md.'
  exit 1
}

# 1. Ensure uv.
$uv = Get-Command 'uv' -ErrorAction SilentlyContinue
if ($null -eq $uv -and -not (Test-Path -LiteralPath (Join-Path $localBin 'uv.exe'))) {
  Write-Output '== uv not found; installing official uv'
  $uvInstall = 'irm https://astral.sh/uv/install.ps1 | iex'
  $uvOut = & powershell -NoProfile -ExecutionPolicy Bypass -Command $uvInstall 2>&1
  $uvCode = $LASTEXITCODE
  Write-Output (Get-OutputText $uvOut)
  if ($uvCode -ne 0) {
    Write-Output ('AGENT_REACH_ENV_FAILED: uv install failed (exit ' + $uvCode + '); install uv manually from https://docs.astral.sh/uv/')
    exit 1
  }
  Add-LocalBin
  $uv = Get-Command 'uv' -ErrorAction SilentlyContinue
}
if ($null -eq $uv) {
  $uvExe = Join-Path $localBin 'uv.exe'
  if (Test-Path -LiteralPath $uvExe) { $uv = Get-Item $uvExe } else {
    Write-Output 'AGENT_REACH_ENV_FAILED: uv not found even after install; open a new shell or check PATH'
    exit 1
  }
}
$uvPath = if ($uv.PSObject.Properties.Name -contains 'Source' -and $uv.Source) { $uv.Source } else { $uv.FullName }

# 2. Install/upgrade Agent-Reach (never PyPI).
$ar = Find-AgentReach
if ($null -eq $ar) {
  Write-Output '== installing Agent-Reach from official GitHub Release zip'
  $installOut = & $uvPath tool install $releaseUrl 2>&1
  $installCode = $LASTEXITCODE
  Write-Output (Get-OutputText $installOut)
  if ($installCode -ne 0) {
    Write-Output ('AGENT_REACH_ENV_FAILED: uv tool install failed (exit ' + $installCode + ')')
    exit 1
  }
  $ar = Find-AgentReach
  if ($null -eq $ar) {
    Write-Output 'AGENT_REACH_ENV_FAILED: agent-reach still not found; open a new shell or add %USERPROFILE%\.local\bin to PATH'
    exit 1
  }
} else {
  $versionOut = & $ar version 2>&1
  $versionText = Get-OutputText $versionOut
  if ($versionText -notmatch '"schema_version"') {
    Write-Output '== legacy Agent Reach detected; reinstalling 1.6 via official Release zip'
    $installOut = & $uvPath tool install --force $releaseUrl 2>&1
    $installCode = $LASTEXITCODE
    Write-Output (Get-OutputText $installOut)
    if ($installCode -ne 0) {
      Write-Output ('AGENT_REACH_ENV_FAILED: upgrade failed (exit ' + $installCode + '); use uv tool install --force manually')
      exit 1
    }
    $ar = Find-AgentReach
  } elseif (-not $SkipUpdate) {
    Write-Output '== updating Agent-Reach'
    $updateOut = & $ar update 2>&1
    $updateCode = $LASTEXITCODE
    Write-Output (Get-OutputText $updateOut)
    if ($updateCode -ne 0) {
      Write-Output ('AGENT_REACH_ENV_FAILED: agent-reach update failed (exit ' + $updateCode + ')')
      exit 1
    }
  }
}

$versionOut = & $ar version 2>&1
$versionText = Get-OutputText $versionOut
Write-Output ('== version: ' + $versionText)
if ($versionText -notmatch '"ok"\s*:\s*true') {
  Write-Output 'AGENT_REACH_ENV_FAILED: agent-reach version did not return ok=true'
  exit 1
}

# 3. Setup default channels and official skill.
if (-not $SkipSetup) {
  Write-Output '== agent-reach setup'
  $setupOut = & $ar setup 2>&1
  $setupCode = $LASTEXITCODE
  Write-Output (Get-OutputText $setupOut)
  if ($setupCode -ne 0) {
    Write-Output ('AGENT_REACH_ENV_FAILED: agent-reach setup failed (exit ' + $setupCode + ')')
    exit 1
  }
}

# 4. Link the official skill to the local agent directories that exist.
if (-not $SkipAgentSync) {
  Write-Output '== linking Agent-Reach skill to local agents'
  $agentBases = @(
    (Join-Path $homeDir '.claude\skills'),
    (Join-Path $homeDir '.codebuddy\skills'),
    (Join-Path $homeDir '.workbuddy\skills'),
    (Join-Path $homeDir '.config\opencode\skills'),
    (Join-Path $homeDir '.codex\skills')
  )
  foreach ($base in $agentBases) {
    if (Test-Path -LiteralPath $base) {
      $linkOut = & $ar skill link $base 2>&1
      $linkCode = $LASTEXITCODE
      if ($linkCode -ne 0) {
        Write-Output ('WARN: skill link failed for ' + $base + ' (exit ' + $linkCode + ')')
        Write-Output (Get-OutputText $linkOut)
      }
    }
  }
  $skillPath = Join-Path $homeDir '.agents\skills\agent-reach\SKILL.md'
  if (-not (Test-Path -LiteralPath $skillPath)) {
    Write-Output ('AGENT_REACH_ENV_FAILED: official skill missing at ' + $skillPath)
    exit 1
  }
}

# 5. Smoke.
if (-not $SkipSmoke) {
  $smoke = Join-Path $scriptDir 'smoke-agent-reach.ps1'
  $smokeOut = & powershell -NoProfile -ExecutionPolicy Bypass -File $smoke 2>&1
  $smokeCode = $LASTEXITCODE
  Write-Output (Get-OutputText $smokeOut)
  if ($smokeCode -ne 0) {
    Write-Output ('AGENT_REACH_ENV_FAILED: smoke failed (exit ' + $smokeCode + ')')
    exit 1
  }
}

Write-Output 'AGENT_REACH_ENV_READY'
exit 0
