# 从OpenAI到DeepSeek迁移指南

## 概述

JobSeek Agent已从OpenAI GPT迁移到DeepSeek模型。本指南将帮助您完成迁移过程。

## 主要变更

### 1. 环境变量变更

**旧配置（OpenAI）:**
```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_TEMPERATURE=0.7
OPENAI_MAX_TOKENS=2000
```

**新配置（DeepSeek）:**
```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_TEMPERATURE=0.7
DEEPSEEK_MAX_TOKENS=2000
```

### 2. 依赖变更

**移除:**
- `langchain-openai`

**保持:**
- `openai` (用于API调用)
- `langchain-community` (用于模型集成)

### 3. 代码变更

- 新增 `utils/deepseek_config.py` 文件
- 更新 `agent/core.py` 以使用DeepSeek配置
- 更新所有配置文件以支持DeepSeek

## 迁移步骤

### 步骤1: 获取DeepSeek API密钥

1. 访问 [DeepSeek官网](https://www.deepseek.com/)
2. 注册账户并获取API密钥
3. 记录您的API密钥

### 步骤2: 更新环境变量

1. 复制环境变量示例文件：
   ```bash
   cp env.example .env
   ```

2. 编辑 `.env` 文件，添加您的DeepSeek API密钥：
   ```env
   DEEPSEEK_API_KEY=your_actual_deepseek_api_key_here
   ```

### 步骤3: 测试配置

运行测试脚本验证DeepSeek集成：
```bash
python test_deepseek.py
```

### 步骤4: 启动应用

使用新的启动脚本：
```bash
python start.py
```

## 配置选项

### DeepSeek模型选择

可用的DeepSeek模型：
- `deepseek-chat`: 通用对话模型
- `deepseek-coder`: 代码生成模型
- `deepseek-chat-instruct`: 指令跟随模型

### 自定义配置

您可以在 `.env` 文件中自定义以下参数：

```env
# 模型配置
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_TEMPERATURE=0.7
DEEPSEEK_MAX_TOKENS=2000

# API配置
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

## 故障排除

### 常见问题

1. **API密钥错误**
   - 确保API密钥正确且有效
   - 检查API密钥是否有足够的配额

2. **连接超时**
   - 检查网络连接
   - 验证API基础URL是否正确

3. **模型不可用**
   - 确认模型名称正确
   - 检查您的账户是否有权限访问该模型

### 调试模式

启用调试模式以获取详细信息：
```env
DEBUG=True
```

## 性能对比

| 特性 | OpenAI GPT | DeepSeek |
|------|------------|----------|
| 中文支持 | 良好 | 优秀 |
| 代码生成 | 优秀 | 优秀 |
| 响应速度 | 中等 | 快速 |
| 成本 | 较高 | 较低 |
| 本地部署 | 不支持 | 支持 |

## 回滚指南

如果需要回滚到OpenAI，请：

1. 恢复旧的环境变量配置
2. 重新安装 `langchain-openai`
3. 恢复 `agent/core.py` 中的OpenAI配置

## 支持

如果您在迁移过程中遇到问题，请：

1. 查看测试脚本的输出
2. 检查日志文件
3. 确认环境变量配置正确
4. 验证网络连接和API访问权限 