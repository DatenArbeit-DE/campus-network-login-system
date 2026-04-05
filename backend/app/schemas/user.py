from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    STUDENT = "student"
    TEACHER = "teacher"
    STAFF = "staff"
    ADMIN = "admin"

class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    LOCKED = "locked"

# 基础模型
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱")
    full_name: str = Field(..., min_length=2, max_length=100, description="姓名")
    student_id: Optional[str] = Field(None, max_length=20, description="学号/工号")
    department: Optional[str] = Field(None, max_length=100, description="院系/部门")
    phone: Optional[str] = Field(None, max_length=20, description="手机号")

# 创建用户
class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100, description="密码")
    role: UserRole = Field(default=UserRole.STUDENT, description="角色")

    @validator('password')
    def validate_password(cls, v):
        # 密码强度验证
        if not any(c.isupper() for c in v):
            raise ValueError('密码必须包含至少一个大写字母')
        if not any(c.islower() for c in v):
            raise ValueError('密码必须包含至少一个小写字母')
        if not any(c.isdigit() for c in v):
            raise ValueError('密码必须包含至少一个数字')
        return v

# 更新用户
class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    department: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    avatar_url: Optional[str] = Field(None, max_length=255)

# 用户响应
class UserResponse(UserBase):
    id: int
    role: UserRole
    status: UserStatus
    is_verified: bool
    avatar_url: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# 登录
class LoginRequest(BaseModel):
    username: str = Field(..., description="用户名或邮箱")
    password: str = Field(..., description="密码")

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class TokenData(BaseModel):
    username: Optional[str] = None
    user_id: Optional[int] = None
    role: Optional[UserRole] = None

# 密码重置
class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str

    @validator('new_password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('密码长度至少8位')
        if not any(c.isupper() for c in v):
            raise ValueError('密码必须包含至少一个大写字母')
        if not any(c.islower() for c in v):
            raise ValueError('密码必须包含至少一个小写字母')
        if not any(c.isdigit() for c in v):
            raise ValueError('密码必须包含至少一个数字')
        return v

# 登录历史
class LoginHistoryResponse(BaseModel):
    id: int
    ip_address: str
    user_agent: Optional[str]
    login_time: datetime
    success: bool
    failure_reason: Optional[str]

    class Config:
        from_attributes = True

# 设备信息
class UserDeviceResponse(BaseModel):
    id: int
    device_id: str
    device_name: Optional[str]
    device_type: Optional[str]
    os: Optional[str]
    browser: Optional[str]
    last_active: datetime
    is_active: bool

    class Config:
        from_attributes = True