from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.WorkItem import WorkItemModel
from app.models.ConstructionSite import ConstructionSiteModel
from app.models.SiteMember import SiteMemberModel
from app.models.User import UserModel
from app.models.ActivityLog import ActivityLogModel
from app.models.Comment import CommentModel

from app.schemas.WorkItem import WorkItemCreate , WorkItemUpdate


def create_work_item(
    site_id: int,
    data: WorkItemCreate,
    current_user: UserModel,
    db: Session
):
    # 1. Kiểm tra công trình có tồn tại không
    site = (
        db.query(ConstructionSiteModel)
        .filter(
            ConstructionSiteModel.id == site_id
        )
        .first()
    )

    if site is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy công trình"
        )

    # 2. Kiểm tra người đăng nhập có phải member không
    member = (
        db.query(SiteMemberModel)
        .filter(
            SiteMemberModel.site_id == site_id,
            SiteMemberModel.user_id == current_user.id
        )
        .first()
    )

    if member is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không phải thành viên của công trình"
        )

    # 3. Nếu có assignee_id thì kiểm tra user đó tồn tại
    if data.assignee_id is not None:

        assignee = (
            db.query(UserModel)
            .filter(
                UserModel.id == data.assignee_id
            )
            .first()
        )

        if assignee is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Người được giao không tồn tại"
            )

        assignee_member = (
            db.query(SiteMemberModel)
            .filter(
                SiteMemberModel.site_id == site_id,
                SiteMemberModel.user_id == data.assignee_id
            )
            .first()
        )

        if assignee_member is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Không thể giao việc cho user ngoài công trình"
            )

    # 4. Tạo work item
    new_work_item = WorkItemModel(
        title=data.title,
        description=data.description,
        assignee_id=data.assignee_id,
        status=data.status,
        priority=data.priority,
        due_date=data.due_date,
        site_id=site_id
    )

    db.add(new_work_item)

    # flush để lấy ID của work item
    db.flush()

    # Activity Log
    log = ActivityLogModel(
        user_id=current_user.id,
        site_id=site_id,
        action="CREATE_WORK_ITEM",
        description=(
            f"Tạo work item ID {new_work_item.id}: "
            f"{new_work_item.title}"
        )
    )

    db.add(log)

    db.commit()

    db.refresh(new_work_item)

    return new_work_item





def get_work_items(
    site_id: int,
    work_status: str | None,
    priority: str | None,
    assignee_id: int | None,
    search: str | None,
    limit: int,
    offset: int,
    sort_by: str,
    current_user: UserModel,
    db: Session
):
    # kiểm tra user thuộc công trình
    member = (
        db.query(SiteMemberModel)
        .filter(
            SiteMemberModel.site_id == site_id,
            SiteMemberModel.user_id == current_user.id
        )
        .first()
    )

    if member is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không phải thành viên của công trình"
        )

    query = (
        db.query(WorkItemModel)
        .filter(
            WorkItemModel.site_id == site_id
        )
    )

    # Filter status
    if work_status is not None:
        query = query.filter(
            WorkItemModel.status == work_status
        )

    # Filter priority
    if priority is not None:
        query = query.filter(
            WorkItemModel.priority == priority
        )

    # Filter assignee
    if assignee_id is not None:
        query = query.filter(
            WorkItemModel.assignee_id == assignee_id
        )

    # Search title
    if search:
        query = query.filter(
            WorkItemModel.title.ilike(f"%{search}%")
        )

    # Sort
    if sort_by == "due_date":
        query = query.order_by(
            WorkItemModel.due_date.asc()
        )
    else:
        query = query.order_by(
            WorkItemModel.created_at.desc()
        )

    # Pagination
    query = query.offset(offset).limit(limit)

    return query.all()




def get_work_item(
    work_item_id: int,
    current_user: UserModel,
    db: Session
):
    # 1. Tìm work item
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

    # 2. Kiểm tra user có thuộc công trình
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

    # 3. Trả work item
    return work_item




