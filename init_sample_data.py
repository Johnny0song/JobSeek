#!/usr/bin/env python3
"""
JobSeek Agent 示例数据初始化脚本
为所有数据库表添加示例数据，用于测试和演示
"""

import os
import sys
from pathlib import Path
from datetime import datetime, timedelta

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

# 在脚本开始时加载环境变量
load_env_file()

def init_sample_data():
    """初始化示例数据"""
    print("🚀 开始初始化示例数据...")
    
    try:
        from database.models import create_tables, get_db
        from database.crud import (
            create_user, create_job_posting, create_resume, 
            create_job_application, create_market_data, create_conversation
        )
        
        # 创建数据库表
        create_tables()
        print("✅ 数据库表已创建")
        
        # 获取数据库会话
        db = next(get_db())
        
        try:
            from sqlalchemy import text
            
            # 1. 创建示例用户
            print("📝 创建示例用户...")
            users = []
            
            # 检查是否已有用户
            existing_users = db.execute(text("SELECT COUNT(*) FROM users")).scalar()
            
            if existing_users == 0:
                sample_users = [
                    {"username": "test_user1", "email": "user1@example.com"},
                    {"username": "test_user2", "email": "user2@example.com"},
                    {"username": "job_seeker", "email": "seeker@example.com"}
                ]
                
                for user_data in sample_users:
                    user = create_user(db, user_data["username"], user_data["email"])
                    users.append(user)
                    print(f"  ✅ 创建用户: {user.username}")
            else:
                print(f"  ⚠️  已有 {existing_users} 个用户，跳过用户创建")
            
            # 2. 创建示例职位（如果还没有）
            print("💼 创建示例职位...")
            existing_jobs = db.execute(text("SELECT COUNT(*) FROM job_postings")).scalar()
            jobs = []
            
            if existing_jobs == 0:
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
                    },
                    {
                        "title": "前端开发工程师",
                        "company": "百度",
                        "location": "北京",
                        "salary": "18k-35k",
                        "description": "负责公司产品的前端开发，优化用户体验和界面交互。",
                        "requirements": "本科及以上学历，2年以上前端开发经验，精通Vue/React",
                        "url": "https://example.com/job4",
                        "source": "sample"
                    },
                    {
                        "title": "DevOps工程师",
                        "company": "美团",
                        "location": "上海",
                        "salary": "25k-45k",
                        "description": "负责公司基础设施的自动化部署和运维，提升系统稳定性。",
                        "requirements": "本科及以上学历，3年以上运维经验，熟悉Docker/K8s",
                        "url": "https://example.com/job5",
                        "source": "sample"
                    }
                ]
                
                jobs = []
                for job_data in sample_jobs:
                    job = create_job_posting(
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
                    jobs.append(job)
                    print(f"  ✅ 创建职位: {job.title} @ {job.company}")
            else:
                print(f"  ⚠️  已有 {existing_jobs} 个职位，跳过职位创建")
                # 获取现有职位用于后续关联
                from database.models import JobPosting
                jobs = db.query(JobPosting).limit(5).all()
            
            # 3. 创建示例简历
            print("📄 创建示例简历...")
            existing_resumes = db.execute(text("SELECT COUNT(*) FROM resumes")).scalar()
            
            if existing_resumes == 0 and users:
                sample_resumes = [
                    {
                        "user_id": users[0].id,
                        "title": "Python开发工程师简历",
                        "content": """
# 张三
## 联系方式
- 邮箱: zhangsan@example.com
- 电话: 138-0000-0000

## 教育背景
- 计算机科学与技术，本科，某某大学

## 工作经验
### 某某科技有限公司 (2020-2023)
- 负责公司核心产品的后端开发
- 使用Python、Django、MySQL技术栈
- 参与系统架构设计和性能优化

## 技能
- Python, Django, Flask
- MySQL, Redis, MongoDB
- Docker, Git, Linux
                        """
                    },
                    {
                        "user_id": users[1].id,
                        "title": "数据分析师简历",
                        "content": """
# 李四
## 联系方式
- 邮箱: lisi@example.com
- 电话: 139-0000-0000

## 教育背景
- 统计学，硕士，某某大学

## 工作经验
### 某某数据公司 (2021-2023)
- 负责业务数据分析和建模
- 使用Python、SQL、Pandas进行数据处理
- 构建预测模型和可视化报表

## 技能
- Python, SQL, Pandas, NumPy
- 机器学习, 统计分析
- Tableau, PowerBI
                        """
                    }
                ]
                
                for resume_data in sample_resumes:
                    resume = create_resume(
                        db=db,
                        user_id=resume_data["user_id"],
                        title=resume_data["title"],
                        content=resume_data["content"]
                    )
                    print(f"  ✅ 创建简历: {resume.title}")
            else:
                print(f"  ⚠️  已有 {existing_resumes} 个简历，跳过简历创建")
            
            # 4. 创建示例求职申请
            print("📋 创建示例求职申请...")
            existing_applications = db.execute(text("SELECT COUNT(*) FROM job_applications")).scalar()
            
            # 强制创建一些示例申请
            if users and jobs and existing_applications == 0:
                print(f"  🔍 检查条件: users={len(users)}, jobs={len(jobs)}")
                # 获取第一个用户的第一个简历
                user_resumes = db.execute(
                    text("SELECT id FROM resumes WHERE user_id = :user_id LIMIT 1"),
                    {"user_id": users[0].id}
                ).scalar()
                
                if user_resumes:
                    sample_applications = [
                        {
                            "user_id": users[0].id,
                            "job_posting_id": jobs[0].id,
                            "resume_id": user_resumes,
                            "status": "applied",
                            "notes": "对Python开发工程师职位很感兴趣"
                        },
                        {
                            "user_id": users[0].id,
                            "job_posting_id": jobs[1].id,
                            "resume_id": user_resumes,
                            "status": "pending",
                            "notes": "数据分析职位也符合我的技能"
                        }
                    ]
                    
                    for app_data in sample_applications:
                        application = create_job_application(
                            db=db,
                            user_id=app_data["user_id"],
                            job_posting_id=app_data["job_posting_id"],
                            resume_id=app_data["resume_id"],
                            notes=app_data["notes"]
                        )
                        print(f"  ✅ 创建申请: 用户{application.user_id} -> 职位{application.job_posting_id}")
            else:
                print(f"  ⚠️  已有 {existing_applications} 个申请，跳过申请创建")
            
            # 5. 创建示例市场数据
            print("📊 创建示例市场数据...")
            existing_market_data = db.execute(text("SELECT COUNT(*) FROM market_data")).scalar()
            
            if existing_market_data == 0:
                sample_market_data = [
                    {
                        "industry": "互联网",
                        "position": "Python开发工程师",
                        "location": "北京",
                        "avg_salary": 25000.0,
                        "job_count": 150,
                        "source": "sample"
                    },
                    {
                        "industry": "互联网",
                        "position": "Python开发工程师",
                        "location": "上海",
                        "avg_salary": 23000.0,
                        "job_count": 120,
                        "source": "sample"
                    },
                    {
                        "industry": "互联网",
                        "position": "Python开发工程师",
                        "location": "深圳",
                        "avg_salary": 22000.0,
                        "job_count": 100,
                        "source": "sample"
                    },
                    {
                        "industry": "金融",
                        "position": "数据分析师",
                        "location": "北京",
                        "avg_salary": 28000.0,
                        "job_count": 80,
                        "source": "sample"
                    },
                    {
                        "industry": "电商",
                        "position": "前端开发工程师",
                        "location": "杭州",
                        "avg_salary": 20000.0,
                        "job_count": 90,
                        "source": "sample"
                    }
                ]
                
                for data in sample_market_data:
                    market_data = create_market_data(
                        db=db,
                        industry=data["industry"],
                        position=data["position"],
                        location=data["location"],
                        avg_salary=data["avg_salary"],
                        job_count=data["job_count"],
                        source=data["source"]
                    )
                    print(f"  ✅ 创建市场数据: {market_data.position} @ {market_data.location}")
            else:
                print(f"  ⚠️  已有 {existing_market_data} 条市场数据，跳过市场数据创建")
            
            # 6. 创建示例对话记录
            print("💬 创建示例对话记录...")
            existing_conversations = db.execute(text("SELECT COUNT(*) FROM conversations")).scalar()
            
            # 强制创建一些示例对话
            if users and existing_conversations == 0:
                print(f"  🔍 检查条件: users={len(users)}")
                sample_conversations = [
                    {
                        "user_id": users[0].id,
                        "session_id": "sample_session_1",
                        "message": "你好，我想找Python开发的工作",
                        "response": "您好！我很乐意帮您寻找Python开发的工作机会。请问您希望在哪里工作？有什么特殊要求吗？",
                        "tool_used": "search_job_postings"
                    },
                    {
                        "user_id": users[0].id,
                        "session_id": "sample_session_1",
                        "message": "我想在北京找Python开发工作",
                        "response": "好的！我为您找到了几个北京的Python开发职位：\n1. 字节跳动 - Python机器学习工程师\n2. 百度 - 后端开发工程师\n您对这些职位感兴趣吗？",
                        "tool_used": "search_job_postings"
                    },
                    {
                        "user_id": users[1].id,
                        "session_id": "sample_session_2",
                        "message": "帮我分析一下我的简历",
                        "response": "我很乐意帮您分析简历！请提供您的简历内容，我会从技能匹配、经验描述、格式等方面为您提供改进建议。",
                        "tool_used": "analyze_resume"
                    }
                ]
                
                for conv_data in sample_conversations:
                    conversation = create_conversation(
                        db=db,
                        user_id=conv_data["user_id"],
                        session_id=conv_data["session_id"],
                        message=conv_data["message"],
                        response=conv_data["response"],
                        tool_used=conv_data["tool_used"]
                    )
                    print(f"  ✅ 创建对话: 用户{conversation.user_id} - {conversation.message[:20]}...")
            else:
                print(f"  ⚠️  已有 {existing_conversations} 条对话记录，跳过对话记录创建")
            
            print("\n🎉 示例数据初始化完成！")
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"❌ 初始化示例数据失败: {e}")
        import traceback
        traceback.print_exc()

def main():
    """主函数"""
    print("🤖 JobSeek Agent 示例数据初始化")
    print("=" * 40)
    
    init_sample_data()
    
    print("\n📋 初始化完成后的数据统计：")
    try:
        from database.models import get_db
        from sqlalchemy import text
        
        db = next(get_db())
        try:
            # 统计各表数据量
            tables = ["users", "job_postings", "resumes", "job_applications", "market_data", "conversations"]
            
            for table in tables:
                count = db.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
                print(f"  📊 {table}: {count} 条记录")
                
        finally:
            db.close()
            
    except Exception as e:
        print(f"❌ 统计失败: {e}")
    
    print("\n💡 下一步：")
    print("1. 启动应用: python start.py")
    print("2. 访问: http://localhost:8000")
    print("3. 测试各项功能")

if __name__ == "__main__":
    main() 