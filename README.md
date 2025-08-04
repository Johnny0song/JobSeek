# 🤖 JobSeek Agent

一个基于AI的智能求职助手，帮助用户进行求职相关的各种任务，包括职位搜索、简历优化、面试准备等。

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![DeepSeek](https://img.shields.io/badge/DeepSeek-AI-orange.svg)](https://platform.deepseek.com/)

## ✨ 功能特性

- 🤖 **智能对话**：基于DeepSeek的智能对话系统，理解自然语言请求
- 🔍 **职位搜索**：自动搜索和推荐相关职位，支持多平台数据
- 📊 **市场分析**：分析求职市场和薪资趋势，提供数据洞察
- 📝 **简历优化**：智能简历分析和优化建议，提升求职成功率
- 📧 **邮件助手**：自动生成求职邮件和跟进邮件
- 🌐 **网络工具**：网页抓取、信息收集等实用工具
- 📈 **可视化**：数据可视化图表展示
- 💾 **对话记忆**：保存对话历史，支持上下文理解

## 🚀 快速开始

### 环境要求

- Python 3.9+
- DeepSeek API Key
- 推荐使用conda环境管理

### 1. 克隆项目

```bash
git clone https://github.com/yourusername/JobSeek.git
cd JobSeek
```

### 2. 创建conda环境

```bash
conda create -n jobseek python=3.9
conda activate jobseek
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

复制环境变量模板：
```bash
cp env.example .env
```

编辑 `.env` 文件，添加您的DeepSeek API Key：
```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DATABASE_URL=sqlite:///./jobseek.db
DEBUG=False
```

### 5. 启动应用

```bash
# 使用快速启动脚本（推荐）
python start.py

# 或者直接启动
python main.py
```

### 6. 访问Web界面

打开浏览器访问：http://localhost:8000

- 🌐 **主页面**：http://localhost:8000
- 💬 **聊天界面**：http://localhost:8000/chat
- 📊 **API文档**：http://localhost:8000/docs

## 📁 项目结构

```
JobSeek/
├── main.py                 # 主程序入口
├── start.py               # 快速启动脚本
├── requirements.txt       # Python依赖
├── env.example           # 环境变量模板
├── .gitignore           # Git忽略文件
├── README.md            # 项目说明
├── ARCHITECTURE.md      # 架构文档
├── DEBUG_GUIDE.md       # 调试指南
├── MIGRATION_GUIDE.md   # 迁移指南
├── agent/               # Agent核心模块
│   ├── __init__.py
│   ├── core.py         # Agent核心逻辑
│   ├── tools.py        # 工具集合
│   └── memory.py       # 记忆管理
├── web/                # Web界面
│   ├── __init__.py
│   ├── app.py         # FastAPI应用
│   ├── templates/     # HTML模板
│   └── static/        # 静态文件
├── database/          # 数据库模块
│   ├── __init__.py
│   ├── models.py      # 数据模型
│   └── crud.py        # 数据库操作
├── utils/             # 工具函数
│   ├── __init__.py
│   ├── config.py      # 配置管理
│   ├── deepseek_config.py # DeepSeek配置
│   └── helpers.py     # 辅助函数
├── tests/             # 测试文件
│   ├── __init__.py
│   ├── test_basic.py  # 基础测试
│   └── test_deepseek.py # DeepSeek测试
└── scripts/           # 脚本文件
    ├── quick_start.sh # 快速启动脚本
    └── setup_env.sh   # 环境设置脚本
```

## 💡 使用示例

### 基本对话
```
用户: 帮我搜索Python开发工程师的职位
Agent: 我来帮您搜索Python开发工程师的职位信息...
```

### 简历分析
```
用户: 分析我的简历并提供优化建议
Agent: 正在分析您的简历，以下是优化建议...
```

### 市场分析
```
用户: 分析当前AI行业的就业市场
Agent: 正在收集和分析AI行业就业市场数据...
```

### 面试准备
```
用户: 帮我准备字节跳动的技术面试
Agent: 好的！我将为您模拟字节跳动技术面试的完整流程...
```

## 🔧 开发指南

### 添加新工具

1. 在 `agent/tools.py` 中定义新工具函数
2. 在 `agent/core.py` 中注册工具
3. 更新工具文档和类型提示

### 自定义Agent行为

修改 `agent/core.py` 中的prompt模板和工具配置

### DeepSeek配置

系统使用DeepSeek作为AI模型，相关配置在 `utils/deepseek_config.py` 中：

- `DEEPSEEK_API_KEY`: DeepSeek API密钥
- `DEEPSEEK_MODEL`: 使用的模型名称（默认：deepseek-chat）
- `DEEPSEEK_BASE_URL`: API基础URL
- `DEEPSEEK_TEMPERATURE`: 生成温度
- `DEEPSEEK_MAX_TOKENS`: 最大token数

### 数据库操作

系统使用SQLAlchemy ORM，支持SQLite、PostgreSQL、MySQL等数据库：

```python
from database.crud import create_conversation, get_conversation_history
from database.models import get_db

# 创建对话记录
db = next(get_db())
create_conversation(db, user_id=1, session_id="session_123", 
                   message="用户消息", response="AI回复")
```

## 🧪 测试

运行测试套件：

```bash
# 基础功能测试
python test_basic.py

# DeepSeek集成测试
python test_deepseek.py

# 搜索功能测试
python test_search_fix.py
```

## 📊 API文档

启动应用后访问：http://localhost:8000/docs

主要API端点：
- `POST /api/chat` - 聊天对话
- `GET /api/conversations/{user_id}` - 获取对话历史
- `POST /api/jobs/search` - 职位搜索
- `POST /api/resume/create` - 创建简历

## 🤝 贡献

欢迎提交Issue和Pull Request！

### 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🙏 致谢

- [DeepSeek](https://platform.deepseek.com/) - 提供强大的AI模型
- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的Web框架
- [LangChain](https://www.langchain.com/) - AI应用开发框架
- [SQLAlchemy](https://www.sqlalchemy.org/) - Python ORM框架

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 [Issue](https://github.com/yourusername/JobSeek/issues)
- 发送邮件至：your-email@example.com

---

⭐ 如果这个项目对您有帮助，请给它一个星标！ 