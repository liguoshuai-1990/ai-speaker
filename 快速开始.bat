@echo off
chcp 65001 >nul
echo ========================================
echo 智能音箱快速启动脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

echo [1/3] 检查依赖...
pip show pyaudio >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖包...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败，请手动运行: pip install -r requirements.txt
        pause
        exit /b 1
    )
) else (
    echo 依赖已安装
)

echo.
echo [2/3] 检查环境变量...
if "%OPENAI_API_KEY%"=="" (
    if "%DOUBAO_API_KEY%"=="" (
        echo [警告] 未检测到API密钥环境变量
        echo 请设置以下环境变量之一:
        echo   - OPENAI_API_KEY (用于ChatGPT)
        echo   - DOUBAO_API_KEY (用于豆包)
        echo.
        echo 临时设置方法:
        echo   set OPENAI_API_KEY=your-key-here
        echo.
        set /p api_key="请输入你的API密钥 (或按回车跳过): "
        if not "!api_key!"=="" (
            set OPENAI_API_KEY=!api_key!
        )
    )
)

echo.
echo [3/3] 启动程序...
echo.
python main.py

if errorlevel 1 (
    echo.
    echo [错误] 程序运行失败
    pause
)

