# End-to-end smoke for the agent video editing + voiceover toolchain:
# edge-tts narration (mp3 + srt) -> split_srt.py reflow -> ffmpeg gradient b-roll
# -> splice (init/add/trim/text/audio/caption/key/render/frames) -> ffprobe checks.
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File smoke-video.ps1
#   ... -Voice zh-CN-YunxiNeural -MaxChars 18 -KeepWorkDir
#
# ASCII-only output for Windows PowerShell 5.1 compatibility; Chinese sample
# text is read from smoke-voice.txt (UTF-8) so this script stays ASCII.

param(
  [string] $Voice = 'zh-CN-XiaoxiaoNeural',
  [int] $MaxChars = 18,
  [switch] $KeepWorkDir
)

$ErrorActionPreference = 'Continue'
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

function Resolve-Exe {
  param([string] $Name, [string[]] $Fallbacks = @())
  $cmd = Get-Command $Name -ErrorAction SilentlyContinue
  if ($null -ne $cmd) { return $cmd.Source }
  foreach ($f in $Fallbacks) {
    if (Test-Path -LiteralPath $f) { return $f }
  }
  return $null
}

$spliceCmd = Resolve-Exe -Name 'splice'
$edgeTts = Resolve-Exe -Name 'edge-tts' -Fallbacks @(
  (Join-Path $env:USERPROFILE '.local\bin\edge-tts.exe'),
  (Join-Path $env:USERPROFILE '.local\bin\edge-tts.cmd')
)
$ffmpeg = Resolve-Exe -Name 'ffmpeg'
$ffprobe = Resolve-Exe -Name 'ffprobe'
$python = Resolve-Exe -Name 'python'
if ($null -eq $python) { $python = Resolve-Exe -Name 'py' }

$workDir = Join-Path $env:TEMP ('video-smoke-' + [guid]::NewGuid().ToString('N'))
$exitCode = 1

