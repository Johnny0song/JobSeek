import json
import logging
import asyncio
from typing import Any, Dict, List, Optional
from datetime import datetime
import pandas as pd
import requests
from bs4 import BeautifulSoup

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_logging(level: str = "INFO") -> None:
    """设置日志配置"""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def safe_json_loads(data: str) -> Any:
    """安全的JSON解析"""
    try:
        return json.loads(data)
    except json.JSONDecodeError as e:
        logger.error(f"JSON解析错误: {e}")
        return None

def format_timestamp(timestamp: Optional[datetime] = None) -> str:
    """格式化时间戳"""
    if timestamp is None:
        timestamp = datetime.now()
    return timestamp.strftime("%Y-%m-%d %H:%M:%S")

def extract_text_from_html(html_content: str) -> str:
    """从HTML内容中提取纯文本"""
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        return soup.get_text(separator=' ', strip=True)
    except Exception as e:
        logger.error(f"HTML解析错误: {e}")
        return html_content

def clean_text(text: str) -> str:
    """清理文本内容"""
    if not text:
        return ""
    
    # 移除多余的空白字符
    text = ' '.join(text.split())
    # 移除特殊字符
    text = text.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
    return text.strip()

def chunk_text(text: str, chunk_size: int = 1000) -> List[str]:
    """将长文本分割成小块"""
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    for i in range(0, len(text), chunk_size):
        chunk = text[i:i + chunk_size]
        chunks.append(chunk)
    
    return chunks

def validate_url(url: str) -> bool:
    """验证URL格式"""
    try:
        result = requests.utils.urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False

def create_dataframe(data: List[Dict[str, Any]]) -> pd.DataFrame:
    """从字典列表创建DataFrame"""
    try:
        return pd.DataFrame(data)
    except Exception as e:
        logger.error(f"创建DataFrame失败: {e}")
        return pd.DataFrame()

def save_to_csv(data: List[Dict[str, Any]], filename: str) -> bool:
    """保存数据到CSV文件"""
    try:
        df = create_dataframe(data)
        df.to_csv(filename, index=False, encoding='utf-8')
        logger.info(f"数据已保存到 {filename}")
        return True
    except Exception as e:
        logger.error(f"保存CSV文件失败: {e}")
        return False

def load_from_csv(filename: str) -> pd.DataFrame:
    """从CSV文件加载数据"""
    try:
        return pd.read_csv(filename, encoding='utf-8')
    except Exception as e:
        logger.error(f"加载CSV文件失败: {e}")
        return pd.DataFrame()

async def async_request(url: str, method: str = "GET", **kwargs) -> Optional[requests.Response]:
    """异步HTTP请求"""
    try:
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None, 
            lambda: requests.request(method, url, **kwargs)
        )
        return response
    except Exception as e:
        logger.error(f"异步请求失败: {e}")
        return None

def extract_job_info(text: str) -> Dict[str, Any]:
    """从文本中提取职位信息"""
    job_info = {
        "title": "",
        "company": "",
        "location": "",
        "salary": "",
        "requirements": [],
        "description": ""
    }
    
    # 这里可以添加更复杂的文本解析逻辑
    # 目前只是简单的示例
    lines = text.split('\n')
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        if "职位" in line or "岗位" in line:
            job_info["title"] = line
        elif "公司" in line:
            job_info["company"] = line
        elif "地点" in line or "地址" in line:
            job_info["location"] = line
        elif "薪资" in line or "工资" in line:
            job_info["salary"] = line
    
    return job_info

def calculate_similarity(text1: str, text2: str) -> float:
    """计算两个文本的相似度（简单实现）"""
    if not text1 or not text2:
        return 0.0
    
    # 简单的词汇重叠相似度
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    if not words1 or not words2:
        return 0.0
    
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    
    return len(intersection) / len(union) if union else 0.0 