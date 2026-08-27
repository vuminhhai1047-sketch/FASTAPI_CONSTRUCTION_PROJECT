from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import Literal
from fastapi import Query

from app.db.database import get_db
from app.models.User import UserModel
from app.schemas.WorkItem import WorkItemCreate, WorkItemResponse , WorkItemUpdate , StatusType , PriorityType
from app.services.WorkItem import ( 
    create_work_item , 
    get_work_items , 
    get_work_item,
    update_work_item,
    delete_work_item 
)
from app.dependencies.dependencies import get_current_user


router = APIRouter(
    prefix="/construction-sites",
    tags=["Work Items"]
)


@router.post(
    "/{site_id}/work-items",
    response_model=WorkItemResponse,
    status_code=status.HTTP_201_CREATED
)
def create_work_item_api(
    site_id: int,
    data: WorkItemCreate,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_work_item(
        site_id=site_id,
        data=data,
        current_user=current_user,
        db=db
    )


@router.get(
    "/work-items/{work_item_id}",
    response_model=WorkItemResponse,
    status_code=status.HTTP_200_OK
)
def get_work_item_api(
    work_item_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_work_item(
        work_item_id=work_item_id,
        current_user=current_user,
        db=db
    )



@router.get(
    "/{site_id}/work-items",
    response_model=list[WorkItemResponse]
)
def get_work_items_api(
    site_id: int,
    status: StatusType | None = None,
    priority: PriorityType | None = None,
    assignee_id: int | None = None,
    search: str | None = None,

    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),

    sort_by: Literal["created_at", "due_date"] = "created_at",

    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_work_items(
        site_id=site_id,
        work_status=status,
        priority=priority,
        assignee_id=assignee_id,
        search=search,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        current_user=current_user,
        db=db
    )



@router.patch(
    "/work-items/{work_item_id}",
    response_model=WorkItemResponse,
    status_code=status.HTTP_200_OK
)
def update_work_item_api(
    work_item_id: int,
    data: WorkItemUpdate,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_work_item(
        work_item_id=work_item_id,
        data=data,
        current_user=current_user,
        db=db
    )




@router.delete(
    "/work-items/{work_item_id}",
    status_code=status.HTTP_200_OK
)
def delete_work_item_api(
    work_item_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return delete_work_item(
        work_item_id=work_item_id,
        current_user=current_user,
        db=db
    )