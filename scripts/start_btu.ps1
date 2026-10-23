param([string]$CameraPort='',[switch]$NoBrowser)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path -Parent $PSScriptRoot
$pythonPath=Join-Path $env:LOCALAPPDATA 'Programs/Python/Python312/python.exe'
if (!(Test-Path -LiteralPath $pythonPath)) { throw 'Projenin Python 3.12 kurulumu bulunamadi.' }
$env:PYTHONPATH=Join-Path $projectRoot 'data/pio_tools'
$env:PYTHONIOENCODING='utf-8'
$logRoot=Join-Path $projectRoot 'data/service_logs'
New-Item -ItemType Directory -Path $logRoot -Force | Out-Null
if (!$CameraPort) {
    $portScript="import serial.tools.list_ports as p; ports=[x.device for x in p.comports() if x.vid==0x1a86]; print(ports[0] if len(ports)==1 else 'COM5')"
    $CameraPort=(& $pythonPath -c $portScript).Trim()
}
$started=@()
function Start-BtuService([string]$name,[string]$module,[string]$url,[string[]]$extra) {
    try { $response=Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 2; if ($response.StatusCode -eq 200) { Write-Host "$name zaten acik: $url"; return } } catch {}
    $argumentList=@('-m',$module)+$extra
    $process=Start-Process -FilePath $pythonPath -ArgumentList $argumentList -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $logRoot "$name.log") -RedirectStandardError (Join-Path $logRoot "$name.error.log")
    $script:started+=@{name=$name;pid=$process.Id;module=$module}
    $ready=$false
    for ($attempt=0;$attempt -lt 30;$attempt++) {
        if ($process.HasExited) { throw "$name acilamadi. Kayit: $logRoot/$name.error.log" }
        try { $response=Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 1; if ($response.StatusCode -eq 200) { $ready=$true;break } } catch {}
        Start-Sleep -Milliseconds 500
    }
    if (!$ready) { throw "$name henuz hazir degil. Kayit: $logRoot/$name.error.log" }
    Write-Host "$name hazir: $url"
}
Start-BtuService 'kamera' 'scripts.start_camera_panel' 'http://127.0.0.1:8890/health' @('--serial',$CameraPort)
Start-BtuService 'takip' 'scripts.start_mobile' 'http://127.0.0.1:8768/mobile/' @()
if ($started.Count) { $started | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $projectRoot 'data/desktop_services.json') -Encoding utf8 }
if (!$NoBrowser) {
    Start-Process 'http://127.0.0.1:8890/'
    Start-Process 'http://127.0.0.1:8768/mobile/'
}
Write-Host "Kamera USB portu: $CameraPort. Kapatilan tarayici sunuculari durdurmaz."
