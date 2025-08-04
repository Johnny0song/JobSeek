#!/bin/bash

# JobSeek Agent 环境设置脚本

echo "🤖 JobSeek Agent 环境设置"
echo "=========================="

# 检查conda是否安装
if ! command -v conda &> /dev/null; then
    echo "❌ 未找到conda，请先安装Miniconda或Anaconda"
    exit 1
fi

# 检查jobseek环境是否存在
if conda env list | grep -q "jobseek"; then
    echo "✅ jobseek环境已存在"
else
    echo "📦 创建jobseek环境..."
    conda create -n jobseek python=3.9 -y
fi

# 激活环境
echo "🔄 激活jobseek环境..."
source $(conda info --base)/etc/profile.d/conda.sh
conda activate jobseek

# 检查依赖是否已安装
if python -c "import fastapi, uvicorn, openai, langchain" 2>/dev/null; then
    echo "✅ 依赖已安装"
else
    echo "📥 安装项目依赖..."
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
fi

# 检查环境变量文件
if [ ! -f ".env" ]; then
    echo "📝 创建环境变量文件..."
    cp env.example .env
    echo "⚠️  请编辑 .env 文件，添加您的 DeepSeek API Key"
else
    echo "✅ 环境变量文件已存在"
fi

echo ""
echo "🎉 环境设置完成！"
echo ""
echo "📋 使用说明："
echo "1. 激活环境: conda activate jobseek"
echo "2. 编辑配置: nano .env (添加API密钥)"
echo "3. 测试系统: python test_deepseek.py"
echo "4. 启动应用: python start.py"
echo ""
echo "🌐 访问地址: http://localhost:8000" 