#!/bin/bash

# JobSeek Agent 快速启动脚本

echo "🚀 JobSeek Agent 快速启动"
echo "========================"

# 激活conda环境
echo "🔄 激活jobseek环境..."
source $(conda info --base)/etc/profile.d/conda.sh
conda activate jobseek

# 检查环境变量
if [ ! -f ".env" ]; then
    echo "❌ 未找到 .env 文件"
    echo "请先运行: ./setup_env.sh"
    exit 1
fi

# 检查API密钥
if ! grep -q "DEEPSEEK_API_KEY=your_deepseek_api_key_here" .env; then
    echo "✅ API密钥已配置"
else
    echo "⚠️  请先配置DeepSeek API密钥"
    echo "编辑 .env 文件并添加您的API密钥"
    exit 1
fi

# 启动应用
echo "🌐 启动JobSeek Agent..."
echo "访问地址: http://localhost:8000"
echo "按 Ctrl+C 停止服务"
echo ""

python start.py 