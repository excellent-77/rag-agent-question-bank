@echo off
chcp 65001 > nul
cd /d %~dp0

echo ========================================
echo   启动 RAG + Agent 问答系统
echo ========================================
echo.

if not exist .env (
    echo [ERROR] .env 文件不存在
    echo 请先运行 install.bat 并配置 API Keys
    pause
    exit /b 1
)

if not exist vector_db (
    echo [WARN] 向量数据库未构建
    echo 正在构建向量数据库，这可能需要几分钟...
    python src/vector_store.py
    if errorlevel 1 (
        echo [ERROR] 向量数据库构建失败
        pause
        exit /b 1
    )
)

echo.
echo 启动问答系统...
python src/main.py

pause
