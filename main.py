#!/usr/bin/env python3
"""
JobSeek Agent 主程序入口

项目架构说明：
================
JobSeek Agent 是一个基于AI的智能求职助手系统，采用模块化设计：

核心组件：
1. Agent核心 (agent/) - AI智能体，负责理解用户意图和执行任务
2. Web界面 (web/) - FastAPI后端 + 前端界面，提供用户交互
3. 数据库 (database/) - SQLAlchemy ORM，存储用户数据、职位信息等
4. 工具集 (agent/tools.py) - 各种功能工具，如职位搜索、简历分析等
5. 配置管理 (utils/) - 环境配置、辅助函数等

数据流向：
用户请求 → Web界面 → Agent核心 → 工具集 → 数据库 → 返回结果

技术栈：
- 后端: FastAPI + SQLAlchemy + LangChain
- 前端: HTML + CSS + JavaScript + Bootstrap
- AI: DeepSeek API + LangChain Agent
- 数据库: SQLite (可扩展为PostgreSQL/MySQL)
"""

import asyncio
import logging
import sys
import uvicorn
from pathlib import Path

# 添加项目根目录到Python路径，确保模块导入正常
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 自动加载 .env 文件
def load_env_file():
    """
    自动加载 .env 文件
    
    功能：
    - 从项目根目录查找 .env 文件
    - 自动加载环境变量到系统环境
    - 支持配置管理，避免硬编码敏感信息
    
    环境变量包括：
    - DEEPSEEK_API_KEY: AI模型API密钥
    - DATABASE_URL: 数据库连接字符串
    - HOST/PORT: Web服务配置
    """
    try:
        from dotenv import load_dotenv
        env_path = project_root / '.env'
        if env_path.exists():
            load_dotenv(env_path)
            logger = logging.getLogger(__name__)
            logger.info("已自动加载 .env 文件")
        else:
            print("⚠️  未找到 .env 文件，将使用系统环境变量")
    except ImportError:
        print("⚠️  python-dotenv 未安装，将使用系统环境变量")
        print("   建议安装: pip install python-dotenv")

# 在脚本开始时加载环境变量
load_env_file()

# 导入项目模块
from utils.config import settings          # 配置管理
from utils.helpers import setup_logging    # 日志设置
from database.models import create_tables  # 数据库模型
from agent.core import agent_manager       # Agent管理器

# 配置日志系统
setup_logging("INFO")
logger = logging.getLogger(__name__)

def init_database():
    """
    初始化数据库
    
    功能：
    - 创建所有数据库表（如果不存在）
    - 确保数据库结构正确
    - 为应用提供数据存储基础
    
    数据库表包括：
    - users: 用户信息
    - job_postings: 职位信息
    - resumes: 简历信息
    - conversations: 对话记录
    - job_applications: 求职申请
    - market_data: 市场数据
    """
    try:
        create_tables()
        logger.info("数据库初始化完成")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        sys.exit(1)

def init_agent():
    """
    初始化AI Agent
    
    功能：
    - 创建默认的JobSeek Agent实例
    - 加载AI模型和工具集
    - 准备处理用户请求
    
    Agent能力：
    - 自然语言理解
    - 职位搜索和分析
    - 简历优化建议
    - 求职信生成
    - 市场趋势分析
    """
    try:
        # 创建默认Agent
        agent = agent_manager.create_agent("default")
        logger.info("Agent初始化完成")
        return agent
    except Exception as e:
        logger.error(f"Agent初始化失败: {e}")
        sys.exit(1)

async def startup():
    """
    应用启动时的初始化工作
    
    执行顺序：
    1. 初始化数据库 - 确保数据存储可用
    2. 初始化Agent - 准备AI服务
    3. 启动Web服务 - 提供用户界面
    
    这个函数在应用启动时自动调用
    """
    logger.info("正在启动 JobSeek Agent...")
    
    # 初始化数据库
    init_database()
    
    # 初始化Agent
    init_agent()
    
    logger.info("JobSeek Agent 启动完成")

async def shutdown():
    """
    应用关闭时的清理工作
    
    功能：
    - 清理非活跃的会话数据
    - 释放资源
    - 确保数据完整性
    
    这个函数在应用关闭时自动调用
    """
    logger.info("正在关闭 JobSeek Agent...")
    
    # 清理非活跃会话
    await agent_manager.cleanup_inactive_sessions()
    
    logger.info("JobSeek Agent 已关闭")

def main():
    """
    主函数 - 程序入口点
    
    执行流程：
    1. 显示启动信息
    2. 检查必要配置
    3. 启动Web服务器
    4. 处理异常和中断
    
    Web服务器配置：
    - 框架: FastAPI (高性能异步Web框架)
    - 应用模块: web.app:app
    - 主机: 0.0.0.0 (允许外部访问)
    - 端口: 8000 (默认端口)
    - 热重载: 开发模式下启用
    """
    print("=" * 60)
    print("🤖 JobSeek Agent - 智能求职助手")
    print("=" * 60)
    print(f"版本: 1.0.0")
    print(f"调试模式: {settings.debug}")
    print(f"数据库: {settings.database_url}")
    print(f"DeepSeek模型: {settings.deepseek_model}")
    print("=" * 60)
    
    # 检查必要的配置
    if not settings.deepseek_api_key:
        logger.error("未设置 DEEPSEEK_API_KEY 环境变量")
        print("❌ 错误: 请设置 DEEPSEEK_API_KEY 环境变量")
        print("   在 .env 文件中添加: DEEPSEEK_API_KEY=your_api_key_here")
        sys.exit(1)
    
    # 启动Web服务器
    try:
        uvicorn.run(
            "web.app:app",                    # FastAPI应用入口
            host=settings.host,               # 监听地址
            port=settings.port,               # 监听端口
            reload=settings.debug,            # 开发模式热重载
            log_level="info" if settings.debug else "warning"  # 日志级别
        )
    except KeyboardInterrupt:
        logger.info("收到中断信号，正在关闭...")
    except Exception as e:
        logger.error(f"启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 