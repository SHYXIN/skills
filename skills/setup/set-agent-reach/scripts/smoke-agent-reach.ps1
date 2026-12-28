# Offline smoke for Agent-Reach: checks CLI JSON, channel discovery, doctor and official skill.
# No platform account, no network, no browser. Output: [ok] AGENT_REACH_SMOKE_PASS

$ErrorActionPreference = 'Continue'
$homeDir = $env:USERPROFILE
$localBin = Join-Path $homeDir '.local\bin'

function Get-OutputText {
  param($Output)
  return (($Output | ForEach-Object { [string]$_ }) -join "`n")
}

$current = [string] $env:Path
if ((Test-Path -LiteralPath $localBin) -and -not ($current -split ';' | Where-Object { $_.Trim().TrimEnd('\').ToLowerInvariant() -eq $localBin.TrimEnd('\').ToLowerInvariant() })) {
  $env:Path = $localBin + ';' + $env:Path
}
$ar = (Get-Command 'agent-reach' -ErrorAction SilentlyContinue).Source
if (-not $ar) {
  $candidate = Join-Path $localBin 'agent-reach.exe'
  if (Test-Path -LiteralPath $candidate) { $ar = $candidate }
}
if (-not $ar) {
  Write-Output 'AGENT_REACH_SMOKE_FAILED: agent-reach command not found'
  exit 1
}

$failed = $false

$versionOut = & $ar version 2>&1
$versionText = Get-OutputText $versionOut
if ($LASTEXITCODE -ne 0 -or $versionText -notmatch '"ok"\s*:\s*true' -or $versionText -notmatch '"version"') {
  Write-Output ('AGENT_REACH_SMOKE_FAILED: version check failed: ' + $versionText)
  $failed = $true
}

$channelsOut = & $ar channels 2>&1
$channelsText = Get-OutputText $channelsOut
if ($LASTEXITCODE -ne 0 -or $channelsText -notmatch '"ok"\s*:\s*true') {
  Write-Output ('AGENT_REACH_SMOKE_FAILED: channels check failed: ' + $channelsText)
  $failed = $true
}

$doctorOut = & $ar doctor --text 2>&1
$doctorText = Get-OutputText $doctorOut
if ($LASTEXITCODE -ne 0 -or $doctorText -notmatch 'Agent Reach') {
  Write-Output ('AGENT_REACH_SMOKE_FAILED: doctor check failed: ' + $doctorText)
  $failed = $true
}

$skillOut = & $ar skill 2>&1
$skillText = Get-OutputText $skillOut
if ($LASTEXITCODE -ne 0 -or $skillText -notmatch '"installed"\s*:\s*true') {
  Write-Output ('AGENT_REACH_SMOKE_FAILED: skill check failed: ' + $skillText)
  $failed = $true
}

$skillPath = Join-Path $homeDir '.agents\skills\agent-reach\SKILL.md'
if (-not (Test-Path -LiteralPath $skillPath)) {
  Write-Output ('AGENT_REACH_SMOKE_FAILED: official skill missing: ' + $skillPath)
  $failed = $true
}

if ($failed) { exit 1 }
Write-Output ('Agent Reach: ' + $versionText)
Write-Output '[ok] AGENT_REACH_SMOKE_PASS'
exit 0
