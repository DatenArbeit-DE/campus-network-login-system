# 校园网登录系统

## 项目概述
一个完整的校园网登录系统，包含用户认证、会话管理、管理员后台等功能。

## 技术选型

### 前端
- **框架**: Vue.js 3 + Vite (轻量级，响应式)
- **UI组件库**: Element Plus (中文友好，组件丰富)
- **HTTP客户端**: Axios (API请求)
- **状态管理**: Pinia (轻量级状态管理)
- **路由**: Vue Router 4
- **构建工具**: Vite (快速构建)

### 后端
- **框架**: FastAPI (高性能，异步支持)
- **数据库ORM**: SQLAlchemy 2.0 + Alembic (迁移)
- **认证**: JWT (JSON Web Tokens)
- **密码加密**: bcrypt
- **验证**: Pydantic (数据验证)
- **CORS**: fastapi.middleware.cors

### 数据库
- **主数据库**: PostgreSQL (生产环境) / SQLite (开发环境)
- **缓存**: Redis (可选，用于会话缓存)

### 部署
- **容器化**: Docker + Docker Compose
- **Web服务器**: Nginx (反向代理)
- **进程管理**: Gunicorn (FastAPI生产部署)

## 功能模块

### 用户功能
1. 用户注册/登录/登出
2. 密码重置/找回
3. 个人信息管理
4. 登录历史查看
5. 在线设备管理

### 管理员功能
1. 用户管理（增删改查）
2. 登录日志查看
3. 系统监控
4. 黑名单管理
5. 系统配置

### 安全功能
1. 密码强度验证
2. 登录失败锁定
3. 会话超时
4. 防止暴力破解
5. HTTPS支持

## 项目结构
```
campus-network-login-system/
├── frontend/                 # 前端项目
│   ├── public/
│   ├── src/
│   │   ├── assets/          # 静态资源
│   │   ├── components/      # 组件
│   │   ├── router/          # 路由配置
│   │   ├── stores/          # 状态管理
│   │   ├── views/           # 页面视图
│   │   ├── utils/           # 工具函数
│   │   └── main.js          # 入口文件
│   ├── package.json
│   └── vite.config.js
│
├── backend/                  # 后端项目
│   ├── app/
│   │   ├── api/             # API路由
│   │   ├── core/            # 核心配置
│   │   ├── db/              # 数据库模型
│   │   ├── models/          # 数据模型
│   │   ├── schemas/         # Pydantic模型
│   │   ├── services/        # 业务逻辑
│   │   └── utils/           # 工具函数
│   ├── alembic/             # 数据库迁移
│   ├── tests/               # 测试
│   ├── requirements.txt
│   └── main.py              # 入口文件
│
├── docker/                   # Docker配置
│   ├── nginx/
│   ├── postgres/
│   └── redis/
│
├── docs/                     # 文档
├── scripts/                  # 部署脚本
└── docker-compose.yml        # Docker编排
```

## 快速开始

### 开发环境
```bash
# 克隆项目
git clone <repository-url>
cd campus-network-login-system

# 启动后端
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn main:app --reload

# 启动前端
cd frontend
npm install
npm run dev
```

### Docker部署
```bash
docker-compose up -d
```

## API文档
启动后端后访问：http://localhost:8000/docs

## 许可证
MIT