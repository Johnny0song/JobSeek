import asyncio
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from openai import AsyncOpenAI
from langchain.schema import HumanMessage, AIMessage
from langchain_community.chat_models import ChatOpenAI
from langchain.agents import AgentExecutor, OpenAIFunctionsAgent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.tools import tool
from langchain.schema import BaseMessage

from utils.config import settings
from utils.deepseek_config import get_deepseek_client, get_deepseek_chat_model, validate_deepseek_config
from utils.helpers import format_timestamp, clean_text
from .memory import session_memory, Memory
from .tools import tool_registry
from database.crud import create_conversation, get_conversation_history
from database.models import get_db

logger = logging.getLogger(__name__)

class JobSeekAgent:
    """
    JobSeek Agent核心类
    
    这是整个系统的AI大脑，负责：
    1. 理解用户的自然语言请求
    2. 选择合适的工具执行任务
    3. 生成智能回复
    4. 管理对话上下文
    
    架构设计：
    - 基于LangChain框架构建
    - 使用DeepSeek作为底层AI模型
    - 集成多种工具（职位搜索、简历分析等）
    - 支持会话记忆和上下文管理
    
    工作流程：
    用户输入 → 意图理解 → 工具选择 → 任务执行 → 结果生成 → 回复用户
    """
    
    def __init__(self):
        """
        初始化JobSeek Agent
        
        初始化步骤：
        1. 验证DeepSeek配置
        2. 创建AI客户端和模型
        3. 构建提示模板
        4. 注册工具集
        5. 创建Agent执行器
        """
        # 验证DeepSeek配置
        if not validate_deepseek_config():
            raise ValueError("DeepSeek配置无效，请检查API密钥和基础URL")
        
        # 初始化AI客户端和模型
        self.client = get_deepseek_client()
        self.llm = get_deepseek_chat_model()
        self.name = settings.agent_name
        self.description = settings.agent_description
        
        # 初始化提示模板 - 定义Agent的行为和知识
        self.prompt_template = self._create_prompt_template()
        
        # 初始化工具集 - Agent可以使用的功能工具
        self.tools = self._create_tools()
        
        # 创建LangChain Agent - 核心AI执行器
        self.agent = OpenAIFunctionsAgent(
            llm=self.llm,           # AI模型
            tools=self.tools,       # 可用工具
            prompt=self.prompt_template  # 行为提示
        )
        
        # 创建Agent执行器 - 管理Agent的执行流程
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=settings.debug,      # 调试模式
            max_iterations=5            # 最大迭代次数
        )
        
        logger.info("JobSeek Agent初始化完成")
        
    def _create_prompt_template(self) -> ChatPromptTemplate:
        """
        创建Agent的提示模板
        
        提示模板定义了Agent的：
        - 身份和角色
        - 能力和职责
        - 行为准则
        - 回复风格
        
        模板结构：
        - system: 系统提示（身份、能力、规则）
        - chat_history: 对话历史（上下文记忆）
        - human: 用户输入
        - agent_scratchpad: Agent思考过程
        """
        system_prompt = f"""你是一个专业的求职助手，名为{self.name}。

你的主要职责包括：
1. 帮助用户搜索和分析职位信息
2. 提供简历优化建议
3. 生成求职信和跟进邮件
4. 分析就业市场趋势
5. 提供求职策略建议

请始终保持专业、友好和有用的态度。根据用户的需求，选择合适的工具来帮助他们。

当前时间：{format_timestamp()}

请记住：
- 始终用中文回复
- 提供具体和实用的建议
- 如果用户的问题超出你的能力范围，诚实地说明并提供替代方案
- 保持对话的连贯性和上下文理解
"""

        return ChatPromptTemplate.from_messages([
            ("system", system_prompt),           # 系统身份和行为定义
            MessagesPlaceholder(variable_name="chat_history"),  # 对话历史
            ("human", "{input}"),                # 用户输入
            MessagesPlaceholder(variable_name="agent_scratchpad"),  # Agent思考过程
        ])
        
    def _create_tools(self) -> List:
        """
        创建Agent可用的工具列表
        
        工具是Agent执行具体任务的能力，包括：
        - 网络搜索工具
        - 职位搜索工具
        - 简历分析工具
        - 邮件生成工具
        - 数据分析工具
        - 文件操作工具
        
        每个工具都被包装成LangChain工具格式，
        使Agent能够自动选择合适的工具执行任务。
        """
        tools = []
        
        # 将工具注册表中的工具转换为LangChain工具格式
        for tool_name, tool_info in tool_registry.get_all_tools().items():
            tool_func = tool_info["function"]
            description = tool_info["description"]
            
            # 创建LangChain工具 - 兼容langchain 0.0.350版本
            def create_tool_wrapper(func, tool_name, tool_description):
                @tool
                async def wrapped_tool(*args, **kwargs):
                    """{tool_description}"""
                    return await func(*args, **kwargs)
                
                return wrapped_tool
            
            langchain_tool = create_tool_wrapper(tool_func, tool_name, description)
            tools.append(langchain_tool)
            
        logger.info(f"创建了 {len(tools)} 个工具")
        return tools
        
    async def process_message(
        self, 
        message: str, 
        session_id: str, 
        user_id: int = 1
    ) -> Dict[str, Any]:
        """
        处理用户消息的核心方法
        
        这是Agent的主要工作流程：
        1. 接收用户消息
        2. 保存到会话记忆
        3. 获取对话历史
        4. 执行Agent推理
        5. 生成回复
        6. 保存对话记录
        
        参数：
        - message: 用户输入的消息
        - session_id: 会话ID，用于区分不同对话
        - user_id: 用户ID，用于数据关联
        
        返回：
        - 包含回复和状态的字典
        """
        try:
            logger.info(f"处理消息: {message[:50]}...")
            
            # 获取会话记忆 - 管理对话上下文
            memory = session_memory.get_session_memory(session_id)
            
            # 添加用户消息到记忆 - 保存对话历史
            memory.add_message("user", message)
            
            # 获取对话历史 - 提供上下文给Agent
            chat_history = self._get_chat_history(memory)
            
            # 执行Agent - 核心AI推理过程
            result = await self.agent_executor.ainvoke({
                "input": message,
                "chat_history": chat_history
            })
            
            response = result.get("output", "抱歉，我无法处理您的请求。")
            
            # 添加助手回复到记忆 - 保存Agent回复
            memory.add_message("assistant", response)
            
            # 保存对话到数据库 - 持久化存储
            await self._save_conversation(user_id, session_id, message, response)
            
            return {
                "response": response,
                "session_id": session_id,
                "timestamp": format_timestamp(),
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f"处理消息失败: {e}")
            error_response = f"抱歉，处理您的请求时出现了错误: {str(e)}"
            
            return {
                "response": error_response,
                "session_id": session_id,
                "timestamp": format_timestamp(),
                "status": "error",
                "error": str(e)
            }
            
    def _get_chat_history(self, memory: Memory) -> List[BaseMessage]:
        """
        获取对话历史
        
        将内存中的对话记录转换为LangChain消息格式，
        为Agent提供上下文信息。
        
        消息类型：
        - HumanMessage: 用户消息
        - AIMessage: AI助手消息
        """
        chat_history = []
        recent_messages = memory.get_recent_messages(10)  # 获取最近10条消息
        
        for msg in recent_messages:
            if msg["role"] == "user":
                chat_history.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                chat_history.append(AIMessage(content=msg["content"]))
                
        return chat_history
        
    async def _save_conversation(
        self, 
        user_id: int, 
        session_id: str, 
        message: str, 
        response: str
    ) -> None:
        """
        保存对话到数据库
        
        将用户消息和AI回复保存到数据库，
        用于历史记录查询和数据分析。
        """
        try:
            from database.crud import create_conversation
            from database.models import get_db
            
            # 获取数据库会话
            db = next(get_db())
            try:
                # 保存对话记录
                create_conversation(
                    db=db,
                    user_id=user_id,
                    session_id=session_id,
                    message=message,
                    response=response
                )
                logger.info(f"对话已保存到数据库: session_id={session_id}")
            finally:
                db.close()
        except Exception as e:
            logger.error(f"保存对话失败: {e}")
            
    async def get_conversation_summary(self, session_id: str) -> str:
        """获取对话摘要"""
        memory = session_memory.get_session_memory(session_id)
        return memory.get_conversation_summary()
        
    async def clear_session(self, session_id: str) -> bool:
        """
        清理会话
        
        清除指定会话的所有记忆和上下文，
        相当于开始新的对话。
        """
        try:
            session_memory.clear_session(session_id)
            logger.info(f"清理会话: {session_id}")
            return True
        except Exception as e:
            logger.error(f"清理会话失败: {e}")
            return False
            
    async def get_session_info(self, session_id: str) -> Dict[str, Any]:
        """获取会话信息"""
        memory = session_memory.get_session_memory(session_id)
        return memory.get_memory_stats()
        
    async def set_user_preference(
        self, 
        session_id: str, 
        key: str, 
        value: Any
    ) -> None:
        """设置用户偏好"""
        memory = session_memory.get_session_memory(session_id)
        memory.set_user_preference(key, value)
        
    async def get_user_preference(
        self, 
        session_id: str, 
        key: str, 
        default: Any = None
    ) -> Any:
        """获取用户偏好"""
        memory = session_memory.get_session_memory(session_id)
        return memory.get_user_preference(key, default)

