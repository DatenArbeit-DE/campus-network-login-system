# 开发指南

## 环境要求

### 后端
- Python 3.11+
- PostgreSQL 15+ (或 SQLite 用于开发)
- Redis 7+ (可选)

### 前端
- Node.js 18+
- npm 或 yarn

### 工具
- Git
- Docker 和 Docker Compose (可选)

## 开发环境设置

### 1. 克隆项目
```bash
git clone <repository-url>
cd campus-network-login-system
```

### 2. 后端开发环境

#### 创建虚拟环境
```bash
cd backend
python -m venv venv

# Linux/Mac
source venv/bin/activate

# Windows
venv\Scripts\activate
```

#### 安装依赖
```bash
pip install -r requirements.txt
```

#### 环境变量配置
创建 `.env` 文件：
```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库连接等
```

#### 运行开发服务器
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 前端开发环境

#### 安装依赖
```bash
cd frontend
npm install
```

#### 运行开发服务器
```bash
npm run dev
```

## 数据库迁移

### 使用 Alembic

#### 创建迁移
```bash
cd backend
alembic revision --autogenerate -m "描述变更"
```

#### 应用迁移
```bash
alembic upgrade head
```

#### 回滚迁移
```bash
alembic downgrade -1
```

### 手动创建数据库表
```python
# 在 Python shell 中
from app.db.session import engine
from app.db.base import Base
Base.metadata.create_all(bind=engine)
```

## 测试

### 后端测试
```bash
cd backend
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_auth.py

# 运行测试并生成覆盖率报告
pytest --cov=app --cov-report=html
```

### 前端测试
```bash
cd frontend
# 运行单元测试
npm test

# 运行端到端测试
npm run test:e2e
```

## 代码规范

### 后端代码规范
- 使用 Black 进行代码格式化
- 使用 isort 进行导入排序
- 使用 flake8 进行代码检查
- 使用 mypy 进行类型检查

#### 格式化代码
```bash
black .
isort .
flake8 .
mypy .
```

### 前端代码规范
- 使用 ESLint 进行代码检查
- 使用 Prettier 进行代码格式化

#### 格式化代码
```bash
npm run lint
npm run format
```

## API 文档

### 自动生成文档
启动后端服务后，访问以下地址：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 更新文档
API 文档基于代码注释自动生成，更新路由和模型时文档会自动更新。

## Docker 开发

### 使用 Docker Compose
```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down

# 重建镜像
docker-compose build --no-cache
```

### 开发模式
使用 `docker-compose.override.yml` 进行开发配置：
```yaml
version: '3.8'

services:
  backend:
    volumes:
      - ./backend:/app
    environment:
      DEBUG: "true"
    command: uvicorn main:app --reload --host 0.0.0.0 --port 8000

  frontend:
    volumes:
      - ./frontend:/app
      - /app/node_modules
    environment:
      NODE_ENV: development
    command: npm run dev
```

## 调试

### 后端调试
#### 使用 pdb
```python
import pdb; pdb.set_trace()
```

#### 使用 VS Code 调试配置
```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: FastAPI",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": ["main:app", "--reload"],
      "jinja": true,
      "justMyCode": true
    }
  ]
}
```

### 前端调试
#### 浏览器开发者工具
- 使用 Vue Devtools 扩展
- 查看网络请求
- 检查 Vue 组件状态

#### VS Code 调试配置
```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "type": "chrome",
      "request": "launch",
      "name": "vuejs: chrome",
      "url": "http://localhost:5173",
      "webRoot": "${workspaceFolder}/frontend/src",
      "breakOnLoad": true,
      "sourceMapPathOverrides": {
        "webpack:///src/*": "${webRoot}/*"
      }
    }
  ]
}
```

## 部署准备

### 1. 生产环境配置
```bash
# 生成密钥
openssl rand -hex 32

# 更新 .env.production
SECRET_KEY=<生成的密钥>
DEBUG=false
DATABASE_URL=postgresql://user:password@host:port/database
```

### 2. 构建前端
```bash
cd frontend
npm run build
```

### 3. 构建 Docker 镜像
```bash
docker-compose -f docker-compose.prod.yml build
```

### 4. 启动生产环境
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## 常见问题

### 1. 数据库连接失败
- 检查数据库服务是否运行
- 检查连接字符串是否正确
- 检查防火墙设置

### 2. 前端无法连接后端
- 检查 CORS 配置
- 检查代理配置
- 检查网络连接

### 3. 迁移失败
- 检查数据库版本
- 检查迁移文件是否正确
- 尝试手动执行 SQL

### 4. 依赖安装失败
- 检查 Python/Node.js 版本
- 清理缓存后重试
- 使用镜像源

## 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

## 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。