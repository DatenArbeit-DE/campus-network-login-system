# 校园网登录系统 API 文档

## 概述

校园网登录系统提供完整的用户认证和管理功能。API 基于 RESTful 设计，使用 JSON 格式进行数据交换。

**基础 URL**: `http://localhost:8000/api`

**认证方式**: Bearer Token (JWT)

## 认证 API

### 用户注册

注册新用户账户。

**Endpoint**: `POST /auth/register`

**请求体**:
```json
{
  "username": "string",
  "email": "string",
  "full_name": "string",
  "student_id": "string (可选)",
  "department": "string (可选)",
  "password": "string",
  "role": "string (可选，默认: student)"
}
```

**响应**:
```json
{
  "id": 1,
  "username": "zhangsan",
  "email": "zhangsan@example.com",
  "full_name": "张三",
  "student_id": "20230001",
  "department": "计算机学院",
  "role": "student",
  "status": "active",
  "is_verified": false,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### 用户登录

用户登录获取访问令牌。

**Endpoint**: `POST /auth/login`

**请求体** (表单数据):
```
username: string
password: string
```

**响应**:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### 刷新令牌

使用刷新令牌获取新的访问令牌。

**Endpoint**: `POST /auth/refresh`

**请求体**:
```json
{
  "refresh_token": "string"
}
```

**响应**: 同登录响应

### 获取当前用户信息

获取当前认证用户的信息。

**Endpoint**: `GET /auth/me`

**Headers**:
```
Authorization: Bearer <access_token>
```

**响应**: 同注册响应

## 用户 API

### 获取当前用户信息

**Endpoint**: `GET /users/me`

**Headers**:
```
Authorization: Bearer <access_token>
```

### 更新当前用户信息

**Endpoint**: `PUT /users/me`

**Headers**:
```
Authorization: Bearer <access_token>
```

**请求体**:
```json
{
  "full_name": "string (可选)",
  "department": "string (可选)",
  "phone": "string (可选)",
  "avatar_url": "string (可选)"
}
```

### 修改密码

**Endpoint**: `PUT /users/me/password`

**Headers**:
```
Authorization: Bearer <access_token>
```

**请求体** (查询参数):
```
old_password: string
new_password: string
```

### 获取登录历史

**Endpoint**: `GET /users/me/login-history`

**查询参数**:
- `limit`: 每页数量 (默认: 50)
- `offset`: 偏移量 (默认: 0)

**响应**:
```json
[
  {
    "id": 1,
    "ip_address": "192.168.1.100",
    "user_agent": "Mozilla/5.0...",
    "login_time": "2024-01-01T10:00:00",
    "success": true,
    "failure_reason": null
  }
]
```

### 获取设备列表

**Endpoint**: `GET /users/me/devices`

### 注册设备

**Endpoint**: `POST /users/me/devices/register`

**请求体**:
```json
{
  "device_id": "string",
  "device_name": "string (可选)",
  "device_type": "string (可选)",
  "os": "string (可选)",
  "browser": "string (可选)"
}
```

### 移除设备

**Endpoint**: `DELETE /users/me/devices/{device_id}`

## 管理员 API

### 获取用户列表

**Endpoint**: `GET /admin/users`

**查询参数**:
- `skip`: 跳过数量 (默认: 0)
- `limit`: 每页数量 (默认: 100)
- `role`: 角色过滤 (student/teacher/staff/admin)
- `status`: 状态过滤 (active/inactive/suspended/locked)
- `search`: 搜索关键词

### 获取用户详情

**Endpoint**: `GET /admin/users/{user_id}`

### 创建用户

**Endpoint**: `POST /admin/users`

**请求体**: 同注册请求体

### 更新用户

**Endpoint**: `PUT /admin/users/{user_id}`

**请求体**:
```json
{
  "full_name": "string (可选)",
  "department": "string (可选)",
  "phone": "string (可选)",
  "avatar_url": "string (可选)",
  "role": "string (可选)",
  "status": "string (可选)"
}
```

### 删除用户

**Endpoint**: `DELETE /admin/users/{user_id}`

### 重置用户密码

**Endpoint**: `PUT /admin/users/{user_id}/reset-password`

**请求体** (查询参数):
```
new_password: string
```

### 获取所有登录历史

**Endpoint**: `GET /admin/login-history`

**查询参数**:
- `skip`: 跳过数量
- `limit`: 每页数量
- `user_id`: 用户ID过滤
- `success`: 成功/失败过滤
- `start_date`: 开始日期
- `end_date`: 结束日期

### 获取黑名单

**Endpoint**: `GET /admin/blacklist`

### 添加IP到黑名单

**Endpoint**: `POST /admin/blacklist`

**请求体** (查询参数):
```
ip_address: string
reason: string (可选)
expires_hours: number (可选，默认: 24)
```

### 从黑名单移除IP

**Endpoint**: `DELETE /admin/blacklist/{ip_address}`

### 获取系统统计

**Endpoint**: `GET /admin/stats`

## 错误码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 401 | 未认证 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 409 | 资源冲突 |
| 422 | 验证失败 |
| 423 | 账户已锁定 |
| 500 | 服务器内部错误 |

## 数据模型

### User 用户
```typescript
interface User {
  id: number
  username: string
  email: string
  student_id?: string
  full_name: string
  role: 'student' | 'teacher' | 'staff' | 'admin'
  status: 'active' | 'inactive' | 'suspended' | 'locked'
  department?: string
  phone?: string
  avatar_url?: string
  is_verified: boolean
  failed_login_attempts: number
  locked_until?: string
  last_login?: string
  created_at: string
  updated_at: string
}
```

### LoginHistory 登录历史
```typescript
interface LoginHistory {
  id: number
  user_id: number
  ip_address: string
  user_agent?: string
  login_time: string
  success: boolean
  failure_reason?: string
}
```

### UserDevice 用户设备
```typescript
interface UserDevice {
  id: number
  user_id: number
  device_id: string
  device_name?: string
  device_type?: string
  os?: string
  browser?: string
  last_active: string
  is_active: boolean
}
```

## 使用示例

### 使用 curl 登录
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=zhangsan&password=Password123"
```

### 使用 curl 获取用户信息
```bash
curl -X GET "http://localhost:8000/api/auth/me" \
  -H "Authorization: Bearer <access_token>"
```

### 使用 Python requests
```python
import requests

# 登录
response = requests.post(
    "http://localhost:8000/api/auth/login",
    data={"username": "zhangsan", "password": "Password123"}
)
token = response.json()["access_token"]

# 获取用户信息
headers = {"Authorization": f"Bearer {token}"}
response = requests.get("http://localhost:8000/api/auth/me", headers=headers)
user = response.json()
```