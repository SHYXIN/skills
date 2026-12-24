# Smoke test OfficeCLI: create/read/validate a docx, xlsx (with formula), and pptx.
# Optionally pass -OfficeCli <path>; otherwise finds officecli on PATH or ~/.local/bin.

param(
  [string] $OfficeCli = ''
)

$ErrorActionPreference = 'Continue'
if ([string]::IsNullOrWhiteSpace($OfficeCli)) {
  $cmd = Get-Command officecli -ErrorAction SilentlyContinue
  if ($null -ne $cmd) { $OfficeCli = $cmd.Source } else { $OfficeCli = Join-Path $env:USERPROFILE '.local\bin\officecli.exe' }
}
if (-not (Test-Path -LiteralPath $OfficeCli)) {
  Write-Output ('OFFICECLI_SMOKE_FAILED: officecli not found: ' + $OfficeCli)
  exit 1
}

function Invoke-Oc {
  param([string[]] $CliArgs)
  $out = & $OfficeCli @CliArgs 2>&1
  $code = $LASTEXITCODE
  return [pscustomobject]@{
    Code = $code
    Out = (($out | ForEach-Object { [string]$_ }) -join "`n")
  }
}

function Assert-Ok {
  param($Result, [string] $Label)
  if ($Result.Code -ne 0) {
    throw ($Label + ' failed (exit ' + $Result.Code + '): ' + $Result.Out)
  }
}

$dir = Join-Path $env:TEMP ('officecli-smoke-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $dir -Force | Out-Null
$doc = Join-Path $dir 'smoke.docx'
$xls = Join-Path $dir 'smoke.xlsx'
$ppt = Join-Path $dir 'smoke.pptx'

try {
  $r = Invoke-Oc -CliArgs @('create', $doc); Assert-Ok -Result $r -Label 'docx create'
  $r = Invoke-Oc -CliArgs @('add', $doc, '/body', '--type', 'paragraph', '--prop', 'text=Smoke Test', '--prop', 'style=Heading1'); Assert-Ok -Result $r -Label 'docx add heading'
  $r = Invoke-Oc -CliArgs @('add', $doc, '/body', '--type', 'paragraph', '--prop', 'text=Hello from OfficeCLI.'); Assert-Ok -Result $r -Label 'docx add paragraph'
  $r = Invoke-Oc -CliArgs @('view', $doc, 'text'); Assert-Ok -Result $r -Label 'docx view text'
  if ($r.Out -notmatch 'Hello from OfficeCLI') { throw ('docx text readback missing expected content: ' + $r.Out) }
  $r = Invoke-Oc -CliArgs @('validate', $doc); Assert-Ok -Result $r -Label 'docx validate'
  if ($r.Out -notmatch 'Validation passed') { throw ('docx validate did not report success: ' + $r.Out) }

  $r = Invoke-Oc -CliArgs @('create', $xls); Assert-Ok -Result $r -Label 'xlsx create'
  $r = Invoke-Oc -CliArgs @('set', $xls, '/Sheet1/A1', '--prop', 'value=Name', '--prop', 'bold=true'); Assert-Ok -Result $r -Label 'xlsx set A1'
  $r = Invoke-Oc -CliArgs @('set', $xls, '/Sheet1/A2', '--prop', 'value=Alice'); Assert-Ok -Result $r -Label 'xlsx set A2'
  $r = Invoke-Oc -CliArgs @('set', $xls, '/Sheet1/B1', '--prop', 'value=Score'); Assert-Ok -Result $r -Label 'xlsx set B1'
  $r = Invoke-Oc -CliArgs @('set', $xls, '/Sheet1/B2', '--prop', 'value=90'); Assert-Ok -Result $r -Label 'xlsx set B2'
  $r = Invoke-Oc -CliArgs @('set', $xls, '/Sheet1/C1', '--prop', 'value==SUM(B2:B2)'); Assert-Ok -Result $r -Label 'xlsx set formula'
  $r = Invoke-Oc -CliArgs @('get', $xls, '/Sheet1/C1', '--json'); Assert-Ok -Result $r -Label 'xlsx get formula'
  if ($r.Out -notmatch '"text"\s*:\s*"90"') { throw ('xlsx formula did not evaluate to 90: ' + $r.Out) }
  $r = Invoke-Oc -CliArgs @('validate', $xls); Assert-Ok -Result $r -Label 'xlsx validate'
  if ($r.Out -notmatch 'Validation passed') { throw ('xlsx validate did not report success: ' + $r.Out) }

  $r = Invoke-Oc -CliArgs @('create', $ppt); Assert-Ok -Result $r -Label 'pptx create'
  $r = Invoke-Oc -CliArgs @('add', $ppt, '/', '--type', 'slide', '--prop', 'title=Smoke Test'); Assert-Ok -Result $r -Label 'pptx add slide'
  $r = Invoke-Oc -CliArgs @('add', $ppt, '/slide[1]', '--type', 'shape', '--prop', 'text=Hello from OfficeCLI', '--prop', 'x=2cm', '--prop', 'y=3cm', '--prop', 'size=24'); Assert-Ok -Result $r -Label 'pptx add shape'
  $r = Invoke-Oc -CliArgs @('view', $ppt, 'outline'); Assert-Ok -Result $r -Label 'pptx view outline'
  if ($r.Out -notmatch 'Smoke Test') { throw ('pptx outline missing expected text: ' + $r.Out) }
  $r = Invoke-Oc -CliArgs @('validate', $ppt); Assert-Ok -Result $r -Label 'pptx validate'
  if ($r.Out -notmatch 'Validation passed') { throw ('pptx validate did not report success: ' + $r.Out) }

  Write-Output '[ok] OFFICECLI_SMOKE_PASS (docx/xlsx/pptx)'
  $exitCode = 0
} catch {
  Write-Output ('OFFICECLI_SMOKE_FAILED: ' + $_.Exception.Message)
  $exitCode = 1
} finally {
  foreach ($f in @($doc, $xls, $ppt)) {
    if (Test-Path -LiteralPath $f) { & $OfficeCli close $f 2>&1 | Out-Null }
  }
  Remove-Item -LiteralPath $dir -Recurse -Force -ErrorAction SilentlyContinue
}
exit $exitCode
