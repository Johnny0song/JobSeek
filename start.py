#!/usr/bin/env python3
"""
JobSeek Agent 简单启动脚本
用于快速测试和开发
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 自动加载 .env 文件
def load_env_file():
    """自动加载 .env 文件"""
    try:
        from dotenv import load_dotenv
        env_path = project_root / '.env'
        if env_path.exists():
            load_dotenv(env_path)
            print("✅ 已自动加载 .env 文件")
        else:
            print("⚠️  未找到 .env 文件，将使用系统环境变量")
    except ImportError:
        print("⚠️  python-dotenv 未安装，将使用系统环境变量")
        print("   建议安装: pip install python-dotenv")

# 在脚本开始时加载环境变量
load_env_file()

def check_dependencies():
    """检查依赖"""
    required_packages = [
        'fastapi', 'uvicorn', 'openai', 'langchain', 
        'sqlalchemy', 'pandas', 'requests'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ 缺少以下依赖包:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n请运行: pip install -r requirements.txt")
        return False
    
    return True

def check_config():
    """检查配置"""
    if not os.getenv('DEEPSEEK_API_KEY'):
        print("❌ 未设置 DEEPSEEK_API_KEY 环境变量")
        print("请创建 .env 文件并添加您的 DeepSeek API Key")
        print("参考 env.example 文件")
        return False
    
    # 检查DeepSeek配置
    try:
        from utils.deepseek_config import validate_deepseek_config
        if not validate_deepseek_config():
            print("❌ DeepSeek配置验证失败")
            return False
    except Exception as e:
        print(f"❌ DeepSeek配置检查失败: {e}")
        return False
    
    return True

def main():
    """主函数"""
    print("🤖 JobSeek Agent 启动检查")
    print("=" * 40)
    
    # 检查依赖
    print("检查依赖包...")
    if not check_dependencies():
        sys.exit(1)
    print("✅ 依赖检查通过")
    
    # 检查配置
    print("检查配置...")
    if not check_config():
        sys.exit(1)
    print("✅ 配置检查通过")
    
    # 启动应用
    print("启动应用...")
    try:
        import uvicorn
        from web.app import app
        
        print("✅ 应用启动成功!")
        print("🌐 访问地址: http://localhost:8000")
        print("📚 API文档: http://localhost:8000/docs")
        print("按 Ctrl+C 停止服务")
        
        uvicorn.run(
            "web.app:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
        
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 