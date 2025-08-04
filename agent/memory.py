import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from collections import deque
from utils.helpers import format_timestamp

logger = logging.getLogger(__name__)

class Memory:
    """Agent记忆管理类"""
    
    def __init__(self, max_messages: int = 50, max_days: int = 7):
        self.max_messages = max_messages
        self.max_days = max_days
        self.conversation_history = deque(maxlen=max_messages)
        self.user_preferences = {}
        self.context_data = {}
        
    def add_message(self, role: str, content: str, timestamp: Optional[datetime] = None) -> None:
        """添加消息到记忆"""
        if timestamp is None:
            timestamp = datetime.now()
            
        message = {
            "role": role,
            "content": content,
            "timestamp": timestamp,
            "formatted_time": format_timestamp(timestamp)
        }
        
        self.conversation_history.append(message)
        logger.info(f"添加消息到记忆: {role} - {content[:50]}...")
        
    def get_recent_messages(self, count: int = 10) -> List[Dict[str, Any]]:
        """获取最近的消息"""
        return list(self.conversation_history)[-count:]
        
    def get_conversation_summary(self) -> str:
        """获取对话摘要"""
        if not self.conversation_history:
            return "暂无对话历史"
            
        messages = list(self.conversation_history)
        summary_parts = []
        
        for msg in messages[-5:]:  # 只取最近5条消息
            role = "用户" if msg["role"] == "user" else "助手"
            summary_parts.append(f"{role}: {msg['content'][:100]}...")
            
        return "\n".join(summary_parts)
        
    def set_user_preference(self, key: str, value: Any) -> None:
        """设置用户偏好"""
        self.user_preferences[key] = value
        logger.info(f"设置用户偏好: {key} = {value}")
        
    def get_user_preference(self, key: str, default: Any = None) -> Any:
        """获取用户偏好"""
        return self.user_preferences.get(key, default)
        
    def set_context_data(self, key: str, value: Any) -> None:
        """设置上下文数据"""
        self.context_data[key] = value
        
    def get_context_data(self, key: str, default: Any = None) -> Any:
        """获取上下文数据"""
        return self.context_data.get(key, default)
        
    def clear_old_messages(self) -> None:
        """清理旧消息"""
        cutoff_time = datetime.now() - timedelta(days=self.max_days)
        old_messages = []
        
        for msg in self.conversation_history:
            if msg["timestamp"] < cutoff_time:
                old_messages.append(msg)
                
        for msg in old_messages:
            self.conversation_history.remove(msg)
            
        if old_messages:
            logger.info(f"清理了 {len(old_messages)} 条旧消息")
            
    def export_memory(self) -> Dict[str, Any]:
        """导出记忆数据"""
        return {
            "conversation_history": list(self.conversation_history),
            "user_preferences": self.user_preferences,
            "context_data": self.context_data,
            "export_time": format_timestamp()
        }
        
    def import_memory(self, data: Dict[str, Any]) -> None:
        """导入记忆数据"""
        if "conversation_history" in data:
            self.conversation_history.clear()
            for msg in data["conversation_history"]:
                self.conversation_history.append(msg)
                
        if "user_preferences" in data:
            self.user_preferences.update(data["user_preferences"])
            
        if "context_data" in data:
            self.context_data.update(data["context_data"])
            
        logger.info("记忆数据导入完成")
        
    def get_memory_stats(self) -> Dict[str, Any]:
        """获取记忆统计信息"""
        return {
            "total_messages": len(self.conversation_history),
            "user_preferences_count": len(self.user_preferences),
            "context_data_count": len(self.context_data),
            "oldest_message": format_timestamp(self.conversation_history[0]["timestamp"]) if self.conversation_history else None,
            "newest_message": format_timestamp(self.conversation_history[-1]["timestamp"]) if self.conversation_history else None
        }

class SessionMemory:
    """会话记忆管理类"""
    
    def __init__(self):
        self.sessions = {}
        
    def get_session_memory(self, session_id: str) -> Memory:
        """获取会话记忆"""
        if session_id not in self.sessions:
            self.sessions[session_id] = Memory()
        return self.sessions[session_id]
        
    def clear_session(self, session_id: str) -> None:
        """清理会话"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"清理会话: {session_id}")
            
    def get_all_sessions(self) -> List[str]:
        """获取所有会话ID"""
        return list(self.sessions.keys())
        
    def cleanup_old_sessions(self, max_age_hours: int = 24) -> None:
        """清理旧会话"""
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        sessions_to_remove = []
        
        for session_id, memory in self.sessions.items():
            if memory.conversation_history:
                oldest_msg = memory.conversation_history[0]
                if oldest_msg["timestamp"] < cutoff_time:
                    sessions_to_remove.append(session_id)
                    
        for session_id in sessions_to_remove:
            self.clear_session(session_id)
            
        if sessions_to_remove:
            logger.info(f"清理了 {len(sessions_to_remove)} 个旧会话")

# 全局会话记忆管理器
session_memory = SessionMemory() 