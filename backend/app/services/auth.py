from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Request

from app.core.config import settings
from app.models.user import User, UserStatus, LoginHistory
from app.schemas.user import TokenData, UserCreate

# 密码加密上下文
# 使用pbkdf2_sha256作为备用方案
pwd_context = CryptContext(schemes=["pbkdf2_sha256", "bcrypt"], deprecated="auto")

# JWT工具函数
def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: Dict[str, Any]) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> TokenData:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭证",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        role: str = payload.get("role")

        if username is None or user_id is None:
            raise credentials_exception

        return TokenData(username=username, user_id=user_id, role=role)
    except JWTError:
        raise credentials_exception

# 密码工具函数
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

# 用户认证
def authenticate_user(db: Session, username: str, password: str, request: Request) -> Optional[User]:
    # 检查IP是否在黑名单中
    ip_address = request.client.host if request.client else "unknown"

    # 查找用户（支持用户名或邮箱登录）
    user = db.query(User).filter(
        (User.username == username) | (User.email == username)
    ).first()

    if not user:
        # 记录失败的登录尝试
        record_login_attempt(db, None, ip_address, request.headers.get("user-agent"), False, "用户不存在")
        return None

    # 检查用户状态
    if user.status == UserStatus.LOCKED:
        if user.locked_until and user.locked_until > datetime.utcnow():
            record_login_attempt(db, user.id, ip_address, request.headers.get("user-agent"), False, "账户已锁定")
            raise HTTPException(
                status_code=status.HTTP_423_LOCKED,
                detail=f"账户已锁定，解锁时间：{user.locked_until}"
            )
        else:
            # 锁定时间已过，重置状态
            user.status = UserStatus.ACTIVE
            user.failed_login_attempts = 0
            user.locked_until = None

    if user.status != UserStatus.ACTIVE:
        record_login_attempt(db, user.id, ip_address, request.headers.get("user-agent"), False, f"账户状态：{user.status}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"账户状态异常：{user.status}"
        )

    # 验证密码
    if not verify_password(password, user.hashed_password):
        # 增加失败尝试次数
        user.failed_login_attempts += 1

        # 检查是否达到最大尝试次数
        if user.failed_login_attempts >= settings.MAX_LOGIN_ATTEMPTS:
            user.status = UserStatus.LOCKED
            user.locked_until = datetime.utcnow() + timedelta(minutes=settings.LOCKOUT_MINUTES)

        db.commit()

        # 记录失败的登录尝试
        record_login_attempt(db, user.id, ip_address, request.headers.get("user-agent"), False, "密码错误")

        remaining_attempts = settings.MAX_LOGIN_ATTEMPTS - user.failed_login_attempts
        if remaining_attempts > 0:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"密码错误，剩余尝试次数：{remaining_attempts}"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_423_LOCKED,
                detail=f"账户已锁定，{settings.LOCKOUT_MINUTES}分钟后自动解锁"
            )

    # 登录成功，重置失败计数
    user.failed_login_attempts = 0
    user.last_login = datetime.utcnow()
    db.commit()

    # 记录成功的登录
    record_login_attempt(db, user.id, ip_address, request.headers.get("user-agent"), True, None)

    return user

def record_login_attempt(db: Session, user_id: Optional[int], ip_address: str,
                        user_agent: Optional[str], success: bool, failure_reason: Optional[str]):
    """记录登录尝试"""
    login_history = LoginHistory(
        user_id=user_id if user_id else 0,
        ip_address=ip_address,
        user_agent=user_agent,
        success=success,
        failure_reason=failure_reason
    )
    db.add(login_history)
    db.commit()

def create_user(db: Session, user_create: UserCreate) -> User:
    """创建新用户"""
    # 检查用户名是否已存在
    if db.query(User).filter(User.username == user_create.username).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    # 检查邮箱是否已存在
    if db.query(User).filter(User.email == user_create.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已存在"
        )

    # 检查学号是否已存在（如果提供）
    if user_create.student_id and db.query(User).filter(User.student_id == user_create.student_id).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="学号/工号已存在"
        )

    # 创建用户
    hashed_password = get_password_hash(user_create.password)
    db_user = User(
        username=user_create.username,
        email=user_create.email,
        full_name=user_create.full_name,
        student_id=user_create.student_id,
        department=user_create.department,
        hashed_password=hashed_password,
        role=user_create.role
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user