from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.User import UserModel
from app.schemas.Comment import CommentCreate, CommentResponse
from app.services.Comment import create_comment, get_comments
from app.dependencies.dependencies import get_current_user


router = APIRouter(
    prefix="/work-items",
    tags=["Comments"]
)


@router.post(
    "/{work_item_id}/comments",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_comment_api(
    work_item_id: int,
    data: CommentCreate,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_comment(
        work_item_id=work_item_id,
        data=data,
        current_user=current_user,
        db=db
    )


@router.get(
    "/{work_item_id}/comments",
    response_model=list[CommentResponse],
    status_code=status.HTTP_200_OK
)
def get_comments_api(
    work_item_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_comments(
        work_item_id=work_item_id,
        current_user=current_user,
        db=db
    )