class AgentManager:
    """
    Agent管理器
    
    负责管理多个Agent实例，支持：
    - 创建新的Agent
    - 获取现有Agent
    - 清理Agent资源
    - 会话管理
    
    设计模式：单例模式 + 工厂模式
    """
    
    def __init__(self):
        self.agents = {}           # 存储Agent实例
        self.default_agent = None  # 默认Agent
        
    def create_agent(self, agent_id: str = "default") -> JobSeekAgent:
        """
        创建Agent实例
        
        如果Agent不存在则创建新的，
        如果已存在则返回现有实例。
        """
        if agent_id not in self.agents:
            self.agents[agent_id] = JobSeekAgent()
            if agent_id == "default":
                self.default_agent = self.agents[agent_id]
                
        return self.agents[agent_id]
        
    def get_agent(self, agent_id: str = "default") -> Optional[JobSeekAgent]:
        """
        获取Agent实例
        
        如果Agent不存在则自动创建。
        """
        if agent_id not in self.agents:
            return self.create_agent(agent_id)
        return self.agents[agent_id]
        
    def remove_agent(self, agent_id: str) -> bool:
        """移除Agent实例"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            if agent_id == "default":
                self.default_agent = None
            return True
        return False
        
    def get_all_agents(self) -> List[str]:
        """获取所有Agent ID"""
        return list(self.agents.keys())
        
    async def cleanup_inactive_sessions(self) -> None:
        """清理非活跃会话"""
        session_memory.cleanup_old_sessions()

# 全局Agent管理器实例
agent_manager = AgentManager()

# 便捷函数
async def get_agent(agent_id: str = "default") -> JobSeekAgent:
    """获取Agent实例的便捷函数"""
    return agent_manager.get_agent(agent_id)

async def process_message(
    message: str, 
    session_id: str, 
    user_id: int = 1,
    agent_id: str = "default"
) -> Dict[str, Any]:
    """
    处理消息的便捷函数
    
    这是外部调用的主要接口，
    简化了Agent的使用流程。
    """
    agent = await get_agent(agent_id)
    return await agent.process_message(message, session_id, user_id) 