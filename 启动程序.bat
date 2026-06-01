@echo off
chcp 65001 >nul
echo ========================================
echo   批量Ping可视化监控工具
echo ========================================
echo.
echo 正在启动程序...
echo.

REM 切换到脚本所在目录
cd /d "%~dp0"

REM 使用 python.exe 明确指定执行器
python.exe main.py

if errorlevel 1 (
    echo.
    echo 程序运行出错！
    echo 请检查是否已安装所有依赖库。
    echo 安装命令: pip install -r requirements.txt
    echo.
    pause
) else (
    REM 程序正常退出，无需暂停
    exit /b 0
)
