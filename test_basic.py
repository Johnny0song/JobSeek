#!/usr/bin/env python3
"""
JobSeek Agent 基础功能测试脚本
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

def test_imports():
    """测试模块导入"""
    print("🧪 测试模块导入...")
    
    try:
        # 测试配置模块
        from utils.config import settings
        print("✅ 配置模块导入成功")
        
        # 测试DeepSeek配置模块
        from utils.deepseek_config import DeepSeekConfig
        print("✅ DeepSeek配置模块导入成功")
        
        # 测试工具模块
        from agent.tools import tool_registry
        print("✅ 工具模块导入成功")
        
        # 测试记忆模块
        from agent.memory import Memory, SessionMemory
        print("✅ 记忆模块导入成功")
        
        # 测试数据库模块
        from database.models import Base
        print("✅ 数据库模块导入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 模块导入失败: {e}")
        return False

def test_config():
    """测试配置"""
    print("🧪 测试配置...")
    
    try:
        from utils.config import settings
        
        print(f"✅ 数据库URL: {settings.database_url}")
        print(f"✅ DeepSeek模型: {settings.deepseek_model}")
        print(f"✅ 调试模式: {settings.debug}")
        
        return True
        
    except Exception as e:
        print(f"❌ 配置测试失败: {e}")
        return False

def test_tools():
    """测试工具注册"""
    print("🧪 测试工具注册...")
    
    try:
        from agent.tools import tool_registry
        
        tools = tool_registry.get_all_tools()
        print(f"✅ 已注册 {len(tools)} 个工具")
        
        tool_names = list(tools.keys())
        print(f"✅ 工具列表: {', '.join(tool_names[:5])}...")
        
        return True
        
    except Exception as e:
        print(f"❌ 工具测试失败: {e}")
        return False

def test_memory():
    """测试记忆功能"""
    print("🧪 测试记忆功能...")
    
    try:
        from agent.memory import Memory, SessionMemory
        
        # 测试记忆创建
        memory = Memory()
        memory.add_message("user", "测试消息")
        memory.add_message("assistant", "测试回复")
        
        recent_messages = memory.get_recent_messages()
        print(f"✅ 记忆功能正常，有 {len(recent_messages)} 条消息")
        
        # 测试会话记忆
        session_memory = SessionMemory()
        session_memory.get_session_memory("test_session")
        print("✅ 会话记忆功能正常")
        
        return True
        
    except Exception as e:
        print(f"❌ 记忆测试失败: {e}")
        return False

def test_database():
    """测试数据库"""
    print("🧪 测试数据库...")
    
    try:
        from database.models import create_tables
        
        # 创建表（不会实际创建，只是测试导入）
        print("✅ 数据库模型导入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据库测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🤖 JobSeek Agent 基础功能测试")
    print("=" * 40)
    
    # 运行测试
    tests = [
        ("模块导入测试", test_imports),
        ("配置测试", test_config),
        ("工具注册测试", test_tools),
        ("记忆功能测试", test_memory),
        ("数据库测试", test_database),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * 20)
        
        try:
            result = test_func()
            if result:
                passed += 1
                print(f"✅ {test_name} 通过")
            else:
                print(f"❌ {test_name} 失败")
                
        except Exception as e:
            print(f"❌ {test_name} 异常: {e}")
    
    # 输出测试结果
    print("\n" + "=" * 40)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有基础测试通过！")
        print("💡 下一步：配置DeepSeek API密钥后运行完整测试")
    else:
        print("⚠️  部分测试失败，请检查代码")
    
    print("\n📋 下一步操作：")
    print("1. 获取DeepSeek API密钥")
    print("2. 编辑 .env 文件添加API密钥")
    print("3. 运行完整测试: python test_deepseek.py")
    print("4. 启动应用: python start.py")

if __name__ == "__main__":
    main() 