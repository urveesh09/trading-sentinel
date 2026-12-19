# Teacher Execution: always-on trader as a Windows scheduled task.
#   powershell -File scripts\teacher_trader_task.ps1 install   # starts now and at every log-on
#   powershell -File scripts\teacher_trader_task.ps1 status
#   powershell -File scripts\teacher_trader_task.ps1 remove    # stops it and removes the task
# Paper or real is decided by TE_MODE in python-engine\.env (paper when unset); after changing
# it, run "remove" then "install" so the trader restarts with the new mode.
# Runs as the logged-in user, with no window and no stored password. The log is
# python-engine\data\teacher_trader.log. Keep the PC awake during market hours.
param([ValidateSet("install", "remove", "status")][string]$Do = "status")
$ErrorActionPreference = "Stop"
$Name = "Teacher Trader"
$Engine = Join-Path (Split-Path $PSScriptRoot -Parent) "python-engine"
$Pyw = Join-Path $Engine "winvenv\Scripts\pythonw.exe"

function Stop-Trader {
    # Ending the task stops the supervisor; the trader child is stopped here.
    Get-CimInstance Win32_Process -Filter "Name like 'python%'" |
        Where-Object { $_.CommandLine -match 'teacher_trader\.py" run|teacher_trader\.py run|--program trader' } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -Confirm:$false }
}

switch ($Do) {
    "install" {
        if (-not (Test-Path $Pyw)) { throw "missing $Pyw" }
        $action = New-ScheduledTaskAction -Execute $Pyw -WorkingDirectory $Engine `
            -Argument "`"$Engine\teacher_service.py`" --program trader"
        $trigger = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
        $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
            -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) `
            -MultipleInstances IgnoreNew -StartWhenAvailable
        Register-ScheduledTask -TaskName $Name -Action $action -Trigger $trigger -Settings $settings `
            -Description "Trades the teacher's admitted calls by the owner's rules (TE_MODE paper or real)." `
            -Force | Out-Null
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
        "$Name : $($t.State)"
        Get-CimInstance Win32_Process -Filter "Name like 'python%'" |
            Where-Object { $_.CommandLine -match 'teacher_trader\.py|--program trader' } |
            ForEach-Object { "  pid $($_.ProcessId): $(($_.CommandLine -split 'python-engine\\')[-1])" }
        $log = Join-Path $Engine "data\teacher_trader.log"
        if (Test-Path $log) { "  last log lines:"; Get-Content $log -Tail 8 -Encoding UTF8 | ForEach-Object { "    $_" } }
    }
}