def update_work_item(
    work_item_id: int,
    data: WorkItemUpdate,
    current_user: UserModel,
    db: Session
):
    # 1. Tìm work item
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

    # 2. Tìm công trình
    site = (
        db.query(ConstructionSiteModel)
        .filter(
            ConstructionSiteModel.id == work_item.site_id
        )
        .first()
    )

    if site is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy công trình"
        )

    # 3. Kiểm tra quyền
    is_owner = site.owner_id == current_user.id

    is_assignee = (
        work_item.assignee_id == current_user.id
    )

    if not is_owner and not is_assignee:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền sửa hạng mục này"
        )


    # 4. Lấy các field người dùng thực sự gửi lên
    update_data = data.model_dump(
        exclude_unset=True
    )

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Không có dữ liệu để cập nhật"
        )

    # ==================================================
    # ASSIGNEE CHỈ ĐƯỢC CẬP NHẬT STATUS
    # ==================================================

    if is_assignee and not is_owner:

        allowed_fields = {"status"}

        invalid_fields = set(
            update_data.keys()
        ) - allowed_fields

        if invalid_fields:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    "Người được giao chỉ được phép "
                    "cập nhật trạng thái công việc"
                )
            )

    # ==================================================
    # OWNER ĐƯỢC PHÉP SỬA TẤT CẢ
    # ==================================================

    if is_owner:

        # Nếu thay đổi assignee
        if "assignee_id" in update_data:

            assignee_id = update_data["assignee_id"]

            # Nếu assignee_id khác None
            if assignee_id is not None:

                # Kiểm tra user tồn tại
                assignee = (
                    db.query(UserModel)
                    .filter(
                        UserModel.id == assignee_id
                    )
                    .first()
                )

                if assignee is None:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Người được giao không tồn tại"
                    )

                # Kiểm tra user có thuộc công trình
                assignee_member = (
                    db.query(SiteMemberModel)
                    .filter(
                        SiteMemberModel.site_id == work_item.site_id,
                        SiteMemberModel.user_id == assignee_id
                    )
                    .first()
                )

                if assignee_member is None:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=(
                            "Không thể giao việc cho "
                            "user ngoài công trình"
                        )
                    )

    # 5. Cập nhật dữ liệu
    for field, value in update_data.items():
        setattr(work_item, field, value)

    # 6. Activity Log
    log = ActivityLogModel(
        user_id=current_user.id,
        site_id=site.id,
        action="UPDATE_WORK_ITEM",
        description=(
            f"Cập nhật work item ID {work_item.id}: "
            f"{work_item.title}"
        )
    )

    db.add(log)

    # 7. Lưu database
    db.commit()

    db.refresh(work_item)

    return work_item




def delete_work_item(
    work_item_id: int,
    current_user: UserModel,
    db: Session
):
    work_item = (
        db.query(WorkItemModel)
        .filter(WorkItemModel.id == work_item_id)
        .first()
    )

    if work_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy hạng mục thi công"
        )

    site = (
        db.query(ConstructionSiteModel)
        .filter(
            ConstructionSiteModel.id == work_item.site_id
        )
        .first()
    )

    if site is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy công trình"
        )

    if site.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chỉ OWNER mới được xóa hạng mục thi công"
        )
    
    # Lưu thông tin trước khi xóa
    work_item_title = work_item.title
    site_id = work_item.site_id

    # Xóa các comment thuộc work item
    db.query(CommentModel).filter(
        CommentModel.work_item_id == work_item_id
    ).delete(
        synchronize_session=False
    )

    # Xóa work item
    db.delete(work_item)

    # Activity Log
    log = ActivityLogModel(
        user_id=current_user.id,
        site_id=site_id,
        action="DELETE_WORK_ITEM",
        description=(
            f"Xóa work item ID {work_item_id}: "
            f"{work_item_title}"
        )
    )

    db.add(log)

    # Commit tất cả
    db.commit()

    return {
        "message": "Xóa hạng mục thi công thành công"
    }