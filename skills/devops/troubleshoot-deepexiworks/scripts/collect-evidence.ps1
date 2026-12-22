# DeepexiWorks 2.0 evidence collector (READ-ONLY).
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File collect-evidence.ps1
#   powershell -NoProfile -ExecutionPolicy Bypass -File collect-evidence.ps1 -StartupTailLines 5000
#
# Contract:
#   - Read-only: never kills processes, never writes/deletes files, never changes config.
#   - ASCII only: Windows PowerShell 5.1 may read BOM-less .ps1 files as ANSI.
#   - Windows + DeepexiWorks 2.0 paths are verified; other platforms/versions are not handled here.

param(
  [int] $StartupTailLines = 2000
)

$ErrorActionPreference = 'SilentlyContinue'

function Write-Section([string] $Title) {
  Write-Output ''
  Write-Output ('== ' + $Title + ' ==')
}

function Read-JsonFile([string] $Path) {
  if (-not (Test-Path -LiteralPath $Path)) { return $null }
  try {
    return (Get-Content -LiteralPath $Path -Raw -ErrorAction Stop | ConvertFrom-Json -ErrorAction Stop)
  } catch {
    return $null
  }
}

function Read-JsonLines([string] $Path, [int] $Tail) {
  $result = @()
  if (-not (Test-Path -LiteralPath $Path)) { return $result }
  $lines = @(Get-Content -LiteralPath $Path -Tail $Tail -ErrorAction SilentlyContinue)
  foreach ($line in $lines) {
    if ([string]::IsNullOrWhiteSpace($line)) { continue }
    try {
      $result += ($line | ConvertFrom-Json -ErrorAction Stop)
    } catch {
    }
  }
  return $result
}

function Get-EventProp($Event, [string] $Name) {
  if ($null -eq $Event) { return $null }
  $prop = $Event.PSObject.Properties[$Name]
  if ($null -eq $prop) { return $null }
  return $prop.Value
}

function Get-ProcessRole([string] $CommandLine, [int] $ProcessId, [int] $MainPid) {
  if ([string]::IsNullOrEmpty($CommandLine)) {
    if ($ProcessId -eq $MainPid) { return 'main' }
    return 'unknown'
  }
  if ($CommandLine -match 'dsh-desktop-host') { return 'host' }
  if ($CommandLine -match '--type=([A-Za-z0-9-]+)') { return $Matches[1] }
  if ($CommandLine -match '--expose-internals') { return 'host?' }
  if ($ProcessId -eq $MainPid) { return 'main' }
  return 'main?'
}

$dataRoot = Join-Path $env:APPDATA 'com.deepexi.deepexiworks'
$logsRoot = Join-Path $env:APPDATA 'com.deepexi.deepexiworks.logs'
$exePath = Join-Path $env:LOCALAPPDATA 'Programs\DeepexiWorks\DeepexiWorks.exe'

Write-Output 'DeepexiWorks evidence report (READ-ONLY)'
Write-Output ('collected_at: ' + (Get-Date).ToString('yyyy-MM-dd HH:mm:ss zzz'))
Write-Output ('data_root: ' + $dataRoot + ' exists=' + (Test-Path -LiteralPath $dataRoot))
Write-Output ('logs_root: ' + $logsRoot + ' exists=' + (Test-Path -LiteralPath $logsRoot))

Write-Section '1. App and product'
if (Test-Path -LiteralPath $exePath) {
  $exeInfo = Get-Item -LiteralPath $exePath
  Write-Output ('executable: ' + $exePath)
  Write-Output ('app_version: ' + $exeInfo.VersionInfo.ProductVersion + ' file_version: ' + $exeInfo.VersionInfo.FileVersion)
} else {
  Write-Output ('executable: MISSING -> ' + $exePath)
}
$product = Read-JsonFile (Join-Path $env:LOCALAPPDATA 'Programs\DeepexiWorks\resources\product.json')
if ($null -ne $product) {
  Write-Output ('product.environment: ' + [string](Get-EventProp $product 'environment'))
  Write-Output ('product.authBase: ' + [string](Get-EventProp $product 'authBase'))
  Write-Output ('product.platformUrl: ' + [string](Get-EventProp $product 'platformUrl'))
} else {
  Write-Output 'product.json: MISSING or unreadable'
}

