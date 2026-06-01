@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   创建桌面快捷方式
echo ========================================
echo.

REM 切换到脚本所在目录
cd /d "%~dp0"

REM 运行 PowerShell 脚本
powershell.exe -ExecutionPolicy Bypass -File "创建桌面快捷方式.ps1"

if errorlevel 1 (
    echo.
    echo 创建失败！请检查权限或手动创建快捷方式。
    echo.
    pause
)
