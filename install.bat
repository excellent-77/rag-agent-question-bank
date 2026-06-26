@echo off
chcp 65001 > nul
echo ========================================
echo   RAG + Agent 题库问答系统 - 安装向导
echo ========================================
echo.

echo [1/3] 检查 Python 环境...
python --version
if errorlevel 1 (
    echo [ERROR] Python 未安装或不在 PATH 中
    pause
    exit /b 1
)
echo.

echo [2/3] 安装依赖包...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] 依赖安装失败
    pause
    exit /b 1
)
echo.

echo [3/3] 检查配置...
if not exist .env (
    echo [WARN] .env 文件不存在
    echo 请复制 .env.example 为 .env 并填入 API Keys
    copy .env.example .env
    echo.
    echo 请编辑 .env 文件，填入：
    echo   ANTHROPIC_API_KEY=your-key
    echo   OPENAI_API_KEY=your-key
    echo.
    pause
)

echo.
echo ========================================
echo   安装完成！
echo ========================================
echo.
echo 下一步：
echo   1. 编辑 .env 文件配置 API Keys
echo   2. 运行: python src/vector_store.py  (构建向量库)
echo   3. 运行: python src/main.py          (启动问答)
echo.
pause
