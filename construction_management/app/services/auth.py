from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, ForbiddenException , UnauthorizedException
from app.models.User import UserModel
from app.schemas.auth import LoginRequest, RegisterRequest
from app.utils.security import create_access_token, hash_password, verify_password


def register_user(data: RegisterRequest, db: Session):
    existing_user = (
        db.query(UserModel)
        .filter(UserModel.email == data.email)
        .first()
    )

    if existing_user:
        raise ConflictException(message="Email đã được sử dụng")

    new_user = UserModel(
        email=data.email,
        password_hash=hash_password(data.password),
        full_name=data.full_name,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def login_user(data: LoginRequest, db: Session):
    user = (
        db.query(UserModel)
        .filter(UserModel.email == data.email)
        .first()
    )

    if not user or not verify_password(
        data.password,
        user.password_hash
    ):
        raise UnauthorizedException(
            message="Email hoặc mật khẩu không chính xác"
        )

    if not user.is_active:
        raise ForbiddenException(
            message="Tài khoản đã bị khóa"
        )

    access_token = create_access_token(
        data={
            "sub": user.email,
            "user_id": user.id,
            "role": user.role,
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }