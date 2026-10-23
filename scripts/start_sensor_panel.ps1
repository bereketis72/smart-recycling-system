param([switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
$taskPython = 'C:/Users/berek/AppData/Local/Programs/Python/Python312/python.exe'
$env:PYTHONPATH = Join-Path $taskRoot 'data/pio_tools'
$env:PYTHONIOENCODING = 'utf-8'
$taskUrl = 'http://127.0.0.1:8891'
$taskRunning = $false
try {
    $taskHealth = Invoke-RestMethod -Uri "$taskUrl/health" -TimeoutSec 2
    if ($taskHealth.service -ne 'btu-sensor') { throw '8891 portunda başka bir servis var.' }
    $taskRunning = $true
} catch {
    if ($_.Exception.Message -eq '8891 portunda başka bir servis var.') { throw }
}
if (-not $taskRunning) {
    $taskLogs = Join-Path $taskRoot 'data/service_logs'
    New-Item -ItemType Directory -Force -Path $taskLogs | Out-Null
    $taskProcess = Start-Process -FilePath $taskPython -ArgumentList @('-m', 'scripts.start_sensor_panel') -WorkingDirectory $taskRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $taskLogs 'sensor_panel.out.log') -RedirectStandardError (Join-Path $taskLogs 'sensor_panel.err.log')
    Set-Content -LiteralPath (Join-Path $taskLogs 'sensor_panel.pid') -Value $taskProcess.Id
    for ($taskAttempt=0; $taskAttempt -lt 20; $taskAttempt++) {
        Start-Sleep -Milliseconds 250
        try {
            $taskHealth = Invoke-RestMethod -Uri "$taskUrl/health" -TimeoutSec 1
            if ($taskHealth.service -eq 'btu-sensor') { $taskRunning=$true; break }
        } catch { }
        if ($taskProcess.HasExited) { break }
    }
    if (-not $taskRunning) { throw 'Sensör ekranı başlatılamadı. data/service_logs/sensor_panel.err.log dosyasını kontrol et.' }
}
Write-Output "Sensor ekrani: $taskUrl"
if (-not $NoBrowser) { Start-Process $taskUrl }
