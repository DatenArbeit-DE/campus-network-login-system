from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models.user import User, LoginHistory, UserDevice
from app.schemas.user import (
    UserResponse, UserUpdate, LoginHistoryResponse,
    UserDeviceResponse
)
from app.services.auth import verify_token, get_password_hash
from app.api.auth import oauth2_scheme

router = APIRouter()

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    获取当前认证用户
    """
    token_data = verify_token(token)
    user = db.query(User).filter(User.id == token_data.user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    return user

@router.get("/me", response_model=UserResponse)
async def read_current_user(
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    获取当前用户信息
    """
    return current_user

@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    更新当前用户信息
    """
    update_data = user_update.dict(exclude_unset=True)

    for field, value in update_data.items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)

    return current_user

@router.put("/me/password")
async def change_password(
    old_password: str,
    new_password: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    修改密码
    """
    from app.services.auth import verify_password

    # 验证旧密码
    if not verify_password(old_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="旧密码错误"
        )

    # 验证新密码强度
    if len(new_password) < settings.PASSWORD_MIN_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"密码长度至少{settings.PASSWORD_MIN_LENGTH}位"
        )

    if not any(c.isupper() for c in new_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="密码必须包含至少一个大写字母"
        )

    if not any(c.islower() for c in new_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="密码必须包含至少一个小写字母"
        )

    if not any(c.isdigit() for c in new_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="密码必须包含至少一个数字"
        )

    # 更新密码
    current_user.hashed_password = get_password_hash(new_password)
    db.commit()

    return {"message": "密码修改成功"}

@router.get("/me/login-history", response_model=List[LoginHistoryResponse])
async def get_login_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0
) -> Any:
    """
    获取当前用户的登录历史
    """
    history = db.query(LoginHistory)\
        .filter(LoginHistory.user_id == current_user.id)\
        .order_by(LoginHistory.login_time.desc())\
        .offset(offset)\
        .limit(limit)\
        .all()

    return history

@router.get("/me/devices", response_model=List[UserDeviceResponse])
async def get_user_devices(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取当前用户的设备列表
    """
    devices = db.query(UserDevice)\
        .filter(UserDevice.user_id == current_user.id)\
        .order_by(UserDevice.last_active.desc())\
        .all()

    return devices

@router.delete("/me/devices/{device_id}")
async def remove_device(
    device_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    移除设备
    """
    device = db.query(UserDevice)\
        .filter(
            UserDevice.id == device_id,
            UserDevice.user_id == current_user.id
        )\
        .first()

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="设备不存在"
        )

    db.delete(device)
    db.commit()

    return {"message": "设备已移除"}

@router.post("/me/devices/register")
async def register_device(
    device_id: str,
    device_name: str = None,
    device_type: str = None,
    os: str = None,
    browser: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    注册新设备
    """
    # 检查设备是否已存在
    existing_device = db.query(UserDevice)\
        .filter(
            UserDevice.user_id == current_user.id,
            UserDevice.device_id == device_id
        )\
        .first()

    if existing_device:
        # 更新最后活跃时间
        existing_device.last_active = db.func.now()
        existing_device.is_active = True
        db.commit()
        return {"message": "设备已更新"}

    # 创建新设备记录
    new_device = UserDevice(
        user_id=current_user.id,
        device_id=device_id,
        device_name=device_name,
        device_type=device_type,
        os=os,
        browser=browser
    )

    db.add(new_device)
    db.commit()

    return {"message": "设备注册成功", "device_id": new_device.id}