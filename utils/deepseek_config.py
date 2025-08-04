"""
DeepSeek API 配置和工具
"""

import os
from typing import Dict, Any, Optional
from openai import AsyncOpenAI
from langchain_community.chat_models import ChatOpenAI

class DeepSeekConfig:
    """DeepSeek配置类"""
    
    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY", "")
        self.model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        self.base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        self.temperature = float(os.getenv("DEEPSEEK_TEMPERATURE", "0.7"))
        self.max_tokens = int(os.getenv("DEEPSEEK_MAX_TOKENS", "2000"))
        
    def get_client(self) -> AsyncOpenAI:
        """获取DeepSeek客户端"""
        return AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
    
    def get_chat_model(self) -> ChatOpenAI:
        """获取DeepSeek聊天模型"""
        return ChatOpenAI(
            model=self.model,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            openai_api_base=self.base_url,
            openai_api_key=self.api_key
        )
    
    def validate_config(self) -> bool:
        """验证配置"""
        if not self.api_key:
            return False
        if not self.base_url:
            return False
        return True

# 全局配置实例
deepseek_config = DeepSeekConfig()

def get_deepseek_client() -> AsyncOpenAI:
    """获取DeepSeek客户端"""
    return deepseek_config.get_client()

def get_deepseek_chat_model() -> ChatOpenAI:
    """获取DeepSeek聊天模型"""
    return deepseek_config.get_chat_model()

def validate_deepseek_config() -> bool:
    """验证DeepSeek配置"""
    return deepseek_config.validate_config() 