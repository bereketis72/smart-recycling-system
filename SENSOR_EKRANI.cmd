@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start_sensor_panel.ps1" %*
if errorlevel 1 pause
