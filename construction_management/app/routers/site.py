from fastapi import APIRouter, Depends, status , Query , HTTPException , status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.dependencies.dependencies import get_current_user
from app.models.User import UserModel
from app.schemas.ConstructionSite import (
    ConstructionSiteCreate,
    ConstructionSiteResponse,
    SiteMemberCreates
)
from app.schemas.SiteMember import SiteMemberResponse


from app.services.ConstructionSite import ( 
    create_construction_site , 
    get_construction_sites , 
    get_construction_site_id,
    update_construction_site,
    delete_construction_site,
    add_member,
    remove_member,
    get_site_members
)


router = APIRouter(
    prefix="/construction-sites",
    tags=["Construction Sites"]
)


@router.post(
    "",
    response_model=ConstructionSiteResponse,
    status_code=status.HTTP_201_CREATED
)
def create_site(
    data: ConstructionSiteCreate,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_construction_site(
        data,
        current_user,
        db
    )



@router.get(
    "",
    response_model=list[ConstructionSiteResponse]
)
def get_sites(
    search: str | None = Query(
        default=None,
        description="Tìm kiếm theo tên công trình"
    ),
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_construction_sites(
        search,
        current_user,
        db
    )



@router.get(
    "/{site_id}",
    response_model=ConstructionSiteResponse
)
def get_site(
    site_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    site = get_construction_site_id(
        site_id,
        current_user,
        db
    )

    if site is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy công trình hoặc bạn không phải thành viên"
        )

    return site





@router.put(
    "/{site_id}",
    response_model=ConstructionSiteResponse
)
def update_site(
    site_id: int,
    data: ConstructionSiteCreate,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_construction_site(
        site_id,
        data,
        current_user,
        db
    )




@router.delete("/{site_id}")
def delete_site(
    site_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return delete_construction_site(
        site_id,
        current_user,
        db
    )




@router.post("/{site_id}/members")
def add_site_member(
    site_id: int,
    data: SiteMemberCreates,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return add_member(
        site_id,
        data,
        current_user,
        db
    )





@router.delete("/{site_id}/members/{user_id}")
def remove_site_member(
    site_id: int,
    user_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return remove_member(
        site_id,
        user_id,
        current_user,
        db
    )





@router.get(
    "/{site_id}/members",
    response_model=list[SiteMemberResponse]
)
def get_members(
    site_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_site_members(
        site_id,
        current_user,
        db
    )