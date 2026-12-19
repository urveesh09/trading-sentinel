# Teacher Execution: always-on reader as a Windows scheduled task (watch-only).
#   powershell -File scripts\teacher_reader_task.ps1 install   # starts now and at every log-on
#   powershell -File scripts\teacher_reader_task.ps1 status
#   powershell -File scripts\teacher_reader_task.ps1 remove    # stops it and removes the task
# Runs as the logged-in user, with no window and no stored password. The log is
# python-engine\data\teacher_reader.log. Keep the PC awake during market hours.
param(
    [ValidateSet("install", "remove", "status")][string]$Do = "status",
    [long]$ChatId = -1002614416699
)
$ErrorActionPreference = "Stop"
$Name = "Teacher Reader (watch-only)"
$Engine = Join-Path (Split-Path $PSScriptRoot -Parent) "python-engine"
$Pyw = Join-Path $Engine "winvenv\Scripts\pythonw.exe"

function Stop-Reader {
    # Ending the task stops the supervisor; the reader child is stopped here.
    Get-CimInstance Win32_Process -Filter "Name like 'python%'" |
        Where-Object { $_.CommandLine -match 'teacher_(service|userclient)\.py' -and $_.CommandLine -match ' run | --chat-id ' } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -Confirm:$false }
}

switch ($Do) {
    "install" {
        if (-not (Test-Path $Pyw)) { throw "missing $Pyw" }
        $action = New-ScheduledTaskAction -Execute $Pyw -WorkingDirectory $Engine `
            -Argument "`"$Engine\teacher_service.py`" --chat-id $ChatId --store-text"
        $trigger = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
        $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
            -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) `
            -MultipleInstances IgnoreNew -StartWhenAvailable
        Register-ScheduledTask -TaskName $Name -Action $action -Trigger $trigger -Settings $settings `
            -Description "Reads the teacher's Telegram channel as the partner. Watch-only: no orders, never posts." `
            -Force | Out-Null
        Start-ScheduledTask -TaskName $Name
        "installed and started: $Name"
    }
    "remove" {
        if (Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue) {
            Stop-ScheduledTask -TaskName $Name
            Unregister-ScheduledTask -TaskName $Name -Confirm:$false
        }
        Stop-Reader
        "removed: $Name"
    }
    "status" {
        $t = Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue
        if (-not $t) { "not installed"; break }
        "$Name : $($t.State)"
        Get-CimInstance Win32_Process -Filter "Name like 'python%'" |
            Where-Object { $_.CommandLine -match 'teacher_(service|userclient)\.py' -and $_.CommandLine -notmatch '--program trader' } |
            ForEach-Object { "  pid $($_.ProcessId): $(($_.CommandLine -split 'python-engine\\')[-1])" }
        $log = Join-Path $Engine "data\teacher_reader.log"
        if (Test-Path $log) { "  last log lines:"; Get-Content $log -Tail 5 -Encoding UTF8 | ForEach-Object { "    $_" } }
    }
}
