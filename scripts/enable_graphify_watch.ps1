$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    throw 'Chay SETUP.cmd de tao .venv truoc.'
}

& $python -c 'import graphify, watchdog'
if ($LASTEXITCODE -ne 0) {
    throw 'Cai Graphify bang .venv\Scripts\python.exe -m pip install "graphifyy[watch]==0.9.131".'
}

$taskName = 'Rea-Video Graphify'
$existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existing -and $existing.Actions.WorkingDirectory -ne $projectRoot) {
    throw 'Tac vu Rea-Video Graphify da tro den thu muc khac.'
}
$account = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$watchCommand = @'
$env:PYTHONUNBUFFERED = '1'
New-Item -ItemType Directory -Path .cache -Force | Out-Null
$log = '.cache\graphify-watch.log'
& .\Graphify.cmd update . *> $log
& .\Graphify.cmd watch . *>> $log
exit $LASTEXITCODE
'@

$action = New-ScheduledTaskAction -Execute (Get-Command powershell.exe -CommandType Application).Source `
    -Argument ('-NoProfile -NonInteractive -WindowStyle Hidden -Command "' + (($watchCommand -split '\r?\n') -join '; ') + '"') `
    -WorkingDirectory $projectRoot
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $account
$principal = New-ScheduledTaskPrincipal -UserId $account -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger `
    -Principal $principal -Settings $settings `
    -Description 'Cap nhat do thi ma nguon Rea-Video khi luu tep.' -Force | Out-Null
Start-ScheduledTask -TaskName $taskName
Get-ScheduledTask -TaskName $taskName | Select-Object TaskName, State
