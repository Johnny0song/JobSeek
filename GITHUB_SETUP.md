# 🚀 GitHub 上传指南

## 准备工作

### 1. 确保敏感信息已保护

✅ 已创建 `.gitignore` 文件，保护以下敏感信息：
- `.env` 文件（包含API密钥）
- `jobseek.db` 数据库文件
- `__pycache__/` Python缓存文件
- IDE配置文件

### 2. 检查文件状态

```bash
git status
```

确保以下文件**没有被**添加到Git中：
- ❌ `.env`
- ❌ `jobseek.db`
- ❌ `__pycache__/`

## 上传到GitHub

### 1. 在GitHub上创建新仓库

1. 访问 [GitHub](https://github.com)
2. 点击右上角的 "+" 号，选择 "New repository"
3. 填写仓库信息：
   - **Repository name**: `JobSeek` (或您喜欢的名称)
   - **Description**: `AI-powered job search assistant with intelligent conversation and career guidance`
   - **Visibility**: 选择 Public 或 Private
   - **不要**勾选 "Add a README file" (我们已经有了)
   - **不要**勾选 "Add .gitignore" (我们已经有了)
   - **不要**勾选 "Choose a license" (我们已经有了)

### 2. 连接本地仓库到GitHub

创建仓库后，GitHub会显示连接命令。使用以下命令：

```bash
# 添加远程仓库（替换 YOUR_USERNAME 为您的GitHub用户名）
git remote add origin https://github.com/YOUR_USERNAME/JobSeek.git

# 或者使用SSH（如果您配置了SSH密钥）
git remote add origin git@github.com:YOUR_USERNAME/JobSeek.git
```

### 3. 推送代码到GitHub

```bash
# 推送主分支
git branch -M main
git push -u origin main
```

### 4. 验证上传

访问您的GitHub仓库页面，确认所有文件都已上传：
- ✅ README.md
- ✅ requirements.txt
- ✅ 所有源代码文件
- ❌ .env (应该不存在)
- ❌ jobseek.db (应该不存在)

## 后续维护

### 更新代码

```bash
# 修改代码后
git add .
git commit -m "描述您的更改"
git push
```

### 添加新功能

```bash
# 创建新分支
git checkout -b feature/new-feature

# 开发完成后
git add .
git commit -m "Add new feature"
git push origin feature/new-feature

# 在GitHub上创建Pull Request
```

## 重要提醒

### 🔒 安全注意事项

1. **永远不要**提交 `.env` 文件
2. **永远不要**提交包含API密钥的文件
3. **永远不要**提交数据库文件
4. 定期检查 `.gitignore` 文件是否完整

### 📝 文档更新

上传后记得：
1. 更新README.md中的GitHub链接
2. 更新联系方式
3. 添加项目截图（可选）
4. 设置项目描述和标签

### 🌟 项目展示

上传后可以：
1. 添加项目截图到README.md
2. 设置项目主页
3. 添加项目标签
4. 创建Release版本

## 常见问题

### Q: 如果意外提交了敏感文件怎么办？

```bash
# 从Git历史中删除文件
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch .env" \
  --prune-empty --tag-name-filter cat -- --all

# 强制推送
git push origin --force --all
```

### Q: 如何添加项目截图？

1. 在项目根目录创建 `docs/` 文件夹
2. 添加截图文件
3. 在README.md中引用截图

### Q: 如何设置GitHub Pages？

1. 在仓库设置中启用GitHub Pages
2. 选择分支（通常是main）
3. 设置自定义域名（可选）

---

🎉 **恭喜！您的JobSeek项目已经准备好上传到GitHub了！** 