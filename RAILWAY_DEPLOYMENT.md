# Railway 部署指南

## 简介

Railway 是一个现代化的 PaaS 平台，提供简洁的部署体验，支持 GitHub 直接部署。

## 部署步骤

### 1. 准备代码

确保以下文件存在：
- `requirements.txt` - 根目录依赖
- `webapp/requirements.txt` - Web应用依赖
- `railway.json` - Railway配置文件
- `.nixpacks.json` - Nixpacks构建配置（可选）

### 2. 推送到 GitHub

```bash
# 初始化git仓库（如果还没有）
git init

# 添加所有文件
git add .

# 提交
git commit -m "Add Railway deployment configuration"

# 添加远程仓库
git remote add origin https://github.com/你的用户名/emotion-recognition.git

# 推送
git push -u origin main
```

### 3. 在 Railway 上创建项目

1. 访问 [Railway](https://railway.app)
2. 使用 GitHub 账号登录
3. 点击 "New Project"
4. 选择 "Deploy from GitHub repo"
5. 选择你的仓库：`emotion-recognition`
6. Railway 会自动检测 Python 项目

### 4. 配置环境变量

在 Railway 项目设置中，添加以下环境变量：

```
FLASK_ENV = production
JWT_SECRET_KEY = 你的随机密钥（重要！）
```

### 5. 配置启动命令

Railway 会自动使用 `python app.py` 启动，但如果需要自定义：

1. 在项目设置中找到 "Start Command"
2. 设置为：`cd webapp/backend && python app.py`

### 6. 部署

Railway 会自动：
1. 检测 Python 环境
2. 安装依赖（从两个 requirements.txt）
3. 启动应用

## 重要注意事项

### 1. 资源限制

Railway 免费版有限制：
- 500小时/月
- 1GB 内存
- 共享 CPU

**注意**：TensorFlow 模型可能需要较多内存，确保在 Railway 控制台监控内存使用。

### 2. 临时存储

Railway 的文件系统是临时的，录音文件不会持久保存。如果需要：
- 使用对象存储（如 AWS S3、阿里云 OSS）
- 或者忽略这个问题（因为历史记录会保存在数据库）

### 3. 端口配置

Railway 会自动设置 `PORT` 环境变量。应用会监听这个端口。

### 4. 冷启动时间

TensorFlow 模型加载较慢，首次部署可能需要 2-3 分钟才能完全启动。

## 自定义域名（可选）

Railway 支持自定义域名：
1. 在项目设置中选择 "Domains"
2. 添加你的域名
3. 配置 DNS 记录指向 Railway 提供的地址

## 监控和日志

- 在 Railway 控制台查看实时日志
- 监控 CPU 和内存使用
- 设置警报通知

## 故障排除

### 1. 部署失败

检查日志，常见问题：
- 依赖安装失败
- 端口配置错误
- 内存不足

### 2. 应用启动失败

```bash
# 查看日志
railway logs
```

### 3. 内存不足

Railway 免费版内存有限，可以尝试：
- 使用更轻量的模型
- 减少并发请求
- 升级到付费版

## 更新部署

推送新代码到 GitHub，Railway 会自动重新部署。

```bash
git add .
git commit -m "Update code"
git push
```

## 相关链接

- [Railway 官方文档](https://docs.railway.app)
- [Railway Python 部署](https://docs.railway.app/deploy/python)
- [Railway Pricing](https://railway.app/pricing)
