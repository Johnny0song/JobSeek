import asyncio
import logging
import json
import requests
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from utils.helpers import (
    clean_text, extract_text_from_html, validate_url, 
    create_dataframe, save_to_csv, load_from_csv,
    extract_job_info, calculate_similarity
)
from database.crud import (
    create_job_posting, search_jobs, create_market_data,
    get_market_data, get_job_statistics
)
from database.models import get_db

logger = logging.getLogger(__name__)

class ToolRegistry:
    """工具注册表"""
    
    def __init__(self):
        self.tools = {}
        
    def register(self, name: str, func: Callable, description: str = "") -> None:
        """注册工具"""
        self.tools[name] = {
            "function": func,
            "description": description
        }
        logger.info(f"注册工具: {name}")
        
    def get_tool(self, name: str) -> Optional[Callable]:
        """获取工具函数"""
        return self.tools.get(name, {}).get("function")
        
    def get_all_tools(self) -> Dict[str, Dict[str, Any]]:
        """获取所有工具"""
        return self.tools
        
    def list_tools(self) -> List[str]:
        """列出所有工具名称"""
        return list(self.tools.keys())

# 全局工具注册表
tool_registry = ToolRegistry()

# ==================== 网络工具 ====================

async def web_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    """网络搜索工具"""
    try:
        # 这里使用模拟的搜索结果，实际项目中可以集成真实的搜索API
        logger.info(f"执行网络搜索: {query}")
        
        # 模拟搜索结果
        results = [
            {
                "title": f"搜索结果1: {query}",
                "url": "https://example.com/1",
                "snippet": f"这是关于 {query} 的搜索结果摘要..."
            },
            {
                "title": f"搜索结果2: {query}",
                "url": "https://example.com/2", 
                "snippet": f"另一个关于 {query} 的相关信息..."
            }
        ]
        
        return results[:max_results]
        
    except Exception as e:
        logger.error(f"网络搜索失败: {e}")
        return []

async def scrape_webpage(url: str) -> Dict[str, Any]:
    """网页抓取工具"""
    try:
        if not validate_url(url):
            return {"error": "无效的URL"}
            
        logger.info(f"抓取网页: {url}")
        
        # 使用requests获取页面内容
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # 解析HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # 提取信息
        title = soup.title.string if soup.title else ""
        text_content = extract_text_from_html(str(soup))
        
        # 提取链接
        links = [a.get('href') for a in soup.find_all('a', href=True)]
        
        return {
            "url": url,
            "title": clean_text(title),
            "content": clean_text(text_content[:2000]),  # 限制内容长度
            "links": links[:10],  # 限制链接数量
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"网页抓取失败: {e}")
        return {"error": str(e)}

# ==================== 职位搜索工具 ====================

async def search_job_postings(
    keyword: str, 
    location: str = "", 
    company: str = "",
    limit: int = 10
) -> List[Dict[str, Any]]:
    """搜索职位信息"""
    try:
        logger.info(f"搜索职位: {keyword} in {location}")
        
        # 这里可以集成真实的职位搜索API
        # 目前使用模拟数据
        mock_jobs = [
            {
                "title": f"{keyword}工程师",
                "company": "示例公司",
                "location": location or "北京",
                "salary": "15k-25k",
                "description": f"招聘{keyword}工程师，要求相关经验...",
                "requirements": "本科及以上学历，3年以上经验",
                "url": "https://example.com/job1"
            },
            {
                "title": f"高级{keyword}开发",
                "company": "科技公司",
                "location": location or "上海", 
                "salary": "20k-35k",
                "description": f"高级{keyword}开发工程师岗位...",
                "requirements": "本科及以上学历，5年以上经验",
                "url": "https://example.com/job2"
            }
        ]
        
        # 过滤结果
        filtered_jobs = []
        for job in mock_jobs:
            if keyword.lower() in job["title"].lower():
                if not location or location.lower() in job["location"].lower():
                    if not company or company.lower() in job["company"].lower():
                        filtered_jobs.append(job)
                        
        return filtered_jobs[:limit]
        
    except Exception as e:
        logger.error(f"职位搜索失败: {e}")
        return []

async def analyze_job_market(industry: str, location: str = "") -> Dict[str, Any]:
    """分析就业市场"""
    try:
        logger.info(f"分析就业市场: {industry} in {location}")
        
        # 模拟市场分析数据
        market_data = {
            "industry": industry,
            "location": location,
            "total_jobs": 1250,
            "avg_salary": 18000,
            "salary_range": "12k-30k",
            "demand_trend": "上升",
            "popular_positions": [
                "软件工程师",
                "产品经理", 
                "数据分析师",
                "UI/UX设计师"
            ],
            "skills_in_demand": [
                "Python",
                "JavaScript",
                "React",
                "SQL",
                "机器学习"
            ],
            "analysis_date": datetime.now().isoformat()
        }
        
        return market_data
        
    except Exception as e:
        logger.error(f"市场分析失败: {e}")
        return {"error": str(e)}

