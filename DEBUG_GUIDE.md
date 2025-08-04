# JobSeek Agent 调试学习指南

## 🎯 **学习目标**
通过实际调试和代码阅读，深入理解JobSeek Agent的架构和工作原理。

## 📋 **学习路径**

### **阶段一：体验系统功能 (30分钟)**

#### 1.1 启动项目
```bash
# 激活环境
source $(conda info --base)/etc/profile.d/conda.sh
conda activate jobseek

# 启动项目
python start.py
```

#### 1.2 功能体验
1. **访问主页**: http://localhost:8000
2. **聊天功能**: http://localhost:8000/chat
   - 尝试输入："帮我搜索Python开发工程师的职位"
   - 观察AI的回复和工具调用
3. **职位搜索**: http://localhost:8000/jobs
   - 搜索"Python"相关职位
   - 观察搜索结果
4. **API文档**: http://localhost:8000/docs
   - 查看自动生成的API文档

#### 1.3 调试要点
- 观察浏览器开发者工具的网络请求
- 查看控制台日志输出
- 注意AI Agent的回复逻辑

### **阶段二：理解项目入口 (20分钟)**

#### 2.1 阅读 `main.py`
```python
# 重点关注：
1. 项目架构说明注释
2. 环境变量加载逻辑
3. 数据库和Agent初始化
4. Web服务器启动配置
```

#### 2.2 调试练习
在 `main.py` 中添加调试日志：
```python
def main():
    print("🔍 调试: 开始启动JobSeek Agent")
    # ... 现有代码 ...
    print("🔍 调试: 检查配置完成")
    # ... 现有代码 ...
```

#### 2.3 关键概念
- **模块导入路径**: 理解 `sys.path.insert(0, str(project_root))`
- **环境配置**: 理解 `.env` 文件的作用
- **启动流程**: 理解初始化顺序

### **阶段三：探索Web应用架构 (30分钟)**

#### 3.1 阅读 `web/app.py`
```python
# 重点关注：
1. FastAPI应用初始化
2. 数据模型定义 (Pydantic)
3. 页面路由设计
4. API端点实现
5. WebSocket实时通信
```

#### 3.2 调试练习
在聊天API中添加调试信息：
```python
@app.post("/api/chat")
async def chat_endpoint(chat_request: ChatMessage, db: Session = Depends(get_db)):
    print(f"🔍 调试: 收到聊天请求: {chat_request.message}")
    # ... 现有代码 ...
    print(f"🔍 调试: 返回响应: {result}")
    return result
```

#### 3.3 测试API
```bash
# 测试聊天API
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "你好", "session_id": "test123"}'

# 测试职位搜索API
curl -X POST "http://localhost:8000/api/jobs/search" \
  -H "Content-Type: application/json" \
  -d '{"keyword": "Python", "limit": 5}'
```

### **阶段四：深入AI Agent核心 (40分钟)**

#### 4.1 阅读 `agent/core.py`
```python
# 重点关注：
1. JobSeekAgent类的初始化
2. 提示模板设计
3. 工具系统集成
4. 消息处理流程
5. 会话记忆管理
```

#### 4.2 调试练习
在Agent处理消息时添加详细日志：
```python
async def process_message(self, message: str, session_id: str, user_id: int = 1):
    print(f"🔍 调试: Agent开始处理消息: {message}")
    print(f"🔍 调试: 会话ID: {session_id}")
    # ... 现有代码 ...
    print(f"🔍 调试: Agent回复: {response}")
```

#### 4.3 理解关键概念
- **LangChain Agent**: 理解AI Agent的工作原理
- **工具注册**: 理解工具如何被Agent调用
- **会话记忆**: 理解上下文管理机制

### **阶段五：探索工具系统 (30分钟)**

#### 5.1 阅读 `agent/tools.py`
```python
# 重点关注：
1. ToolRegistry工具注册机制
2. 各种工具的实现
3. 工具与Agent的集成
4. 异步工具调用
```

