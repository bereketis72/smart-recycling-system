# Shared bootstrap. Prefer a project environment, then an explicit/runtime Python.
param([string]$Python='')
$projectRoot = Split-Path -Parent $PSScriptRoot
$candidates = @($Python, $env:BTU_PYTHON, (Join-Path $projectRoot '.venv/Scripts/python.exe'))
foreach ($name in @('python','py')) {
    $command = Get-Command $name -ErrorAction SilentlyContinue
    if ($command) { $candidates += $command.Source }
}
$pythonPath = $null
foreach ($candidate in $candidates) {
    if (-not $candidate) { continue }
    if (-not (Test-Path -LiteralPath $candidate)) {
        if ($candidate -eq $Python -or $candidate -eq $env:BTU_PYTHON) { throw 'Belirtilen Python bulunamadi.' }
        continue
    }
    & $candidate -c 'import sys; sys.exit(0 if sys.version_info[:2] == (3,12) else 1)' 2>$null
    if ($LASTEXITCODE -eq 0) { $pythonPath = $candidate; break }
    if ($candidate -eq $Python -or $candidate -eq $env:BTU_PYTHON) { throw 'Bu prototip Python 3.12 gerektiriyor.' }
}
if (-not $pythonPath) { throw 'Python 3.12 bulunamadi. docs/KURULUM.md dosyasini izle veya -Python ile python.exe yolunu belirt.' }
$localPackages = Join-Path $projectRoot 'data/pio_tools'
$paths = @($projectRoot)
if (Test-Path -LiteralPath $localPackages) { $paths += $localPackages }
if ($env:PYTHONPATH) { $paths += $env:PYTHONPATH }
$env:PYTHONPATH = $paths -join [IO.Path]::PathSeparator
$env:PYTHONIOENCODING = 'utf-8'
