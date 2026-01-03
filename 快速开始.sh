#!/bin/bash

echo "========================================"
echo "智能音箱快速启动脚本"
echo "========================================"
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未检测到Python3，请先安装Python 3.8+"
    exit 1
fi

echo "[1/3] 检查依赖..."
if ! python3 -c "import pyaudio" &> /dev/null; then
    echo "正在安装依赖包..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "[错误] 依赖安装失败，请手动运行: pip3 install -r requirements.txt"
        exit 1
    fi
else
    echo "依赖已安装"
fi

echo ""
echo "[2/3] 检查环境变量..."
if [ -z "$OPENAI_API_KEY" ] && [ -z "$DOUBAO_API_KEY" ]; then
    echo "[警告] 未检测到API密钥环境变量"
    echo "请设置以下环境变量之一:"
    echo "  - OPENAI_API_KEY (用于ChatGPT)"
    echo "  - DOUBAO_API_KEY (用于豆包)"
    echo ""
    read -p "请输入你的API密钥 (或按回车跳过): " api_key
    if [ ! -z "$api_key" ]; then
        export OPENAI_API_KEY="$api_key"
    fi
fi

echo ""
echo "[3/3] 启动程序..."
echo ""
python3 main.py

