import os
import uuid

from fastapi import (
    UploadFile,
    HTTPException,
    status
)

from sqlalchemy.orm import Session

from app.models.Attachment import AttachmentModel
from app.models.WorkItem import WorkItemModel
from app.models.ConstructionSite import ConstructionSiteModel
from app.models.SiteMember import SiteMemberModel
from app.models.User import UserModel


# ========================================
# CẤU HÌNH
# ========================================

UPLOAD_DIR = "uploads/attachments"

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/jpg",
    "application/pdf"
}


# ========================================
# UPLOAD FILE
# ========================================

async def upload_attachment(
    work_item_id: int,
    file: UploadFile,
    current_user: UserModel,
    db: Session
):

    # 1. Kiểm tra Work Item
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

    # 2. Kiểm tra Construction Site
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

    member = (
        db.query(SiteMemberModel)
        .filter(
            SiteMemberModel.site_id == site.id,
            SiteMemberModel.user_id == current_user.id
        )
        .first()
    )

    if not is_owner and not is_assignee and member is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền upload file cho hạng mục này"
        )

    # ========================================
    # 4. KIỂM TRA FILE TYPE
    # ========================================

    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Chỉ cho phép upload JPG, JPEG, PNG hoặc PDF"
            )
        )

    # ========================================
    # 5. ĐỌC FILE
    # ========================================

    file_content = await file.read()

    # ========================================
    # 6. KIỂM TRA KÍCH THƯỚC
    # ========================================

    file_size = len(file_content)

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Kích thước file không được vượt quá 10MB"
        )

    if file_size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File không được để trống"
        )

    # ========================================
    # 7. TẠO THƯ MỤC
    # ========================================

    os.makedirs(
        UPLOAD_DIR,
        exist_ok=True
    )

    # ========================================
    # 8. TẠO TÊN FILE MỚI
    # ========================================

    original_name = file.filename or "unknown"

    extension = os.path.splitext(
        original_name
    )[1].lower()

    new_file_name = (
        f"{uuid.uuid4()}{extension}"
    )

    # ========================================
    # 9. ĐƯỜNG DẪN
    # ========================================

    file_path = os.path.join(
        UPLOAD_DIR,
        new_file_name
    )

    # ========================================
    # 10. LƯU FILE
    # ========================================

    try:

        with open(
            file_path,
            "wb"
        ) as buffer:

            buffer.write(
                file_content
            )

    except Exception:

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Không thể lưu file"
        )

    # ========================================
    # 11. LƯU DATABASE
    # ========================================

    attachment = AttachmentModel(
        work_item_id=work_item.id,
        uploaded_by=current_user.id,
        file_name=original_name,
        file_path=file_path,
        file_type=file.content_type,
        file_size=file_size
    )

    db.add(attachment)

    db.commit()

    db.refresh(attachment)

    return attachment