from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.dependencies.dependencies import (
    get_current_user,
    require_admin
)
from app.db.database import get_db
from app.models.User import UserModel
from app.schemas.User import UserResponse


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)



@router.get(
    "/me",
    response_model=UserResponse
)
def get_current_user_info(
    current_user: UserModel = Depends(get_current_user)
):
    return current_user



@router.get("/admin")
def admin_test(
    current_user: UserModel = Depends(require_admin)
):
    return {
        "message": "Chào Admin",
        "user_id": current_user.id,
        "email": current_user.email,
        "role": current_user.role
    }



@router.get(
    "",
    response_model=list[UserResponse]
)
def get_users(
    search: str | None = Query(
        default=None,
        description="Tìm theo tên hoặc email"
    ),

    is_active: bool | None = Query(
        default=None,
        description="Lọc theo trạng thái tài khoản"
    ),

    db: Session = Depends(get_db),

    current_user: UserModel = Depends(require_admin)
):
    query = db.query(UserModel)


    if search:
        search_pattern = f"%{search}%"

        query = query.filter(
            (UserModel.full_name.ilike(search_pattern))
            |
            (UserModel.email.ilike(search_pattern))
        )

    # Filter theo trạng thái
    if is_active is not None:
        query = query.filter(
            UserModel.is_active == is_active
        )

    return query.all()