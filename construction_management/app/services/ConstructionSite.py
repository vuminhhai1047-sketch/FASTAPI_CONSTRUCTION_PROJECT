
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.ConstructionSite import ConstructionSiteModel
from app.models.SiteMember import SiteMemberModel
from app.models.User import UserModel
from app.models.WorkItem import WorkItemModel
from app.models.ActivityLog import ActivityLogModel
from app.models.Comment import CommentModel

from app.schemas.ConstructionSite import ConstructionSiteCreate, SiteMemberCreates , ConstructionSiteUpdate




def create_construction_site(
    data: ConstructionSiteCreate,
    current_user: UserModel,
    db: Session
):
    new_site = ConstructionSiteModel(
        name=data.name,
        description=data.description,
        owner_id=current_user.id
    )

    db.add(new_site)
    db.flush()

    owner = SiteMemberModel(
        site_id=new_site.id,
        user_id=current_user.id,
        role="OWNER"
    )

    db.add(owner)

    log = ActivityLogModel(
        user_id=current_user.id,
        site_id=new_site.id,
        action="CREATE_SITE",
        description=f"Tạo công trình: {new_site.name}"
    )

    db.add(log)

    db.commit()
    db.refresh(new_site)

    return new_site




def get_construction_sites(
    search: str | None,
    current_user: UserModel,
    db: Session
):
    query = (
        db.query(ConstructionSiteModel)
        .join(
            SiteMemberModel,
            ConstructionSiteModel.id == SiteMemberModel.site_id
        )
        .filter(
            SiteMemberModel.user_id == current_user.id
        )
    )

    if search:
        query = query.filter(
            ConstructionSiteModel.name.ilike(f"%{search}%")
        )

    return query.all()




def get_construction_site_id(
    site_id: int,
    current_user: UserModel,
    db: Session
):
    site = (
        db.query(ConstructionSiteModel)
        .filter(ConstructionSiteModel.id == site_id)
        .first()
    )

    if site is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy công trình"
        )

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

    return site




def update_construction_site(
    site_id: int,
    data: ConstructionSiteUpdate,
    current_user: UserModel,
    db: Session
):
    site = (
        db.query(ConstructionSiteModel)
        .filter(ConstructionSiteModel.id == site_id)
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
            detail="Chỉ OWNER mới được sửa công trình"
        )

    update_data = data.model_dump(
        exclude_unset=True
    )

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Không có dữ liệu để cập nhật"
        )

    for field, value in update_data.items():
        setattr(site, field, value)

    log = ActivityLogModel(
        user_id=current_user.id,
        site_id=site.id,
        action="UPDATE_SITE",
        description=f"Sửa công trình: {site.name}"
    )

    db.add(log)

    db.commit()
    db.refresh(site)

    return site




def delete_construction_site(
    site_id: int,
    current_user: UserModel,
    db: Session
):
    site = (
        db.query(ConstructionSiteModel)
        .filter(ConstructionSiteModel.id == site_id)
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
            detail="Chỉ OWNER mới được xóa công trình"
        )

    # Xóa các member của công trình
    db.query(SiteMemberModel).filter(
        SiteMemberModel.site_id == site_id
    ).delete(
        synchronize_session=False
    )

    # Lấy các WorkItem thuộc công trình
    work_item_ids = (
        db.query(WorkItemModel.id)
        .filter(
            WorkItemModel.site_id == site_id
        )
        .subquery()
    )

    # Xóa comment trước
    db.query(CommentModel).filter(
        CommentModel.work_item_id.in_(work_item_ids)
    ).delete(
        synchronize_session=False
    )

    # Sau đó xóa WorkItem
    db.query(WorkItemModel).filter(
        WorkItemModel.site_id == site_id
    ).delete(
        synchronize_session=False
    )

    # Lưu thông tin trước khi xóa
    site_name = site.name
    deleted_site_id = site.id

    # Cuối cùng xóa công trình
    # Activity Log
    # site_id = None để giữ log sau khi site bị xóa
    log = ActivityLogModel(
        user_id=current_user.id,
        site_id=None,
        action="DELETE_SITE",
        description=(
            f"Xóa công trình ID {deleted_site_id}: "
            f"{site_name}"
        )
    )

    db.add(log)

    # Xóa site
    db.delete(site)

    # Commit 1 lần
    db.commit()

    return {
        "message": "Xóa công trình thành công"
    }



def add_member(
    site_id: int,
    data: SiteMemberCreates,
    current_user: UserModel,
    db: Session
):
    site = (
        db.query(ConstructionSiteModel)
        .filter(ConstructionSiteModel.id == site_id)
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
            detail="Chỉ OWNER mới được thêm thành viên"
        )

    user = (
        db.query(UserModel)
        .filter(UserModel.id == data.user_id)
        .first()
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy user"
        )

    existing_member = (
        db.query(SiteMemberModel)
        .filter(
            SiteMemberModel.site_id == site_id,
            SiteMemberModel.user_id == data.user_id
        )
        .first()
    )

    if existing_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User đã là thành viên của công trình"
        )

    new_member = SiteMemberModel(
        site_id=site_id,
        user_id=data.user_id,
        role="MEMBER"
    )

    db.add(new_member)

    log = ActivityLogModel(
        user_id=current_user.id,
        site_id=site_id,
        action="ADD_MEMBER",
        description=f"Thêm user {data.user_id} vào công trình"
    )

    db.add(log)

    db.commit()
    db.refresh(new_member)

    return new_member




def remove_member(
    site_id: int,
    user_id: int,
    current_user: UserModel,
    db: Session
):
    site = (
        db.query(ConstructionSiteModel)
        .filter(ConstructionSiteModel.id == site_id)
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
            detail="Chỉ OWNER mới được xóa thành viên"
        )

    member = (
        db.query(SiteMemberModel)
        .filter(
            SiteMemberModel.site_id == site_id,
            SiteMemberModel.user_id == user_id
        )
        .first()
    )

    if member is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User không phải thành viên của công trình"
        )

    if member.role == "OWNER":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Không được xóa OWNER của công trình"
        )
    

    log = ActivityLogModel(
        user_id=current_user.id,
        site_id=site_id,
        action="REMOVE_MEMBER",
        description=f"Xóa user {user_id} khỏi công trình"
    )

    db.add(log)

    db.delete(member)
    db.commit()

    return {
        "message": "Xóa thành viên thành công"
    }



def get_site_members(
    site_id: int,
    current_user: UserModel,
    db: Session
):

    site = (
        db.query(ConstructionSiteModel)
        .filter(ConstructionSiteModel.id == site_id)
        .first()
    )

    if site is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Công trình không tồn tại"
        )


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

    members = (
        db.query(SiteMemberModel)
        .filter(
            SiteMemberModel.site_id == site_id
        )
        .all()
    )

    return members