Write-Section '2. startup.json / login-status.json'
$startupInfo = Read-JsonFile (Join-Path $dataRoot 'startup.json')
$mainPid = 0
$startupStatus = 'MISSING'
if ($null -ne $startupInfo) {
  $startupStatus = [string](Get-EventProp $startupInfo 'status')
  $pidValue = Get-EventProp $startupInfo 'mainPid'
  if ($null -ne $pidValue) { $mainPid = [int]$pidValue }
  Write-Output ('status: ' + $startupStatus)
  Write-Output ('mainPid: ' + $mainPid)
  Write-Output ('appPath: ' + [string](Get-EventProp $startupInfo 'appPath'))
  Write-Output ('backendEnvironment: ' + [string](Get-EventProp $startupInfo 'backendEnvironment'))
  Write-Output ('executionMode: ' + [string](Get-EventProp $startupInfo 'executionMode'))
  Write-Output ('platform/arch: ' + [string](Get-EventProp $startupInfo 'platform') + '/' + [string](Get-EventProp $startupInfo 'arch'))
} else {
  Write-Output 'startup.json: MISSING or unreadable'
}
$loginStatus = Read-JsonFile (Join-Path $dataRoot 'login-status.json')
if ($null -ne $loginStatus) {
  Write-Output ('login-status.stage: ' + [string](Get-EventProp $loginStatus 'stage'))
  Write-Output ('login-status.at: ' + [string](Get-EventProp $loginStatus 'at'))
}

Write-Section '3. Processes (DeepexiWorks.exe)'
$procRows = @()
$rawProcs = @(Get-CimInstance Win32_Process -Filter "Name='DeepexiWorks.exe'" -ErrorAction SilentlyContinue)
foreach ($proc in $rawProcs) {
  $role = Get-ProcessRole ([string]$proc.CommandLine) ([int]$proc.ProcessId) $mainPid
  $procRows += [pscustomobject]@{
    Pid = [int]$proc.ProcessId
    ParentPid = [int]$proc.ParentProcessId
    Role = $role
  }
}
if ($procRows.Count -eq 0) {
  Write-Output 'processes: NONE'
} else {
  Write-Output ('process_count: ' + $procRows.Count)
  foreach ($row in ($procRows | Sort-Object Role, Pid)) {
    Write-Output ('  pid=' + $row.Pid + ' ppid=' + $row.ParentPid + ' role=' + $row.Role)
  }
}

Write-Section '4. Listening ports owned by DeepexiWorks'
$appPids = @($procRows | ForEach-Object { $_.Pid })
$listeners = @()
$gotNetTcp = $false
try {
  $conns = @(Get-NetTCPConnection -State Listen -ErrorAction Stop)
  $gotNetTcp = $true
  foreach ($conn in $conns) {
    $ownerPid = [int]$conn.OwningProcess
    if ($appPids -contains $ownerPid) {
      $listeners += [pscustomobject]@{
        Address = [string]$conn.LocalAddress
        Port = [int]$conn.LocalPort
        Pid = $ownerPid
      }
    }
  }
} catch {
}
if (-not $gotNetTcp) {
  $netstatLines = @(& netstat -ano -p tcp 2>$null)
  foreach ($line in $netstatLines) {
    $match = [regex]::Match([string]$line, '^\s*TCP\s+(\S+):(\d+)\s+\S+\s+LISTENING\s+(\d+)\s*$')
    if ($match.Success) {
      $ownerPid = [int]$match.Groups[3].Value
      if ($appPids -contains $ownerPid) {
        $listeners += [pscustomobject]@{
          Address = [string]$match.Groups[1].Value
          Port = [int]$match.Groups[2].Value
          Pid = $ownerPid
        }
      }
    }
  }
}
if ($listeners.Count -eq 0) {
  Write-Output 'listeners: NONE'
} else {
  foreach ($listener in ($listeners | Sort-Object Pid, Port)) {
    $role = 'other'
    foreach ($row in $procRows) {
      if ($row.Pid -eq $listener.Pid) { $role = $row.Role; break }
    }
    Write-Output ('  ' + $listener.Address + ':' + $listener.Port + ' pid=' + $listener.Pid + ' role=' + $role)
  }
}

