from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.core.config import settings
from app.db.session import get_db
from app.models.user import User, UserRole, UserStatus, LoginHistory, Blacklist
from app.schemas.user import UserResponse, UserCreate
from app.services.auth import verify_token, create_user, get_password_hash
from app.api.auth import oauth2_scheme

router = APIRouter()

def get_current_admin(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    获取当前管理员用户
    """
    token_data = verify_token(token)

    if token_data.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )

    user = db.query(User).filter(User.id == token_data.user_id).first()

    if not user or user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )

    return user

@router.get("/users", response_model=List[UserResponse])
async def list_users(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    role: Optional[UserRole] = None,
    status: Optional[UserStatus] = None,
    search: Optional[str] = None
) -> Any:
    """
    获取用户列表（管理员）
    """
    query = db.query(User)

    # 应用过滤器
    if role:
        query = query.filter(User.role == role)

    if status:
        query = query.filter(User.status == status)

    if search:
        search_filter = or_(
            User.username.ilike(f"%{search}%"),
            User.email.ilike(f"%{search}%"),
            User.full_name.ilike(f"%{search}%"),
            User.student_id.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)

    users = query.order_by(User.created_at.desc())\
        .offset(skip)\
        .limit(limit)\
        .all()

    return users

@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取用户详情（管理员）
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    return user

@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user_admin(
    user_create: UserCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    创建用户（管理员）
    """
    user = create_user(db, user_create)
    return user

@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: dict,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    更新用户信息（管理员）
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    # 更新允许的字段
    allowed_fields = ["full_name", "department", "phone", "avatar_url", "role", "status"]
    update_data = {k: v for k, v in user_update.items() if k in allowed_fields}

    for field, value in update_data.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return user

@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    删除用户（管理员）
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    # 不能删除自己
    if user.id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除自己的账户"
        )

    db.delete(user)
    db.commit()

    return {"message": "用户删除成功"}

@router.put("/users/{user_id}/reset-password")
async def reset_user_password(
    user_id: int,
    new_password: str,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    重置用户密码（管理员）
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    # 验证新密码强度
    if len(new_password) < settings.PASSWORD_MIN_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"密码长度至少{settings.PASSWORD_MIN_LENGTH}位"
        )

    # 更新密码
    user.hashed_password = get_password_hash(new_password)
    user.failed_login_attempts = 0
    user.locked_until = None
    user.status = UserStatus.ACTIVE

    db.commit()

    return {"message": "密码重置成功"}

@router.get("/login-history")
async def get_all_login_history(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    user_id: Optional[int] = None,
    success: Optional[bool] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> Any:
    """
    获取所有登录历史（管理员）
    """
    query = db.query(LoginHistory)

    if user_id:
        query = query.filter(LoginHistory.user_id == user_id)

    if success is not None:
        query = query.filter(LoginHistory.success == success)

    # TODO: 添加日期过滤

    history = query.order_by(LoginHistory.login_time.desc())\
        .offset(skip)\
        .limit(limit)\
        .all()

    return history

@router.get("/blacklist")
async def get_blacklist(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取黑名单列表（管理员）
    """
    blacklist = db.query(Blacklist)\
        .order_by(Blacklist.created_at.desc())\
        .all()

    return blacklist

@router.post("/blacklist")
async def add_to_blacklist(
    ip_address: str,
    reason: Optional[str] = None,
    expires_hours: Optional[int] = 24,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    添加IP到黑名单（管理员）
    """
    from datetime import datetime, timedelta

    # 检查是否已在黑名单中
    existing = db.query(Blacklist).filter(Blacklist.ip_address == ip_address).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="IP已在黑名单中"
        )

    # 计算过期时间
    expires_at = None
    if expires_hours:
        expires_at = datetime.utcnow() + timedelta(hours=expires_hours)

    blacklist_entry = Blacklist(
        ip_address=ip_address,
        reason=reason,
        expires_at=expires_at
    )

    db.add(blacklist_entry)
    db.commit()

    return {"message": "IP已添加到黑名单"}

@router.delete("/blacklist/{ip_address}")
async def remove_from_blacklist(
    ip_address: str,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    从黑名单中移除IP（管理员）
    """
    blacklist_entry = db.query(Blacklist).filter(Blacklist.ip_address == ip_address).first()

    if not blacklist_entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="IP不在黑名单中"
        )

    db.delete(blacklist_entry)
    db.commit()

    return {"message": "IP已从黑名单中移除"}

@router.get("/stats")
async def get_system_stats(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取系统统计信息（管理员）
    """
    from sqlalchemy import func

    # 用户统计
    total_users = db.query(func.count(User.id)).scalar()
    active_users = db.query(func.count(User.id)).filter(User.status == UserStatus.ACTIVE).scalar()

    # 按角色统计
    role_stats = db.query(User.role, func.count(User.id)).group_by(User.role).all()

    # 登录统计
    total_logins = db.query(func.count(LoginHistory.id)).scalar()
    successful_logins = db.query(func.count(LoginHistory.id)).filter(LoginHistory.success == True).scalar()
    failed_logins = total_logins - successful_logins

    # 今日登录统计
    from datetime import datetime, timedelta
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_logins = db.query(func.count(LoginHistory.id))\
        .filter(LoginHistory.login_time >= today_start)\
        .scalar()

    return {
        "users": {
            "total": total_users,
            "active": active_users,
            "by_role": dict(role_stats)
        },
        "logins": {
            "total": total_logins,
            "successful": successful_logins,
            "failed": failed_logins,
            "today": today_logins
        },
        "blacklist": {
            "total": db.query(func.count(Blacklist.id)).scalar()
        }
    }