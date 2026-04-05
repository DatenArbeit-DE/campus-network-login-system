from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import (
    LoginRequest, Token, UserCreate, UserResponse,
    PasswordResetRequest, PasswordResetConfirm
)
from app.services.auth import (
    authenticate_user, create_user, create_access_token,
    create_refresh_token, verify_token, get_password_hash
)

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_create: UserCreate,
    db: Session = Depends(get_db)
) -> Any:
    """
    用户注册
    """
    user = create_user(db, user_create)
    return user

@router.post("/login", response_model=Token)
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
) -> Any:
    """
    用户登录
    """
    user = authenticate_user(db, form_data.username, form_data.password, request)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 创建token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.id, "role": user.role.value},
        expires_delta=access_token_expires
    )

    refresh_token = create_refresh_token(
        data={"sub": user.username, "user_id": user.id, "role": user.role.value}
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_token: str,
    db: Session = Depends(get_db)
) -> Any:
    """
    刷新访问令牌
    """
    try:
        token_data = verify_token(refresh_token)

        # 验证refresh token类型
        if token_data.type != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的刷新令牌"
            )

        # 检查用户是否存在
        user = db.query(User).filter(User.id == token_data.user_id).first()
        if not user or user.username != token_data.username:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户不存在"
            )

        # 创建新的access token
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        new_access_token = create_access_token(
            data={"sub": user.username, "user_id": user.id, "role": user.role.value},
            expires_delta=access_token_expires
        )

        # 创建新的refresh token
        new_refresh_token = create_refresh_token(
            data={"sub": user.username, "user_id": user.id, "role": user.role.value}
        )

        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="刷新令牌无效"
        )

@router.post("/logout")
async def logout() -> Any:
    """
    用户登出
    """
    return {"message": "登出成功"}

@router.post("/password-reset/request")
async def request_password_reset(
    reset_request: PasswordResetRequest,
    db: Session = Depends(get_db)
) -> Any:
    """
    请求密码重置（发送重置邮件）
    """
    user = db.query(User).filter(User.email == reset_request.email).first()
    if not user:
        # 出于安全考虑，不透露用户是否存在
        return {"message": "如果邮箱存在，重置链接已发送"}

    # TODO: 发送密码重置邮件
    # 生成重置token，发送邮件

    return {"message": "如果邮箱存在，重置链接已发送"}

@router.post("/password-reset/confirm")
async def confirm_password_reset(
    reset_confirm: PasswordResetConfirm,
    db: Session = Depends(get_db)
) -> Any:
    """
    确认密码重置
    """
    # TODO: 验证重置token
    # 这里简化处理，实际应该验证token的有效性

    # 查找用户（这里假设token包含用户ID）
    # 实际应该从token中解码用户信息
    user = db.query(User).filter(User.email == "example@example.com").first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="重置链接无效或已过期"
        )

    # 更新密码
    user.hashed_password = get_password_hash(reset_confirm.new_password)
    db.commit()

    return {"message": "密码重置成功"}

@router.get("/me", response_model=UserResponse)
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取当前用户信息
    """
    token_data = verify_token(token)
    user = db.query(User).filter(User.id == token_data.user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    return user