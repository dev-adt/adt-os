@echo off
chcp 65001 >nul
title Cai dat ADT-OS
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
if errorlevel 1 (
  echo.
  echo  [LOI] Cai chua xong, doc dong bao loi o tren. Xem install-win.md, muc "Khi gap loi".
)
echo.
pause
