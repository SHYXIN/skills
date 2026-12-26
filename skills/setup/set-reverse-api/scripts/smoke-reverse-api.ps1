# End-to-end smoke for reverse-api-engineer:
# --version -> list --json -> agent --dry-run --headless (JSON, exit 0, status=ok)
# Optionally verifies the official skill was installed under ~/.agents/skills.
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File smoke-reverse-api.ps1
#   ... -Cli C:\path\to\reverse-api-engineer.exe -RequireSkill
#
# ASCII-only output for Windows PowerShell 5.1 compatibility.

param(
  [string] $Cli = '',
  [switch] $RequireSkill
)

$ErrorActionPreference = 'Continue'

if ([string]::IsNullOrWhiteSpace($Cli)) {
  $cmd = Get-Command 'reverse-api-engineer' -ErrorAction SilentlyContinue
  if ($null -ne $cmd) {
    $Cli = $cmd.Source
    if ([string]::IsNullOrWhiteSpace($Cli)) { $Cli = [string]$cmd }
  }
  if ([string]::IsNullOrWhiteSpace($Cli)) {
    $Cli = Join-Path $env:USERPROFILE '.local\bin\reverse-api-engineer.exe'
  }
}
if (-not (Test-Path -LiteralPath $Cli)) {
  Write-Output ('REVERSE_API_SMOKE_FAILED: reverse-api-engineer not found: ' + $Cli)
  exit 1
}

$exitCode = 1
try {
  Write-Output '[1/3] --version'
  $verOut = (& $Cli --version 2>&1 | Out-String).Trim()
  $verCode = $LASTEXITCODE
  if ($verCode -ne 0) { throw ('--version failed (exit ' + $verCode + '): ' + $verOut) }
  $vm = [regex]::Match($verOut, 'version\s+(\d+\.\d+\.\d+)')
  if (-not $vm.Success) { throw ('unexpected --version output: ' + $verOut) }
  $version = $vm.Groups[1].Value
  Write-Output ('  version=' + $version)

  Write-Output '[2/3] list --json'
  $listOut = (& $Cli list --json 2>$null | Out-String).Trim()
  if ($LASTEXITCODE -ne 0) { throw ('list --json failed (exit ' + $LASTEXITCODE + '): ' + $listOut) }
  try { $null = $listOut | ConvertFrom-Json } catch { throw ('list --json did not print valid JSON: ' + $listOut) }

  Write-Output '[3/3] agent --dry-run --headless'
  $dryRaw = (& $Cli agent -p 'list the top story titles from the Hacker News front page' -u 'https://news.ycombinator.com/' --dry-run --headless 2>$null | Out-String).Trim()
  $dryCode = $LASTEXITCODE
  if ($dryCode -ne 0) { throw ('agent --dry-run failed (exit ' + $dryCode + '): ' + $dryRaw) }
  try { $dry = $dryRaw | ConvertFrom-Json } catch { throw ('agent --dry-run did not print JSON: ' + $dryRaw) }
  if ($dry.status -ne 'ok') { throw ('dry-run status is not ok: ' + $dryRaw) }
  if ($dry.mode -ne 'dry-run') { throw ('unexpected dry-run mode: ' + $dry.mode) }
  $provider = [string]$dry.would_run.agent_provider
  $sdk = [string]$dry.would_run.sdk
  $nodeCheck = @($dry.checks | Where-Object { $_.name -eq 'node' }) | Select-Object -First 1
  if ($null -eq $nodeCheck -or $nodeCheck.status -ne 'ok') {
    throw ('dry-run node check is not ok: ' + ($nodeCheck | ConvertTo-Json -Compress))
  }

  if ($RequireSkill) {
    $skill = Join-Path $env:USERPROFILE '.agents\skills\reverse-api-engineer\SKILL.md'
    if (-not (Test-Path -LiteralPath $skill)) { throw ('official skill missing: ' + $skill) }
  }

  Write-Output ('[ok] REVERSE_API_SMOKE_PASS (version=' + $version + ', provider=' + $provider + ', sdk=' + $sdk + ', dry_run=ok, node=' + $nodeCheck.message + ')')
  $exitCode = 0
} catch {
  Write-Output ('REVERSE_API_SMOKE_FAILED: ' + $_.Exception.Message)
  $exitCode = 1
}
exit $exitCode
