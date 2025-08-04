from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from typing import Optional
from utils.config import settings

# ==================== 数据库配置 ====================
"""
数据库架构说明：
================
JobSeek Agent使用SQLAlchemy ORM进行数据库操作，支持：

1. 关系型数据库 - SQLite/PostgreSQL/MySQL
2. 对象关系映射 - 简化数据库操作
3. 数据模型定义 - 清晰的数据结构
4. 会话管理 - 连接池和事务处理
5. 迁移支持 - 数据库版本管理

数据库设计原则：
- 规范化设计，避免数据冗余
- 支持扩展，易于添加新功能
- 性能优化，合理使用索引
- 数据完整性，外键约束
"""

# 创建数据库引擎 - 连接数据库
engine = create_engine(settings.database_url, echo=settings.debug)

# 创建会话工厂 - 管理数据库连接
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基础模型类 - 所有模型的父类
Base = declarative_base()

# ==================== 数据模型定义 ====================

class User(Base):
    """
    用户模型
    
    功能：
    - 存储用户基本信息
    - 支持用户认证和授权
    - 关联用户的所有数据
    
    字段说明：
    - id: 主键，用户唯一标识
    - username: 用户名，唯一
    - email: 邮箱，唯一
    - created_at: 创建时间
    - is_active: 账户状态
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(100), unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

class Conversation(Base):
    """
    对话记录模型
    
    功能：
    - 存储用户与AI的对话历史
    - 支持会话管理和上下文理解
    - 记录使用的工具和功能
    
    字段说明：
    - id: 主键，对话记录唯一标识
    - user_id: 用户ID，关联用户表
    - session_id: 会话ID，区分不同对话
    - message: 用户消息内容
    - response: AI回复内容
    - timestamp: 对话时间
    - tool_used: 使用的工具（可选）
    """
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    session_id = Column(String(100), index=True)
    message = Column(Text)
    response = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    tool_used = Column(String(100), nullable=True)

class JobPosting(Base):
    """
    职位信息模型
    
    功能：
    - 存储职位详细信息
    - 支持职位搜索和筛选
    - 记录职位来源和状态
    
    字段说明：
    - id: 主键，职位唯一标识
    - title: 职位标题
    - company: 公司名称
    - location: 工作地点
    - salary: 薪资范围
    - description: 职位描述
    - requirements: 职位要求
    - url: 职位链接
    - source: 数据来源
    - created_at: 创建时间
    - is_active: 职位状态
    """
    __tablename__ = "job_postings"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200))
    company = Column(String(200))
    location = Column(String(200))
    salary = Column(String(100), nullable=True)
    description = Column(Text)
    requirements = Column(Text, nullable=True)
    url = Column(String(500), nullable=True)
    source = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

class Resume(Base):
    """
    简历模型
    
    功能：
    - 存储用户简历信息
    - 支持简历管理和分析
    - 记录简历版本和更新
    
    字段说明：
    - id: 主键，简历唯一标识
    - user_id: 用户ID，关联用户表
    - title: 简历标题
    - content: 简历内容
    - file_path: 文件路径（可选）
    - created_at: 创建时间
    - updated_at: 更新时间
    """
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    title = Column(String(200))
    content = Column(Text)
    file_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class JobApplication(Base):
    """
    求职申请模型
    
    功能：
    - 记录用户的求职申请
    - 跟踪申请状态和进度
    - 关联职位和简历信息
    
    字段说明：
    - id: 主键，申请唯一标识
    - user_id: 用户ID，关联用户表
    - job_posting_id: 职位ID，关联职位表
    - resume_id: 简历ID，关联简历表
    - status: 申请状态（pending/applied/interviewed/offered/rejected）
    - applied_at: 申请时间
    - notes: 申请备注
    """
    __tablename__ = "job_applications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    job_posting_id = Column(Integer, index=True)
    resume_id = Column(Integer, index=True)
    status = Column(String(50), default="pending")  # pending, applied, interviewed, offered, rejected
    applied_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, nullable=True)

class MarketData(Base):
    """
    市场数据模型
    
    功能：
    - 存储就业市场分析数据
    - 支持市场趋势分析
    - 记录薪资和需求数据
    
    字段说明：
    - id: 主键，数据唯一标识
    - industry: 行业
    - position: 职位
    - location: 地点
    - avg_salary: 平均薪资
    - job_count: 职位数量
    - data_date: 数据日期
    - source: 数据来源
    """
    __tablename__ = "market_data"
    
    id = Column(Integer, primary_key=True, index=True)
    industry = Column(String(100))
    position = Column(String(100))
    location = Column(String(100))
    avg_salary = Column(Float, nullable=True)
    job_count = Column(Integer, default=0)
    data_date = Column(DateTime, default=datetime.utcnow)
    source = Column(String(100))

# ==================== 数据库操作函数 ====================

def create_tables():
    """
    创建所有数据库表
    
    功能：
    - 根据模型定义创建数据库表
    - 自动处理表结构变更
    - 确保数据库结构正确
    
    注意：
    - 只在开发环境使用
    - 生产环境应使用数据库迁移工具
    """
    Base.metadata.create_all(bind=engine)

def get_db():
    """
    获取数据库会话
    
    功能：
    - 创建数据库连接会话
    - 管理连接生命周期
    - 支持依赖注入
    
    使用方式：
    - 作为FastAPI依赖注入
    - 自动管理会话的开启和关闭
    - 支持事务处理
    
    示例：
    ```python
    def some_function(db: Session = Depends(get_db)):
        # 使用数据库会话
        result = db.query(User).all()
        return result
    ```
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close() 