Write-Section '5. Log files'
if (Test-Path -LiteralPath $logsRoot) {
  $logFiles = @(Get-ChildItem -LiteralPath $logsRoot -Recurse -File -ErrorAction SilentlyContinue | Sort-Object FullName)
  foreach ($file in $logFiles) {
    $relative = $file.FullName.Substring($logsRoot.Length).TrimStart('\')
    Write-Output ('  ' + $relative + ' bytes=' + $file.Length + ' modified=' + $file.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss'))
  }
} else {
  Write-Output 'logs directory: MISSING'
}

Write-Section '6. Last launch timeline (startup.jsonl)'
$startupLog = Join-Path $logsRoot 'startup.jsonl'
$startupEvents = @(Read-JsonLines $startupLog $StartupTailLines)
$launch = $null
for ($i = $startupEvents.Count - 1; $i -ge 0; $i--) {
  if ([string](Get-EventProp $startupEvents[$i] 'event') -eq 'launch') {
    $launch = $startupEvents[$i]
    break
  }
}
$launchAt = ''
$launchPid = 0
$lastFailedStage = ''
$lastFailedReason = ''
$desktopReadySeen = $false
if ($null -eq $launch) {
  Write-Output ('no launch event in last ' + $StartupTailLines + ' lines of startup.jsonl')
} else {
  $launchAt = [string](Get-EventProp $launch 'at')
  $launchPid = [int](Get-EventProp $launch 'pid')
  Write-Output ('launch_at: ' + $launchAt)
  Write-Output ('launch_pid: ' + $launchPid)
  Write-Output ('launch_version: ' + [string](Get-EventProp $launch 'version'))
  foreach ($key in @('desktop', 'plugins', 'dsh')) {
    $value = Get-EventProp $launch $key
    if ($null -ne $value) { Write-Output ('revision.' + $key + ': ' + [string]$value) }
  }
  $runEvents = @()
  foreach ($ev in $startupEvents) {
    $evPid = Get-EventProp $ev 'pid'
    $evAt = [string](Get-EventProp $ev 'at')
    if (($null -ne $evPid) -and ([int]$evPid -eq $launchPid) -and ($evAt -ge $launchAt)) {
      $runEvents += $ev
    }
  }
  $runEvents = @($runEvents | Sort-Object { [string](Get-EventProp $_ 'at') })
  foreach ($ev in $runEvents) {
    $evName = [string](Get-EventProp $ev 'event')
    if ($evName -eq 'stage-failed') {
      $lastFailedStage = [string](Get-EventProp $ev 'stage')
      $lastFailedReason = [string](Get-EventProp $ev 'reason')
    }
    if ($evName -eq 'launch-failed') {
      $lastFailedReason = [string](Get-EventProp $ev 'reason')
    }
  }
  $focusEvents = @($runEvents | Where-Object {
    $name = [string](Get-EventProp $_ 'event')
    $name -notin @('plugin-timing', 'plugin-prefetch', 'capabilities-http', 'workspace-client')
  } | Select-Object -Last 40)
  foreach ($ev in $focusEvents) {
    $parts = @()
    $parts += [string](Get-EventProp $ev 'at')
    $parts += ('event=' + [string](Get-EventProp $ev 'event'))
    foreach ($key in @('stage', 'outcome', 'reason', 'elapsedMs', 'hostAttempt')) {
      $value = Get-EventProp $ev $key
      if ($null -ne $value) { $parts += ($key + '=' + [string]$value) }
    }
    Write-Output ('  ' + ($parts -join ' '))
  }
}

Write-Section '7. login.jsonl (last launch events)'
$loginLog = Join-Path $logsRoot 'login.jsonl'
$loginEvents = @(Read-JsonLines $loginLog 1500)
if ($loginEvents.Count -eq 0) {
  Write-Output 'login.jsonl: MISSING or empty'
} else {
  $loginRunEvents = @()
  foreach ($ev in $loginEvents) {
    $evPid = Get-EventProp $ev 'pid'
    $evAt = [string](Get-EventProp $ev 'at')
    if ($launchPid -gt 0) {
      if (($null -ne $evPid) -and ([int]$evPid -eq $launchPid) -and ($evAt -ge $launchAt)) {
        $loginRunEvents += $ev
      }
    }
  }
  if ($loginRunEvents.Count -eq 0) {
    $loginRunEvents = @($loginEvents | Select-Object -Last 10)
  }
  foreach ($ev in ($loginRunEvents | Select-Object -Last 20)) {
    $evName = [string](Get-EventProp $ev 'event')
    $parts = @()
    $parts += [string](Get-EventProp $ev 'at')
    $parts += ('event=' + $evName)
    foreach ($key in @('stage', 'outcome', 'reason', 'trigger', 'elapsedMs')) {
      $value = Get-EventProp $ev $key
      if ($null -ne $value) { $parts += ($key + '=' + [string]$value) }
    }
    Write-Output ('  ' + ($parts -join ' '))
    if ($evName -eq 'desktop-ready') {
      $evPid = Get-EventProp $ev 'pid'
      if (($launchPid -gt 0) -and ($null -ne $evPid) -and ([int]$evPid -eq $launchPid)) {
        $desktopReadySeen = $true
      }
    }
  }
}

Write-Section '8. desktop/main.jsonl tail'
$mainLog = Join-Path $logsRoot 'desktop\main.jsonl'
if (Test-Path -LiteralPath $mainLog) {
  $mainLines = @(Get-Content -LiteralPath $mainLog -Tail 12 -ErrorAction SilentlyContinue)
  foreach ($line in $mainLines) { Write-Output ('  ' + [string]$line) }
} else {
  Write-Output 'desktop/main.jsonl: MISSING'
}

Write-Section '9. desktop/subprocess.jsonl (host stderr kinds; no raw text)'
$subLog = Join-Path $logsRoot 'desktop\subprocess.jsonl'
if (Test-Path -LiteralPath $subLog) {
  $subEvents = @(Read-JsonLines $subLog 500)
  $stderrCount = 0
  $stderrKinds = @{}
  if ($launchAt -ne '') {
    foreach ($ev in $subEvents) {
      $ts = [string](Get-EventProp $ev 'timestamp')
      $evName = [string](Get-EventProp $ev 'event')
      if (($ts -ge $launchAt) -and ($evName -eq 'stderr')) {
        $stderrCount++
        $kindKey = [string](Get-EventProp $ev 'kind')
        if ($stderrKinds.ContainsKey($kindKey)) { $stderrKinds[$kindKey]++ } else { $stderrKinds[$kindKey] = 1 }
      }
    }
  }
  Write-Output ('stderr_events_since_launch: ' + $stderrCount)
  foreach ($kindKey in ($stderrKinds.Keys | Sort-Object)) {
    Write-Output ('  kind=' + $kindKey + ' count=' + $stderrKinds[$kindKey])
  }
  Write-Output 'tail:'
  foreach ($line in @(Get-Content -LiteralPath $subLog -Tail 5 -ErrorAction SilentlyContinue)) {
    Write-Output ('  ' + [string]$line)
  }
} else {
  Write-Output 'desktop/subprocess.jsonl: MISSING'
}

Write-Section '10. Profile, plugins, skills'
$dshHome = Join-Path $dataRoot 'local-workspace\dsh'
$profileDir = Join-Path $dshHome 'profiles\desktop'
if (-not (Test-Path -LiteralPath (Join-Path $profileDir 'package.json'))) {
  $accountsDir = Join-Path $dataRoot 'accounts'
  if (Test-Path -LiteralPath $accountsDir) {
    foreach ($accountDir in @(Get-ChildItem -LiteralPath $accountsDir -Directory -ErrorAction SilentlyContinue)) {
      $candidateHome = Join-Path $accountDir.FullName 'dsh'
      $candidateProfile = Join-Path $candidateHome 'profiles\desktop'
      if (Test-Path -LiteralPath (Join-Path $candidateProfile 'package.json')) {
        $dshHome = $candidateHome
        $profileDir = $candidateProfile
        break
      }
    }
  }
}
Write-Output ('dsh_home: ' + $dshHome + ' exists=' + (Test-Path -LiteralPath $dshHome))
Write-Output ('profile_dir: ' + $profileDir + ' exists=' + (Test-Path -LiteralPath $profileDir))

$brokenLinks = 0
$linkDeps = 0
$profilePkg = Read-JsonFile (Join-Path $profileDir 'package.json')
if ($null -ne $profilePkg) {
  $bundleCount = 0
  $dshProp = Get-EventProp $profilePkg 'dsh'
  if ($null -ne $dshProp) {
    $profileProp = Get-EventProp $dshProp 'profile'
    if ($null -ne $profileProp) {
      $bundlesValue = Get-EventProp $profileProp 'bundles'
      if ($null -ne $bundlesValue) { $bundleCount = @($bundlesValue).Count }
    }
  }
  Write-Output ('profile.bundles: ' + $bundleCount)
  $deps = Get-EventProp $profilePkg 'dependencies'
  if ($null -ne $deps) {
    foreach ($dep in $deps.PSObject.Properties) {
      $value = [string]$dep.Value
      if ($value.StartsWith('link:', [System.StringComparison]::OrdinalIgnoreCase)) {
        $linkDeps++
        $target = $value.Substring(5)
        if (-not (Test-Path -LiteralPath $target)) {
          $brokenLinks++
          Write-Output ('  BROKEN_LINK ' + $dep.Name + ' -> ' + $target)
        }
      }
    }
  }
  Write-Output ('profile.link_dependencies: ' + $linkDeps + ' broken=' + $brokenLinks)
} else {
  Write-Output 'profile package.json: MISSING or unreadable'
}

$localPackagesDir = Join-Path $profileDir '.dsh-market\local-packages'
if (Test-Path -LiteralPath $localPackagesDir) {
  $localPackages = @(Get-ChildItem -LiteralPath $localPackagesDir -Directory -ErrorAction SilentlyContinue)
  Write-Output ('local_packages: ' + $localPackages.Count)
} else {
  Write-Output 'local_packages: MISSING'
}

$pluginLogsDir = Join-Path $profileDir '.plugin-manager\logs'
$latestPnpmLog = Get-ChildItem -LiteralPath $pluginLogsDir -Recurse -Filter 'pnpm.log' -File -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($null -ne $latestPnpmLog) {
  Write-Output ('latest_plugin_log: ' + $latestPnpmLog.FullName + ' modified=' + $latestPnpmLog.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss'))
  Write-Output '  (read this file directly if plugin install errors are suspected)'
} else {
  Write-Output 'latest_plugin_log: NONE'
}

$skillsDir = Join-Path $dshHome 'skills'
$skillWithFile = 0
$skillLinks = 0
$skillDirs = 0
if (Test-Path -LiteralPath $skillsDir) {
  foreach ($dir in @(Get-ChildItem -LiteralPath $skillsDir -Directory -Force -ErrorAction SilentlyContinue)) {
    $skillDirs++
    $isLink = [bool]($dir.Attributes -band [System.IO.FileAttributes]::ReparsePoint)
    if ($isLink) { $skillLinks++ }
    if (Test-Path -LiteralPath (Join-Path $dir.FullName 'SKILL.md')) { $skillWithFile++ }
  }
}
Write-Output ('skills_dir: ' + $skillsDir + ' exists=' + (Test-Path -LiteralPath $skillsDir))
Write-Output ('skills: dirs=' + $skillDirs + ' with_SKILL_md=' + $skillWithFile + ' reparse_links=' + $skillLinks)

Write-Section 'SUMMARY'
$hostRow = $null
foreach ($row in $procRows) {
  if ($row.Role -eq 'host') { $hostRow = $row; break }
}
$hostPid = 0
if ($null -ne $hostRow) { $hostPid = [int]$hostRow.Pid }
$hostPort = 0
foreach ($listener in $listeners) {
  if (($listener.Pid -eq $hostPid) -and ($listener.Address -eq '127.0.0.1')) {
    $hostPort = [int]$listener.Port
    break
  }
}
Write-Output ('APP_RUNNING: ' + ($procRows.Count -gt 0))
Write-Output ('STARTUP_STATUS: ' + $startupStatus)
Write-Output ('MAIN_PID: ' + $mainPid)
Write-Output ('HOST_PID: ' + $hostPid)
Write-Output ('HOST_PORT: ' + $hostPort)
Write-Output ('DESKTOP_READY_EVIDENCE: ' + $desktopReadySeen)
if ($lastFailedReason -ne '') {
  Write-Output ('LAST_LAUNCH_FAILED: yes stage=' + $lastFailedStage + ' reason=' + $lastFailedReason)
} else {
  Write-Output 'LAST_LAUNCH_FAILED: no'
}
Write-Output ('PROFILE_BROKEN_LINKS: ' + $brokenLinks)
Write-Output ('SKILLS_WITH_SKILL_MD: ' + $skillWithFile)
