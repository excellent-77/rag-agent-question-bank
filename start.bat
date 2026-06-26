@echo off
setlocal EnableDelayedExpansion

REM 切换到脚本所在目录
cd /d "%~dp0"

REM 检查虚拟环境
if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] 虚拟环境不存在
    echo [INFO] 请运行: python -m venv .venv
    echo [INFO] 然后安装依赖: .venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

REM 直接运行程序（不改变代码页，避免错误信息）
.venv\Scripts\python.exe src\main.py

echo.
pause
endlocal
