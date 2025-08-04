import os
from typing import Optional
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# 加载环境变量
load_dotenv()

class Settings(BaseSettings):
    """应用配置类"""
    
    # DeepSeek配置
    deepseek_api_key: str = os.getenv("DEEPSEEK_API_KEY", "")
    deepseek_model: str = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
    deepseek_base_url: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    deepseek_temperature: float = float(os.getenv("DEEPSEEK_TEMPERATURE", "0.7"))
    deepseek_max_tokens: int = int(os.getenv("DEEPSEEK_MAX_TOKENS", "2000"))
    
    # 数据库配置
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./jobseek.db")
    
    # Web服务配置
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Agent配置
    agent_name: str = "JobSeek Agent"
    agent_description: str = "一个智能的求职助手，帮助用户进行求职相关的各种任务"
    
    # 工具配置
    enable_web_search: bool = os.getenv("ENABLE_WEB_SEARCH", "True").lower() == "true"
    enable_file_operations: bool = os.getenv("ENABLE_FILE_OPERATIONS", "True").lower() == "true"
    enable_data_analysis: bool = os.getenv("ENABLE_DATA_ANALYSIS", "True").lower() == "true"
    
    # 兼容性配置
    openai_api_key: str = deepseek_api_key  # 保持兼容性
    openai_model: str = deepseek_model      # 保持兼容性
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# 全局配置实例
settings = Settings()

def get_settings() -> Settings:
    """获取配置实例"""
    return settings 