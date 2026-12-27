@echo off
chcp 65001 >nul
title Cap nhat ADT-OS
cd /d "%~dp0"
REM Cai bang git: tai ma moi roi cai lai thu vien. Cai bang zip: chep de ma moi vao thu muc nay truoc khi chay.
if exist ".git" (
  git pull --ff-only
  if errorlevel 1 (
    echo  [LOI] Khong tai duoc ma moi. ADT-OS van chay ban cu.
    pause
    exit /b 1
  )
)
call "%~dp0stop-javis.bat"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
echo.
pause
