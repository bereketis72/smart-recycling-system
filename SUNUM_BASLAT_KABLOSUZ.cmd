@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo BTU Kablosuz Akilli Geri Donusum Sistemi + SQL Server Baslatiliyor...
python -m scripts.start_wireless_system
pause