try {
  foreach ($pair in @(
      @('splice', $spliceCmd),
      @('edge-tts', $edgeTts),
      @('ffmpeg', $ffmpeg),
      @('ffprobe', $ffprobe),
      @('python', $python))) {
    if ($null -eq $pair[1]) { throw ($pair[0] + ' not found on PATH; run install-video.ps1 first') }
  }

  $voiceFile = Join-Path $scriptDir 'smoke-voice.txt'
  if (-not (Test-Path -LiteralPath $voiceFile)) { throw ('missing ' + $voiceFile) }
  $voiceLines = @(Get-Content -LiteralPath $voiceFile -Encoding UTF8 | Where-Object { $_.Trim() -ne '' })
  if ($voiceLines.Count -lt 2) { throw 'smoke-voice.txt must contain narration line + title line' }
  $narration = [string]$voiceLines[0]
  $title = [string]$voiceLines[1]
  $splitScript = Join-Path $scriptDir 'split_srt.py'
  if (-not (Test-Path -LiteralPath $splitScript)) { throw ('missing ' + $splitScript) }

  New-Item -ItemType Directory -Path $workDir -Force | Out-Null
  Push-Location -LiteralPath $workDir
  try {
    Write-Output ('[1/6] edge-tts narration (voice=' + $Voice + ')')
    $ttsOk = $false
    for ($attempt = 1; $attempt -le 2 -and -not $ttsOk; $attempt++) {
      & $edgeTts --voice $Voice --rate=+5% --text $narration --write-media narration.mp3 --write-subtitles narration.srt 2>$null | Out-Null
      if ($LASTEXITCODE -eq 0 -and (Test-Path narration.mp3) -and (Test-Path narration.srt)) { $ttsOk = $true }
      elseif ($attempt -lt 2) { Start-Sleep -Seconds 2 }
    }
    if (-not $ttsOk) { throw 'edge-tts failed to produce narration.mp3 / narration.srt (network or voice service?)' }

    $durRaw = (& $ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 narration.mp3 2>$null | Out-String).Trim()
    $dur = [math]::Round([double]$durRaw, 2)
    if ($dur -le 1) { throw ('unexpected narration duration: ' + $durRaw) }

    Write-Output '[2/6] split_srt.py reflow'
    & $python $splitScript narration.srt narration.fixed.srt --max-chars $MaxChars 2>$null
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path narration.fixed.srt)) { throw 'split_srt.py failed' }
    $fixedLines = @(Get-Content -LiteralPath narration.fixed.srt -Encoding UTF8)
    $tooLong = @($fixedLines | Where-Object {
        $t = $_.Trim()
        $t -ne '' -and $t -notmatch '^\d+$' -and $t -notmatch '-->' -and $t.Length -gt $MaxChars
      })
    if ($tooLong.Count -gt 0) { throw ('split_srt.py left cues longer than ' + $MaxChars + ': ' + ($tooLong -join ' | ')) }

    Write-Output '[3/6] ffmpeg gradient background (1280x720, 30fps, silent)'
    & $ffmpeg -y -v error -f lavfi -i 'gradients=s=1280x720:c0=0x0b1220:c1=0x1d4ed8:x0=0:y0=0:x1=1280:y1=720:d=20:speed=0.02' -an -c:v libx264 -pix_fmt yuv420p -r 30 -t 20 base.mp4 2>$null
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path base.mp4)) { throw 'ffmpeg failed to build base.mp4' }

    Write-Output '[4/6] splice edit'
    function Invoke-Splice {
      param([string[]] $CliArgs)
      $raw = (& $spliceCmd @CliArgs 2>$null | Out-String).Trim()
      $code = $LASTEXITCODE
      if ([string]::IsNullOrWhiteSpace($raw)) { throw ('splice ' + ($CliArgs -join ' ') + ' printed nothing (exit ' + $code + ')') }
      try { $json = $raw | ConvertFrom-Json } catch { throw ('splice ' + ($CliArgs -join ' ') + ' did not print JSON (exit ' + $code + '): ' + $raw) }
      if ($code -ne 0 -or $json.ok -ne $true) { throw ('splice ' + ($CliArgs -join ' ') + ' failed: ' + $raw) }
      return $json
    }
    $inv = [System.Globalization.CultureInfo]::InvariantCulture
    $durArg = $dur.ToString('0.##', $inv)
    $keyEnd = ($dur - 0.3).ToString('0.##', $inv)
    $null = Invoke-Splice @('init', '--size', '1280x720', '--fps', '30')
    $null = Invoke-Splice @('add', 'base.mp4')
    $null = Invoke-Splice @('trim', 'clip_1', '--from', '0', '--to', $durArg)
    $null = Invoke-Splice @('text', $title, '--from', '0.3', '--to', '4', '--pos', 'top-left', '--size', '44')
    $null = Invoke-Splice @('audio', 'narration.mp3')
    $null = Invoke-Splice @('caption', 'narration.fixed.srt')
    $null = Invoke-Splice @('key', 'main', '--t', '0', '--zoom', '1.0', '--at', '0.5,0.5')
    $null = Invoke-Splice @('key', 'main', '--t', $keyEnd, '--zoom', '1.1', '--at', '0.5,0.5')
    $null = Invoke-Splice @('render', '--preview', '--no-progress')
    $render = Invoke-Splice @('render', '-o', 'out.mp4', '--loudnorm', '--no-progress')
    if ($null -eq $render.loudness) { throw 'render --loudnorm did not report loudness' }
    $at2 = [math]::Min(6, [math]::Max(2, [math]::Round($dur - 2, 2))).ToString('0.##', $inv)
    $frames = Invoke-Splice @('frames', '--at', ('1,' + $at2), '-o', 'stills')
    $framePaths = @($frames.frames | ForEach-Object { $_.path })
    if ($framePaths.Count -lt 2) { throw ('frames returned fewer than 2 stills: ' + ($framePaths -join ', ')) }
    foreach ($fp in $framePaths) {
      if (-not (Test-Path -LiteralPath $fp) -or ((Get-Item -LiteralPath $fp).Length -le 0)) { throw ('frame missing or empty: ' + $fp) }
    }

    Write-Output '[5/6] ffprobe output checks'
    $probeRaw = (& $ffprobe -v error -print_format json -show_streams -show_format out.mp4 2>$null | Out-String)
    $probe = $probeRaw | ConvertFrom-Json
    $vStream = @($probe.streams | Where-Object { $_.codec_type -eq 'video' }) | Select-Object -First 1
    $aStream = @($probe.streams | Where-Object { $_.codec_type -eq 'audio' }) | Select-Object -First 1
    if ($null -eq $vStream -or $null -eq $aStream) { throw 'out.mp4 is missing a video or audio stream' }
    if ($vStream.codec_name -ne 'h264') { throw ('unexpected video codec: ' + $vStream.codec_name) }
    if ([int]$vStream.width -ne 1280 -or [int]$vStream.height -ne 720) { throw ('unexpected size: ' + $vStream.width + 'x' + $vStream.height) }
    if ($aStream.codec_name -ne 'aac') { throw ('unexpected audio codec: ' + $aStream.codec_name) }
    $outDur = [double]$probe.format.duration
    if ([math]::Abs($outDur - $dur) -gt 0.6) { throw ('duration mismatch: audio=' + $dur + ' output=' + $outDur) }

    Write-Output '[6/6] audio loudness check'
    $volRaw = ((& $ffmpeg -hide_banner -nostats -i out.mp4 -af volumedetect -f null - 2>&1 | ForEach-Object { [string]$_ }) -join "`n")
    $vm = [regex]::Match($volRaw, 'mean_volume:\s*(-?\d+(?:\.\d+)?) dB')
    if (-not $vm.Success) { throw 'ffmpeg volumedetect produced no mean_volume' }
    $meanVol = [double]$vm.Groups[1].Value
    if ($meanVol -le -50) { throw ('output audio looks silent (mean_volume ' + $meanVol + ' dB)') }

    Write-Output ('[ok] VIDEO_SMOKE_PASS (voice=' + $Voice + ', dur=' + $durArg + 's, 1280x720@30, h264+aac, mean_volume=' + $meanVol + ' dB, loudness_i=' + $render.loudness.i + ')')
    $exitCode = 0
  } finally {
    Pop-Location
  }
} catch {
  Write-Output ('VIDEO_SMOKE_FAILED: ' + $_.Exception.Message)
  $exitCode = 1
} finally {
  if (-not $KeepWorkDir) {
    Remove-Item -LiteralPath $workDir -Recurse -Force -ErrorAction SilentlyContinue
  } elseif (Test-Path -LiteralPath $workDir) {
    Write-Output ('workDir kept: ' + $workDir)
  }
}
exit $exitCode
