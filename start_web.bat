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

REM 启动 Web UI
.venv\Scripts\python.exe app.py

echo.
pause
endlocal
