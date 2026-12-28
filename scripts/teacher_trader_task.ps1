# Teacher Execution: always-on trader as a Windows scheduled task.
#   powershell -File scripts\teacher_trader_task.ps1 install   # starts now and at every log-on
#   powershell -File scripts\teacher_trader_task.ps1 status
#   powershell -File scripts\teacher_trader_task.ps1 remove    # stops it and removes the task
# Paper or real is decided by TE_MODE in python-engine\.env (paper when unset); after changing
# it, run "restart" to keep the task strategy. Use "check" to check that same strategy.
# install -Strategy pinnacle_g_stretch3 pins the strategy independently of TE_MODE.
# pinnacle_g_stretch3_sensex_guardian (Start_I) is the same with extra SENSEX exits. start_ii (Start_II)
# is Start_I with other NIFTY rules. Back to Start_I: install -Strategy pinnacle_g_stretch3_sensex_guardian,
# also before going to code older than 28 Dec 2026, which does not know start_ii.
# start_iii (Start_III) is Start_II with 1 or 3 NIFTY lots. The evening check trades it on paper beside Start_II, and
# Start_II beside it when start_iii is installed here. Back to Start_II: install -Strategy start_ii.
# Runs as the logged-in user, with no window and no stored password. The log is
# python-engine\data\teacher_trader.log. Keep the PC awake during market hours.
param(
    [ValidateSet("install", "remove", "status", "restart", "check")][string]$Do = "status",
    [ValidateSet("classic", "gsafe_smarter", "pinnacle_g", "pinnacle_g_stretch3", "pinnacle_g_stretch3_sensex_guardian", "start_ii", "start_iii")][string]$Strategy
)
$ErrorActionPreference = "Stop"
$Name = "Teacher Trader"
$Engine = Join-Path (Split-Path $PSScriptRoot -Parent) "python-engine"
$Pyw = Join-Path $Engine "winvenv\Scripts\pythonw.exe"

# Use the actual registered task for the checkout guard, even if a caller shadows the cmdlet.
$Existing = ScheduledTasks\Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue
if ($Strategy) { $Strategy = $Strategy.ToLowerInvariant() }
if ($Strategy -and $Do -ne "install") { throw "-Strategy is for install only" }
if ($Existing -and $Do -ne "status") {
    $action = @($Existing.Actions)[0]
    if ($action.WorkingDirectory -ne $Engine) { throw "Teacher Trader belongs to a different checkout" }
    if (-not $Strategy -and $action.Arguments -match '--strategy\s+(\w+)') {
        $Strategy = $Matches[1]
    }
}

function Get-TraderProcess {
    # Ending the task stops the supervisor; the trader child is stopped here.
    Get-CimInstance Win32_Process -Filter "Name like 'python%'" |
        Where-Object {
            $_.CommandLine -like "*$Engine\teacher_trader.py* run*" -or
            $_.CommandLine -like "*$Engine\teacher_service.py* --program trader*"
        }
}

function Stop-Trader {
    for ($i = 0; $i -lt 10; $i++) {
        $workers = @(Get-TraderProcess)
        if (-not $workers.Count) { return }
        $workers | ForEach-Object {
            Stop-Process -Id $_.ProcessId -Force -Confirm:$false -ErrorAction SilentlyContinue
        }
        Start-Sleep -Milliseconds 250
    }
    if (Get-TraderProcess) { throw "Teacher Trader is still running" }
}

switch ($Do) {
    "check" {
        $saved = $env:TE_STRATEGY
        try {
            if ($Strategy) { $env:TE_STRATEGY = $Strategy }
            & (Join-Path $Engine "winvenv\Scripts\python.exe") (Join-Path $Engine "teacher_trader.py") check
            $result = $LASTEXITCODE
        } finally { $env:TE_STRATEGY = $saved }
        exit $result
    }
    "restart" {
        if (-not $Existing) { throw "Teacher Trader is not installed" }
        Stop-ScheduledTask -TaskName $Name
        Stop-Trader
        Start-ScheduledTask -TaskName $Name
    }
    "install" {
        if (-not (Test-Path $Pyw)) { throw "missing $Pyw" }
        $pin = if ($Strategy) { " --strategy $Strategy" } else { "" }
        $action = New-ScheduledTaskAction -Execute $Pyw -WorkingDirectory $Engine `
            -Argument "`"$Engine\teacher_service.py`" --program trader$pin"
        if ($Existing) {
            $current = ScheduledTasks\Get-ScheduledTask -TaskName $Name -ErrorAction Stop
            if ($current.Actions.WorkingDirectory -ne $Engine) { throw "Teacher Trader checkout changed" }
            Set-ScheduledTask -TaskName $Name -Action $action | Out-Null
            Stop-ScheduledTask -TaskName $Name
            Stop-Trader
            Start-ScheduledTask -TaskName $Name
            "updated and started: $Name$pin"
            break
        }
        $trigger = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
        $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
            -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) `
            -MultipleInstances IgnoreNew -StartWhenAvailable
        Register-ScheduledTask -TaskName $Name -Action $action -Trigger $trigger -Settings $settings `
            -Description "Trades the teacher's admitted calls by the owner's rules (TE_MODE paper or real)." | Out-Null
        Start-ScheduledTask -TaskName $Name
        "installed and started: $Name"
    }
    "remove" {
        if (Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue) {
            Stop-ScheduledTask -TaskName $Name
            Unregister-ScheduledTask -TaskName $Name -Confirm:$false
        }
        Stop-Trader
        "removed: $Name"
    }
    "status" {
        $t = Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue
        if (-not $t) { "not installed"; break }
        "$Name : $($t.State) $($t.Actions.Arguments)"
        Get-CimInstance Win32_Process -Filter "Name like 'python%'" |
            Where-Object { $_.CommandLine -match 'teacher_trader\.py|--program trader' } |
            ForEach-Object { "  pid $($_.ProcessId): $(($_.CommandLine -split 'python-engine\\')[-1])" }
        $log = Join-Path $Engine "data\teacher_trader.log"
        if (Test-Path $log) { "  last log lines:"; Get-Content $log -Tail 8 -Encoding UTF8 | ForEach-Object { "    $_" } }
    }
}
