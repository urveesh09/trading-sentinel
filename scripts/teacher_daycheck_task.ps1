# Teacher Execution: the evening's check of the real trades against a replay, as a Windows scheduled task.
#   powershell -File scripts\teacher_daycheck_task.ps1 install -Ticks <archive folder>   # weekdays 17:30
#   powershell -File scripts\teacher_daycheck_task.ps1 status
#   powershell -File scripts\teacher_daycheck_task.ps1 remove
# It only reads the trader's and the reader's databases and the tick recorder's archive, sends nothing to Zerodha
# and does nothing between 08:30 and 15:50. One short message goes to the Teacher group (-Quiet: none). Results:
# python-engine\data\teacher_daycheck\<day>.json, log: python-engine\data\teacher_daycheck.log.
# It is separate from the reader and the trader: installing or removing it does not touch them.
param(
    [ValidateSet("install", "remove", "status")][string]$Do = "status",
    [string]$Ticks,
    [switch]$Quiet
)
$ErrorActionPreference = "Stop"
$Name = "Teacher Day Check"
$Engine = Join-Path (Split-Path $PSScriptRoot -Parent) "python-engine"
$Pyw = Join-Path $Engine "winvenv\Scripts\pythonw.exe"
$Existing = Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue
if ($Existing -and $Do -ne "status" -and @($Existing.Actions)[0].WorkingDirectory -ne $Engine) {
    throw "$Name belongs to a different checkout"
}

switch ($Do) {
    "install" {
        if (-not (Test-Path $Pyw)) { throw "missing $Pyw" }
        if (-not $Ticks -or -not (Test-Path (Join-Path $Ticks "*\manifest.json"))) { throw "-Ticks is not a tick archive" }
        $Ticks = (Resolve-Path $Ticks).Path
        $tell = if ($Quiet) { "" } else { " --notify" }
        $action = New-ScheduledTaskAction -Execute $Pyw -WorkingDirectory $Engine `
            -Argument "`"$Engine\teacher_daycheck.py`" run --ticks `"$Ticks`"$tell"
        $trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday, Tuesday, Wednesday, Thursday, Friday -At 17:30
        $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
            -ExecutionTimeLimit (New-TimeSpan -Hours 5) -MultipleInstances IgnoreNew -StartWhenAvailable
        Register-ScheduledTask -TaskName $Name -Action $action -Trigger $trigger -Settings $settings -Force `
            -Description "Compares the day's real Teacher trades with a replay of the same calls. Reads only." | Out-Null
        "installed: $Name, weekdays 17:30"
    }
    "remove" {
        if ($Existing) { Unregister-ScheduledTask -TaskName $Name -Confirm:$false }
        "removed: $Name"
    }
    "status" {
        if (-not $Existing) { "not installed"; break }
        $info = $Existing | Get-ScheduledTaskInfo
        "$Name : $($Existing.State), last $($info.LastRunTime) result $($info.LastTaskResult), next $($info.NextRunTime)"
        $log = Join-Path $Engine "data\teacher_daycheck.log"
        if (Test-Path $log) { Get-Content $log -Tail 12 -Encoding UTF8 }
    }
}
