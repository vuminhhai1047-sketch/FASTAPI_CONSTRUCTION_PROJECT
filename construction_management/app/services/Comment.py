from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.Comment import CommentModel
from app.models.WorkItem import WorkItemModel
from app.models.SiteMember import SiteMemberModel
from app.models.User import UserModel

from app.schemas.Comment import CommentCreate


def create_comment(
    work_item_id: int,
    data: CommentCreate,
    current_user: UserModel,
    db: Session
):
    # 1. Tìm WorkItem
    work_item = (
        db.query(WorkItemModel)
        .filter(
            WorkItemModel.id == work_item_id
        )
        .first()
    )

    if work_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy hạng mục thi công"
        )

    # 2. Kiểm tra user có thuộc công trình không
    member = (
        db.query(SiteMemberModel)
        .filter(
            SiteMemberModel.site_id == work_item.site_id,
            SiteMemberModel.user_id == current_user.id
        )
        .first()
    )

    if member is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không phải thành viên của công trình"
        )

    # 3. Tạo comment
    new_comment = CommentModel(
        content=data.content,
        work_item_id=work_item_id,
        user_id=current_user.id
    )

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    return new_comment


def get_comments(
    work_item_id: int,
    current_user: UserModel,
    db: Session
):
    # 1. Tìm WorkItem
    work_item = (
        db.query(WorkItemModel)
        .filter(
            WorkItemModel.id == work_item_id
        )
        .first()
    )

    if work_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy hạng mục thi công"
        )

    # 2. Kiểm tra user có thuộc công trình không
    member = (
        db.query(SiteMemberModel)
        .filter(
            SiteMemberModel.site_id == work_item.site_id,
            SiteMemberModel.user_id == current_user.id
        )
        .first()
    )

    if member is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không phải thành viên của công trình"
        )

    # 3. Lấy comment
    comments = (
        db.query(CommentModel)
        .filter(
            CommentModel.work_item_id == work_item_id
        )
        .order_by(
            CommentModel.created_at.asc()
        )
        .all()
    )

    return comments