# ==================== 简历分析工具 ====================

async def analyze_resume(resume_content: str) -> Dict[str, Any]:
    """分析简历内容"""
    try:
        logger.info("开始分析简历")
        
        # 提取关键信息
        job_info = extract_job_info(resume_content)
        
        # 分析技能匹配度
        skills = ["Python", "Java", "JavaScript", "SQL", "React", "Vue", "Docker", "Kubernetes"]
        found_skills = []
        
        for skill in skills:
            if skill.lower() in resume_content.lower():
                found_skills.append(skill)
                
        # 计算简历质量分数
        quality_score = min(100, len(found_skills) * 10 + len(resume_content) // 100)
        
        analysis_result = {
            "extracted_info": job_info,
            "found_skills": found_skills,
            "quality_score": quality_score,
            "word_count": len(resume_content),
            "suggestions": []
        }
        
        # 生成建议
        if quality_score < 60:
            analysis_result["suggestions"].append("建议增加更多技能描述")
        if len(resume_content) < 500:
            analysis_result["suggestions"].append("简历内容过于简短，建议补充详细信息")
        if not found_skills:
            analysis_result["suggestions"].append("建议添加具体的技术技能")
            
        return analysis_result
        
    except Exception as e:
        logger.error(f"简历分析失败: {e}")
        return {"error": str(e)}

async def optimize_resume(resume_content: str, target_position: str) -> Dict[str, Any]:
    """优化简历内容"""
    try:
        logger.info(f"优化简历，目标职位: {target_position}")
        
        # 分析当前简历
        current_analysis = await analyze_resume(resume_content)
        
        # 生成优化建议
        optimization_suggestions = [
            f"针对{target_position}职位，建议突出以下技能:",
            "1. 根据职位要求调整技能描述",
            "2. 使用量化指标展示成就",
            "3. 优化项目经验描述",
            "4. 确保简历格式清晰易读"
        ]
        
        # 生成优化后的简历模板
        optimized_template = f"""
# 个人简历

## 基本信息
[姓名]
[联系方式]
[邮箱]

## 求职意向
目标职位: {target_position}

## 技能特长
{', '.join(current_analysis.get('found_skills', []))}

## 工作经历
[按时间倒序列出相关工作经历]

## 项目经验
[详细描述相关项目经验]

## 教育背景
[学历信息]

## 其他信息
[证书、获奖等]
        """
        
        return {
            "current_analysis": current_analysis,
            "optimization_suggestions": optimization_suggestions,
            "optimized_template": optimized_template,
            "target_position": target_position
        }
        
    except Exception as e:
        logger.error(f"简历优化失败: {e}")
        return {"error": str(e)}

# ==================== 邮件生成工具 ====================

async def generate_cover_letter(
    position: str,
    company: str,
    resume_summary: str
) -> Dict[str, Any]:
    """生成求职信"""
    try:
        logger.info(f"生成求职信: {position} at {company}")
        
        cover_letter = f"""
尊敬的{company}招聘负责人：

您好！

我是[您的姓名]，非常荣幸有机会申请贵公司的{position}职位。

[个人简介段落]

根据我的简历，我具备以下相关技能和经验：
{resume_summary}

我相信我的技能和经验能够为贵公司带来价值，我期待有机会与您进一步讨论如何为{company}做出贡献。

感谢您的时间和考虑。

此致
敬礼

[您的姓名]
[联系方式]
        """
        
        return {
            "cover_letter": cover_letter,
            "position": position,
            "company": company,
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"生成求职信失败: {e}")
        return {"error": str(e)}

async def generate_follow_up_email(
    company: str,
    position: str,
    interview_date: str = ""
) -> Dict[str, Any]:
    """生成跟进邮件"""
    try:
        logger.info(f"生成跟进邮件: {position} at {company}")
        
        follow_up_email = f"""
尊敬的{company}招聘团队：

您好！

我是[您的姓名]，之前申请了贵公司的{position}职位。

{interview_date and f"我于{interview_date}参加了面试，" or ""}我想跟进一下我的申请状态。

我对这个职位非常感兴趣，相信我的技能和经验能够为贵公司带来价值。

期待您的回复。

此致
敬礼

[您的姓名]
[联系方式]
        """
        
        return {
            "follow_up_email": follow_up_email,
            "company": company,
            "position": position,
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"生成跟进邮件失败: {e}")
        return {"error": str(e)}

# ==================== 数据分析工具 ====================

async def analyze_salary_data(data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """分析薪资数据"""
    try:
        logger.info("分析薪资数据")
        
        if not data:
            return {"error": "没有数据可分析"}
            
        df = create_dataframe(data)
        
        if df.empty:
            return {"error": "数据格式错误"}
            
        # 基本统计
        analysis = {
            "total_records": len(df),
            "salary_stats": {}
        }
        
        # 如果有薪资列，进行统计分析
        if 'salary' in df.columns:
            # 提取数字部分
            salary_values = []
            for salary_str in df['salary']:
                if isinstance(salary_str, str):
                    # 简单的数字提取
                    import re
                    numbers = re.findall(r'\d+', salary_str)
                    if numbers:
                        salary_values.extend([int(n) for n in numbers])
            
            if salary_values:
                analysis["salary_stats"] = {
                    "min": min(salary_values),
                    "max": max(salary_values),
                    "avg": sum(salary_values) / len(salary_values),
                    "count": len(salary_values)
                }
        
        return analysis
        
    except Exception as e:
        logger.error(f"薪资数据分析失败: {e}")
        return {"error": str(e)}

async def create_job_market_chart(data: List[Dict[str, Any]], chart_type: str = "bar") -> str:
    """创建就业市场图表"""
    try:
        logger.info(f"创建{chart_type}图表")
        
        if not data:
            return "没有数据可生成图表"
            
        df = create_dataframe(data)
        
        if df.empty:
            return "数据格式错误，无法生成图表"
            
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 创建图表
        plt.figure(figsize=(10, 6))
        
        if chart_type == "bar":
            if 'company' in df.columns and 'salary' in df.columns:
                # 按公司统计平均薪资
                company_salary = df.groupby('company')['salary'].mean()
                company_salary.plot(kind='bar')
                plt.title('各公司平均薪资对比')
                plt.xlabel('公司')
                plt.ylabel('平均薪资')
                plt.xticks(rotation=45)
                
        elif chart_type == "pie":
            if 'location' in df.columns:
                # 按地点统计职位数量
                location_count = df['location'].value_counts()
                location_count.plot(kind='pie', autopct='%1.1f%%')
                plt.title('职位地点分布')
                
        plt.tight_layout()
        
        # 保存图表
        filename = f"job_market_chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        plt.savefig(filename)
        plt.close()
        
        return f"图表已保存为: {filename}"
        
    except Exception as e:
        logger.error(f"创建图表失败: {e}")
        return f"创建图表失败: {str(e)}"

# ==================== 文件操作工具 ====================

async def save_data_to_file(data: List[Dict[str, Any]], filename: str, format: str = "csv") -> str:
    """保存数据到文件"""
    try:
        logger.info(f"保存数据到文件: {filename}")
        
        if format.lower() == "csv":
            success = save_to_csv(data, filename)
            if success:
                return f"数据已保存到 {filename}"
            else:
                return "保存失败"
        elif format.lower() == "json":
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return f"数据已保存到 {filename}"
        else:
            return f"不支持的格式: {format}"
            
    except Exception as e:
        logger.error(f"保存文件失败: {e}")
        return f"保存失败: {str(e)}"

async def load_data_from_file(filename: str, format: str = "csv") -> List[Dict[str, Any]]:
    """从文件加载数据"""
    try:
        logger.info(f"从文件加载数据: {filename}")
        
        if format.lower() == "csv":
            df = load_from_csv(filename)
            if not df.empty:
                return df.to_dict('records')
            else:
                return []
        elif format.lower() == "json":
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            logger.error(f"不支持的格式: {format}")
            return []
            
    except Exception as e:
        logger.error(f"加载文件失败: {e}")
        return []

# ==================== 注册所有工具 ====================

def register_all_tools():
    """注册所有工具"""
    
    # 网络工具
    tool_registry.register("web_search", web_search, "执行网络搜索")
    tool_registry.register("scrape_webpage", scrape_webpage, "抓取网页内容")
    
    # 职位搜索工具
    tool_registry.register("search_job_postings", search_job_postings, "搜索职位信息")
    tool_registry.register("analyze_job_market", analyze_job_market, "分析就业市场")
    
    # 简历分析工具
    tool_registry.register("analyze_resume", analyze_resume, "分析简历内容")
    tool_registry.register("optimize_resume", optimize_resume, "优化简历内容")
    
    # 邮件生成工具
    tool_registry.register("generate_cover_letter", generate_cover_letter, "生成求职信")
    tool_registry.register("generate_follow_up_email", generate_follow_up_email, "生成跟进邮件")
    
    # 数据分析工具
    tool_registry.register("analyze_salary_data", analyze_salary_data, "分析薪资数据")
    tool_registry.register("create_job_market_chart", create_job_market_chart, "创建就业市场图表")
    
    # 文件操作工具
    tool_registry.register("save_data_to_file", save_data_to_file, "保存数据到文件")
    tool_registry.register("load_data_from_file", load_data_from_file, "从文件加载数据")
    
    logger.info(f"已注册 {len(tool_registry.tools)} 个工具")

# 初始化时注册所有工具
register_all_tools() 