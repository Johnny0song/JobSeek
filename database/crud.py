from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from .models import (
    User, Conversation, JobPosting, Resume, 
    JobApplication, MarketData, Base
)

# 用户相关操作
def create_user(db: Session, username: str, email: str) -> User:
    """创建新用户"""
    db_user = User(username=username, email=email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user(db: Session, user_id: int) -> Optional[User]:
    """根据ID获取用户"""
    return db.query(User).filter(User.id == user_id).first()

def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """根据邮箱获取用户"""
    return db.query(User).filter(User.email == email).first()

# 对话记录相关操作
def create_conversation(
    db: Session, 
    user_id: int, 
    session_id: str, 
    message: str, 
    response: str,
    tool_used: Optional[str] = None
) -> Conversation:
    """创建对话记录"""
    db_conversation = Conversation(
        user_id=user_id,
        session_id=session_id,
        message=message,
        response=response,
        tool_used=tool_used
    )
    db.add(db_conversation)
    db.commit()
    db.refresh(db_conversation)
    return db_conversation

def get_conversation_history(
    db: Session, 
    user_id: int, 
    session_id: Optional[str] = None, 
    limit: int = 10
) -> List[Conversation]:
    """获取对话历史"""
    query = db.query(Conversation).filter(Conversation.user_id == user_id)
    
    if session_id:
        query = query.filter(Conversation.session_id == session_id)
    
    return query.order_by(desc(Conversation.timestamp)).limit(limit).all()

# 职位信息相关操作
def create_job_posting(
    db: Session,
    title: str,
    company: str,
    location: str,
    description: str,
    salary: Optional[str] = None,
    requirements: Optional[str] = None,
    url: Optional[str] = None,
    source: str = "unknown"
) -> JobPosting:
    """创建职位信息"""
    db_job = JobPosting(
        title=title,
        company=company,
        location=location,
        description=description,
        salary=salary,
        requirements=requirements,
        url=url,
        source=source
    )
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job

def search_jobs(
    db: Session,
    keyword: Optional[str] = None,
    location: Optional[str] = None,
    company: Optional[str] = None,
    limit: int = 20
) -> List[JobPosting]:
    """搜索职位"""
    query = db.query(JobPosting).filter(JobPosting.is_active == True)
    
    if keyword:
        query = query.filter(
            or_(
                JobPosting.title.contains(keyword),
                JobPosting.description.contains(keyword),
                JobPosting.requirements.contains(keyword)
            )
        )
    
    if location:
        query = query.filter(JobPosting.location.contains(location))
    
    if company:
        query = query.filter(JobPosting.company.contains(company))
    
    return query.order_by(desc(JobPosting.created_at)).limit(limit).all()

def get_job_by_id(db: Session, job_id: int) -> Optional[JobPosting]:
    """根据ID获取职位信息"""
    return db.query(JobPosting).filter(JobPosting.id == job_id).first()

# 简历相关操作
def create_resume(
    db: Session,
    user_id: int,
    title: str,
    content: str,
    file_path: Optional[str] = None
) -> Resume:
    """创建简历"""
    db_resume = Resume(
        user_id=user_id,
        title=title,
        content=content,
        file_path=file_path
    )
    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)
    return db_resume

def get_user_resumes(db: Session, user_id: int) -> List[Resume]:
    """获取用户的所有简历"""
    return db.query(Resume).filter(Resume.user_id == user_id).order_by(desc(Resume.updated_at)).all()

def update_resume(
    db: Session,
    resume_id: int,
    title: Optional[str] = None,
    content: Optional[str] = None,
    file_path: Optional[str] = None
) -> Optional[Resume]:
    """更新简历"""
    db_resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not db_resume:
        return None
    
    if title:
        db_resume.title = title
    if content:
        db_resume.content = content
    if file_path:
        db_resume.file_path = file_path
    
    db_resume.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_resume)
    return db_resume

# 求职申请相关操作
def create_job_application(
    db: Session,
    user_id: int,
    job_posting_id: int,
    resume_id: int,
    notes: Optional[str] = None
) -> JobApplication:
    """创建求职申请"""
    db_application = JobApplication(
        user_id=user_id,
        job_posting_id=job_posting_id,
        resume_id=resume_id,
        notes=notes
    )
    db.add(db_application)
    db.commit()
    db.refresh(db_application)
    return db_application

def get_user_applications(db: Session, user_id: int) -> List[JobApplication]:
    """获取用户的所有申请"""
    return db.query(JobApplication).filter(
        JobApplication.user_id == user_id
    ).order_by(desc(JobApplication.applied_at)).all()

def update_application_status(
    db: Session,
    application_id: int,
    status: str,
    notes: Optional[str] = None
) -> Optional[JobApplication]:
    """更新申请状态"""
    db_application = db.query(JobApplication).filter(
        JobApplication.id == application_id
    ).first()
    
    if not db_application:
        return None
    
    db_application.status = status
    if notes:
        db_application.notes = notes
    
    db.commit()
    db.refresh(db_application)
    return db_application

# 市场数据相关操作
def create_market_data(
    db: Session,
    industry: str,
    position: str,
    location: str,
    avg_salary: Optional[float] = None,
    job_count: int = 0,
    source: str = "unknown"
) -> MarketData:
    """创建市场数据"""
    db_market_data = MarketData(
        industry=industry,
        position=position,
        location=location,
        avg_salary=avg_salary,
        job_count=job_count,
        source=source
    )
    db.add(db_market_data)
    db.commit()
    db.refresh(db_market_data)
    return db_market_data

def get_market_data(
    db: Session,
    industry: Optional[str] = None,
    position: Optional[str] = None,
    location: Optional[str] = None,
    days: int = 30
) -> List[MarketData]:
    """获取市场数据"""
    query = db.query(MarketData)
    
    if industry:
        query = query.filter(MarketData.industry == industry)
    if position:
        query = query.filter(MarketData.position == position)
    if location:
        query = query.filter(MarketData.location == location)
    
    # 获取最近N天的数据
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    query = query.filter(MarketData.data_date >= cutoff_date)
    
    return query.order_by(desc(MarketData.data_date)).all()

# 统计相关操作
def get_job_statistics(db: Session) -> Dict[str, Any]:
    """获取职位统计信息"""
    total_jobs = db.query(JobPosting).filter(JobPosting.is_active == True).count()
    recent_jobs = db.query(JobPosting).filter(
        and_(
            JobPosting.is_active == True,
            JobPosting.created_at >= datetime.utcnow() - timedelta(days=7)
        )
    ).count()
    
    # 获取热门职位
    from sqlalchemy import func
    popular_positions = db.query(
        JobPosting.title,
        func.count(JobPosting.id).label('count')
    ).filter(JobPosting.is_active == True).group_by(JobPosting.title).order_by(
        func.count(JobPosting.id).desc()
    ).limit(10).all()
    
    return {
        "total_jobs": total_jobs,
        "recent_jobs": recent_jobs,
        "popular_positions": [{"title": p.title, "count": p.count} for p in popular_positions]
    } 