param([string]$SerialPort='', [string]$Python='', [switch]$AllowLid10Test)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'python_runtime.ps1') -Python $Python
Set-Location -LiteralPath $projectRoot
$servoArguments = @('-m', 'scripts.servo_panel')
if ($SerialPort) { $servoArguments += @('--serial', $SerialPort) }
if ($AllowLid10Test) { $servoArguments += '--allow-lid10-test' }
Write-Host 'Servo ekrani: http://127.0.0.1:8892/'
Write-Host 'Bu pencereyi kullanim boyunca acik tut. Cikis: Ctrl+C.'
& $pythonPath @servoArguments
exit $LASTEXITCODE
