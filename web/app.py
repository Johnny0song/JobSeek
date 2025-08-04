import asyncio
import json
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.requests import Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from utils.config import settings
from utils.helpers import format_timestamp
from agent.core import agent_manager, process_message
from database.models import get_db
from database.crud import (
    create_user, get_user, search_jobs, create_job_posting,
    get_job_statistics, create_resume, get_user_resumes
)

# ==================== FastAPI应用初始化 ====================
"""
Web应用架构说明：
================
JobSeek Agent的Web界面采用FastAPI框架构建，提供：

1. RESTful API接口 - 供前端调用
2. WebSocket支持 - 实时通信
3. 静态文件服务 - CSS、JS、图片等
4. 模板渲染 - HTML页面生成
5. 数据库集成 - 数据持久化

技术栈：
- FastAPI: 高性能异步Web框架
- Jinja2: 模板引擎
- SQLAlchemy: ORM数据库操作
- Pydantic: 数据验证和序列化
- WebSocket: 实时双向通信
"""

# 创建FastAPI应用实例
app = FastAPI(
    title="JobSeek Agent",
    description="智能求职助手API",
    version="1.0.0"
)

# 挂载静态文件目录 - 提供CSS、JS、图片等静态资源
app.mount("/static", StaticFiles(directory="web/static"), name="static")

# 配置Jinja2模板引擎 - 用于渲染HTML页面
templates = Jinja2Templates(directory="web/templates")

# ==================== 数据模型定义 ====================
"""
Pydantic数据模型用于：
1. API请求/响应的数据验证
2. 自动生成API文档
3. 类型安全和IDE支持
4. 数据序列化/反序列化
"""

class ChatMessage(BaseModel):
    """聊天消息数据模型"""
    message: str                    # 用户消息内容
    session_id: Optional[str] = None  # 会话ID，用于区分不同对话
    user_id: Optional[int] = 1      # 用户ID，默认为1

class JobSearchRequest(BaseModel):
    """职位搜索请求数据模型"""
    keyword: str                    # 搜索关键词
    location: Optional[str] = ""    # 地点筛选
    company: Optional[str] = ""     # 公司筛选
    limit: Optional[int] = 10       # 结果数量限制

class ResumeRequest(BaseModel):
    """简历请求数据模型"""
    title: str                      # 简历标题
    content: str                    # 简历内容
    user_id: int                    # 用户ID

# ==================== WebSocket连接管理 ====================
"""
WebSocket管理器用于：
1. 管理实时连接
2. 支持多用户同时在线
3. 实现实时消息推送
4. 连接状态监控
"""

class ConnectionManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []  # 活跃连接列表
        
    async def connect(self, websocket: WebSocket):
        """接受新的WebSocket连接"""
        await websocket.accept()
        self.active_connections.append(websocket)
        
    def disconnect(self, websocket: WebSocket):
        """断开WebSocket连接"""
        self.active_connections.remove(websocket)
        
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """向指定连接发送个人消息"""
        await websocket.send_text(message)
        
    async def broadcast(self, message: str):
        """向所有连接广播消息"""
        for connection in self.active_connections:
            await connection.send_text(message)

# 创建全局连接管理器实例
manager = ConnectionManager()

# ==================== 页面路由 ====================
"""
页面路由提供用户界面，包括：
1. 主页 - 系统介绍和导航
2. 聊天页面 - 与AI助手对话
3. 职位搜索页面 - 直接搜索职位
4. 简历管理页面 - 管理个人简历
5. 数据统计页面 - 查看使用统计
"""

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """
    主页路由
    
    功能：
    - 显示系统介绍
    - 提供功能导航
    - 展示系统特色
    """
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/chat", response_class=HTMLResponse)
async def chat_page(request: Request):
    """
    聊天页面路由
    
    功能：
    - 提供与AI助手的对话界面
    - 支持实时消息交互
    - 显示对话历史
    - 提供建议功能
    """
    return templates.TemplateResponse("chat.html", {"request": request})

@app.get("/jobs", response_class=HTMLResponse)
async def jobs_page(request: Request):
    """
    职位搜索页面路由
    
    功能：
    - 提供职位搜索界面
    - 支持多条件筛选
    - 显示搜索结果
    - 职位详情查看
    """
    return templates.TemplateResponse("jobs.html", {"request": request})

@app.get("/resume", response_class=HTMLResponse)
async def resume_page(request: Request):
    """
    简历管理页面路由
    
    功能：
    - 简历创建和编辑
    - 简历列表管理
    - 简历分析功能
    - 简历优化建议
    """
    return templates.TemplateResponse("resume.html", {"request": request})

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    """
    数据统计页面路由
    
    功能：
    - 显示使用统计
    - 职位搜索历史
    - 简历分析结果
    - 系统使用报告
    """
    return templates.TemplateResponse("dashboard.html", {"request": request})

# ==================== API路由 ====================
"""
RESTful API提供：
1. 聊天功能 - 与AI助手交互
2. 职位搜索 - 搜索和分析职位
3. 简历管理 - 创建和管理简历
4. 会话管理 - 管理对话会话
5. 数据统计 - 获取使用统计
"""

