param([string]$CameraPort='', [string]$Python='', [switch]$NoBrowser, [switch]$Check)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/python_runtime.ps1" -Python $Python
$launchArgs = @('-m','scripts.desktop_launcher')
if ($CameraPort) { $launchArgs += @('--camera-port',$CameraPort) }
if ($NoBrowser) { $launchArgs += '--no-browser' }
if ($Check) { $launchArgs += '--check' }
Push-Location $projectRoot
try { & $pythonPath @launchArgs; if ($LASTEXITCODE -ne 0) { throw 'BTU baslatma/kontrol tamamlanamadi.' } }
finally { Pop-Location }