#### 5.2 调试练习
在职位搜索工具中添加日志：
```python
async def search_job_postings(keyword: str, location: str = "", company: str = "", limit: int = 10):
    print(f"🔍 调试: 搜索职位 - 关键词: {keyword}, 地点: {location}")
    # ... 现有代码 ...
    print(f"🔍 调试: 找到 {len(filtered_jobs)} 个职位")
```

#### 5.3 测试工具
通过聊天界面测试不同工具：
- "搜索Python职位" → 测试职位搜索工具
- "分析我的简历" → 测试简历分析工具
- "生成求职信" → 测试邮件生成工具

### **阶段六：理解数据库架构 (25分钟)**

#### 6.1 阅读 `database/models.py`
```python
# 重点关注：
1. 数据模型设计
2. 表结构定义
3. 字段类型和约束
4. 数据库配置
```

#### 6.2 阅读 `database/crud.py`
```python
# 重点关注：
1. 数据库操作函数
2. 查询优化
3. 事务处理
4. 错误处理
```

#### 6.3 调试练习
查看数据库内容：
```bash
# 使用SQLite命令行工具
sqlite3 jobseek.db

# 查看表结构
.schema

# 查看职位数据
SELECT * FROM job_postings LIMIT 5;

# 查看对话记录
SELECT * FROM conversations LIMIT 5;
```

### **阶段七：前端交互调试 (20分钟)**

#### 7.1 阅读前端代码
- `web/templates/chat.html` - 聊天页面
- `web/static/js/main.js` - 主要JavaScript逻辑

#### 7.2 调试练习
在浏览器开发者工具中：
1. **Console面板**: 查看JavaScript日志
2. **Network面板**: 观察API请求
3. **Elements面板**: 查看DOM结构

#### 7.3 前端调试技巧
```javascript
// 在main.js中添加调试日志
console.log('🔍 调试: 页面加载完成');
console.log('🔍 调试: 发送消息:', message);
```

## 🔧 **调试工具和技巧**

### **1. 日志调试**
```python
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.debug("调试信息")
```

### **2. 断点调试**
```python
import pdb; pdb.set_trace()  # 设置断点
```

### **3. 浏览器调试**
- F12 打开开发者工具
- Console 查看日志
- Network 监控请求
- Sources 调试JavaScript

### **4. 数据库调试**
```bash
# 实时查看数据库
sqlite3 jobseek.db "SELECT * FROM job_postings;"
```

## 🎯 **重点调试场景**

### **场景1：用户发送聊天消息**
1. 前端JavaScript发送请求
2. FastAPI接收请求
3. Agent处理消息
4. 工具执行任务
5. 返回结果给前端

### **场景2：职位搜索流程**
1. 用户输入搜索条件
2. 调用职位搜索工具
3. 查询数据库
4. 返回搜索结果
5. 前端展示结果

### **场景3：AI工具调用**
1. Agent理解用户意图
2. 选择合适的工具
3. 执行工具函数
4. 处理工具结果
5. 生成回复

## 📝 **学习记录模板**

```markdown
# 学习记录

## 日期: _____

### 今天学习的内容
- [ ] 项目启动和基本功能体验
- [ ] 理解项目入口和配置
- [ ] 探索Web应用架构
- [ ] 深入AI Agent核心
- [ ] 了解工具系统
- [ ] 理解数据库架构
- [ ] 前端交互调试

### 遇到的问题
1. 问题1: _____
   - 解决方案: _____
2. 问题2: _____
   - 解决方案: _____

### 学到的知识点
1. _____
2. _____
3. _____

### 下一步计划
- [ ] _____
- [ ] _____
```

## 🚀 **进阶调试建议**

### **1. 添加更多调试信息**
在关键函数中添加详细的日志输出，帮助理解执行流程。

### **2. 修改配置进行测试**
尝试修改不同的配置参数，观察系统行为变化。

### **3. 扩展功能**
尝试添加新的工具或功能，理解扩展机制。

### **4. 性能分析**
使用性能分析工具，了解系统瓶颈。

---

按照这个指南，您可以循序渐进地理解整个项目，同时通过实际调试加深对代码的理解。建议每天花1-2小时，按照阶段逐步学习。 