@app.post("/api/chat")
async def chat_endpoint(
    chat_request: ChatMessage,
    db: Session = Depends(get_db)
):
    """
    聊天API端点
    
    功能：
    - 接收用户消息
    - 调用AI Agent处理
    - 返回智能回复
    - 保存对话记录
    
    工作流程：
    1. 验证请求数据
    2. 生成会话ID（如果未提供）
    3. 调用Agent处理消息
    4. 返回处理结果
    """
    try:
        # 生成会话ID（如果未提供）
        session_id = chat_request.session_id or str(uuid.uuid4())
        
        # 调用Agent处理消息
        result = await process_message(
            message=chat_request.message,
            session_id=session_id,
            user_id=chat_request.user_id
        )
        
        # 添加会话ID到响应
        result["session_id"] = session_id
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/jobs/search")
async def search_jobs_endpoint(
    search_request: JobSearchRequest,
    db: Session = Depends(get_db)
):
    """
    职位搜索API端点
    
    功能：
    - 根据关键词搜索职位
    - 支持地点和公司筛选
    - 返回结构化职位数据
    - 支持分页和限制
    
    搜索逻辑：
    1. 根据关键词匹配职位标题、描述、要求
    2. 按地点和公司进行筛选
    3. 按创建时间排序
    4. 返回指定数量的结果
    """
    try:
        # 调用数据库搜索函数
        jobs = search_jobs(
            db=db,
            keyword=search_request.keyword,
            location=search_request.location,
            company=search_request.company,
            limit=search_request.limit
        )
        
        # 格式化返回数据
        return {
            "jobs": [
                {
                    "id": job.id,
                    "title": job.title,
                    "company": job.company,
                    "location": job.location,
                    "salary": job.salary,
                    "description": job.description,
                    "requirements": job.requirements,
                    "url": job.url,
                    "created_at": format_timestamp(job.created_at)
                }
                for job in jobs
            ],
            "total": len(jobs)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/jobs/create")
async def create_job_endpoint(
    job_data: dict,
    db: Session = Depends(get_db)
):
    """
    创建职位信息API端点
    
    功能：
    - 手动添加职位信息
    - 支持完整的职位数据
    - 数据验证和保存
    - 返回创建结果
    """
    try:
        job = create_job_posting(
            db=db,
            title=job_data["title"],
            company=job_data["company"],
            location=job_data["location"],
            description=job_data["description"],
            salary=job_data.get("salary"),
            requirements=job_data.get("requirements"),
            url=job_data.get("url"),
            source=job_data.get("source", "manual")
        )
        
        return {
            "id": job.id,
            "title": job.title,
            "company": job.company,
            "status": "created"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/jobs/statistics")
async def get_job_statistics_endpoint(db: Session = Depends(get_db)):
    """
    获取职位统计信息API端点
    
    功能：
    - 统计职位总数
    - 按公司统计职位数量
    - 按地点统计职位数量
    - 薪资分布统计
    """
    try:
        stats = get_job_statistics(db)
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/resume/create")
async def create_resume_endpoint(
    resume_request: ResumeRequest,
    db: Session = Depends(get_db)
):
    """
    创建简历API端点
    
    功能：
    - 创建新的简历记录
    - 保存简历内容
    - 关联用户信息
    - 返回创建结果
    """
    try:
        resume = create_resume(
            db=db,
            user_id=resume_request.user_id,
            title=resume_request.title,
            content=resume_request.content
        )
        
        return {
            "id": resume.id,
            "title": resume.title,
            "status": "created"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/resume/list/{user_id}")
async def list_resumes_endpoint(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    获取用户简历列表API端点
    
    功能：
    - 获取指定用户的所有简历
    - 按更新时间排序
    - 返回简历摘要信息
    - 支持简历管理
    """
    try:
        resumes = get_user_resumes(db, user_id)
        
        return {
            "resumes": [
                {
                    "id": resume.id,
                    "title": resume.title,
                    "content": resume.content[:200] + "..." if len(resume.content) > 200 else resume.content,
                    "created_at": format_timestamp(resume.created_at),
                    "updated_at": format_timestamp(resume.updated_at)
                }
                for resume in resumes
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/conversations/{user_id}")
async def get_conversation_history_endpoint(
    user_id: int,
    session_id: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    获取对话历史API端点
    
    功能：
    - 获取指定用户的对话历史
    - 支持按会话ID筛选
    - 支持分页和限制
    - 返回格式化的对话记录
    """
    try:
        from database.crud import get_conversation_history
        
        # 获取对话历史
        conversations = get_conversation_history(
            db=db,
            user_id=user_id,
            session_id=session_id,
            limit=limit
        )
        
        # 格式化返回数据
        return {
            "conversations": [
                {
                    "id": conv.id,
                    "session_id": conv.session_id,
                    "message": conv.message,
                    "response": conv.response,
                    "timestamp": format_timestamp(conv.timestamp),
                    "tool_used": conv.tool_used
                }
                for conv in conversations
            ],
            "total": len(conversations)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/session/{session_id}/info")
async def get_session_info_endpoint(session_id: str):
    """
    获取会话信息API端点
    
    功能：
    - 获取指定会话的详细信息
    - 包括消息数量、创建时间等
    - 用于会话管理和监控
    """
    try:
        agent = agent_manager.get_agent()
        session_info = await agent.get_session_info(session_id)
        return session_info
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/session/{session_id}")
async def clear_session_endpoint(session_id: str):
    """
    清理会话API端点
    
    功能：
    - 清除指定会话的所有数据
    - 释放内存资源
    - 重置对话状态
    """
    try:
        agent = agent_manager.get_agent()
        success = await agent.clear_session(session_id)
        
        if success:
            return {"status": "success", "message": "会话已清理"}
        else:
            raise HTTPException(status_code=500, detail="清理会话失败")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== WebSocket路由 ====================
"""
WebSocket提供实时通信功能：
1. 实时消息推送
2. 双向数据通信
3. 连接状态管理
4. 多用户支持
"""

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """
    WebSocket端点
    
    功能：
    - 建立实时双向通信
    - 处理实时消息
    - 管理连接状态
    - 支持多用户同时在线
    
    通信协议：
    - 客户端发送JSON格式消息
    - 服务器返回处理结果
    - 支持连接断开处理
    """
    await manager.connect(websocket)
    try:
        while True:
            # 接收客户端消息
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # 调用Agent处理消息
            result = await process_message(
                message=message_data["message"],
                session_id=session_id,
                user_id=message_data.get("user_id", 1)
            )
            
            # 发送处理结果给客户端
            await manager.send_personal_message(
                json.dumps(result),
                websocket
            )
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# ==================== 系统路由 ====================

@app.get("/health")
async def health_check():
    """
    健康检查端点
    
    功能：
    - 检查系统运行状态
    - 返回系统信息
    - 用于监控和负载均衡
    """
    return {
        "status": "healthy",
        "timestamp": format_timestamp(),
        "version": "1.0.0"
    }

# ==================== 应用生命周期事件 ====================

@app.on_event("startup")
async def startup_event():
    """
    应用启动事件
    
    功能：
    - 初始化系统组件
    - 创建数据库表
    - 添加示例数据
    - 启动日志记录
    """
    print("JobSeek Agent 正在启动...")
    print(f"服务地址: http://{settings.host}:{settings.port}")
    print(f"调试模式: {settings.debug}")
    
    # 创建数据库表
    from database.models import create_tables
    create_tables()
    print("数据库表已创建")
    
    # 添加示例职位数据
    from database.crud import create_job_posting
    from database.models import get_db
    
    # 获取数据库会话
    db = next(get_db())
    try:
        # 检查是否已有数据
        existing_jobs = db.query(database.models.JobPosting).count()
        if existing_jobs == 0:
            # 添加示例职位数据
            sample_jobs = [
                {
                    "title": "Python开发工程师",
                    "company": "腾讯科技",
                    "location": "深圳",
                    "salary": "25k-40k",
                    "description": "负责公司核心产品的Python后端开发，参与系统架构设计和技术选型。",
                    "requirements": "本科及以上学历，3年以上Python开发经验，熟悉Django/Flask框架",
                    "url": "https://example.com/job1",
                    "source": "sample"
                },
                {
                    "title": "Python数据分析师",
                    "company": "阿里巴巴",
                    "location": "杭州",
                    "salary": "20k-35k",
                    "description": "负责业务数据分析，构建数据模型，提供数据驱动的决策支持。",
                    "requirements": "本科及以上学历，2年以上数据分析经验，精通Python、SQL、Pandas",
                    "url": "https://example.com/job2",
                    "source": "sample"
                },
                {
                    "title": "Python机器学习工程师",
                    "company": "字节跳动",
                    "location": "北京",
                    "salary": "30k-50k",
                    "description": "负责机器学习模型的开发、训练和部署，优化推荐算法效果。",
                    "requirements": "硕士及以上学历，3年以上机器学习经验，熟悉TensorFlow/PyTorch",
                    "url": "https://example.com/job3",
                    "source": "sample"
                }
            ]
            
            for job_data in sample_jobs:
                create_job_posting(
                    db=db,
                    title=job_data["title"],
                    company=job_data["company"],
                    location=job_data["location"],
                    description=job_data["description"],
                    salary=job_data["salary"],
                    requirements=job_data["requirements"],
                    url=job_data["url"],
                    source=job_data["source"]
                )
            print("示例职位数据已添加")
    except Exception as e:
        print(f"添加示例数据失败: {e}")
    finally:
        db.close()

@app.on_event("shutdown")
async def shutdown_event():
    """
    应用关闭事件
    
    功能：
    - 清理系统资源
    - 关闭数据库连接
    - 清理会话数据
    - 保存系统状态
    """
    print("JobSeek Agent 正在关闭...")
    await agent_manager.cleanup_inactive_sessions() 