#!/usr/bin/env python3
"""
DeepSeek集成测试脚本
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

def test_deepseek_config():
    """测试DeepSeek配置"""
    print("🧪 测试DeepSeek配置...")
    
    try:
        from utils.deepseek_config import validate_deepseek_config, get_deepseek_client, get_deepseek_chat_model
        
        # 验证配置
        if not validate_deepseek_config():
            print("❌ DeepSeek配置验证失败")
            return False
        
        print("✅ DeepSeek配置验证通过")
        
        # 测试客户端创建
        client = get_deepseek_client()
        print("✅ DeepSeek客户端创建成功")
        
        # 测试聊天模型创建
        chat_model = get_deepseek_chat_model()
        print("✅ DeepSeek聊天模型创建成功")
        
        return True
        
    except Exception as e:
        print(f"❌ DeepSeek配置测试失败: {e}")
        return False

def test_agent_initialization():
    """测试Agent初始化"""
    print("🧪 测试Agent初始化...")
    
    try:
        from agent.core import JobSeekAgent
        
        agent = JobSeekAgent()
        print("✅ Agent初始化成功")
        
        return True
        
    except Exception as e:
        print(f"❌ Agent初始化失败: {e}")
        return False

async def test_simple_chat():
    """测试简单对话"""
    print("🧪 测试简单对话...")
    
    try:
        from agent.core import JobSeekAgent
        
        agent = JobSeekAgent()
        
        # 测试简单消息处理
        result = await agent.process_message(
            message="你好，请介绍一下你自己",
            session_id="test_session",
            user_id=1
        )
        
        if result and result.get("status") == "success":
            print("✅ 简单对话测试成功")
            print(f"回复: {result.get('response', '')[:100]}...")
            return True
        else:
            print("❌ 简单对话测试失败")
            return False
            
    except Exception as e:
        print(f"❌ 简单对话测试失败: {e}")
        return False

async def main():
    """主测试函数"""
    print("🤖 DeepSeek集成测试")
    print("=" * 40)
    
    # 检查环境变量（已通过 .env 文件自动加载）
    if not os.getenv('DEEPSEEK_API_KEY'):
        print("❌ 未设置 DEEPSEEK_API_KEY 环境变量")
        print("请在 .env 文件中添加: DEEPSEEK_API_KEY=your_api_key_here")
        return
    
    # 运行测试
    tests = [
        ("配置测试", test_deepseek_config),
        ("Agent初始化测试", test_agent_initialization),
        ("简单对话测试", test_simple_chat),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * 20)
        
        try:
            if test_name == "简单对话测试":
                result = await test_func()
            else:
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
        print("🎉 所有测试通过！DeepSeek集成成功")
    else:
        print("⚠️  部分测试失败，请检查配置")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main()) 