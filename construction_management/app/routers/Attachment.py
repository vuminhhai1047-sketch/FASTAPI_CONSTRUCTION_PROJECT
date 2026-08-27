from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File
)

from sqlalchemy.orm import Session

from app.db.database import get_db

from app.dependencies.dependencies import (
    get_current_user
)

from app.models.User import UserModel

from app.schemas.Attachment import (
    AttachmentResponse
)

from app.services.Attachment import (
    upload_attachment
)


router = APIRouter(
    prefix="/work-items",
    tags=["Attachments"]
)


@router.post(
    "/{work_item_id}/attachments",
    response_model=AttachmentResponse
)
async def upload_attachment_api(
    work_item_id: int,
    file: UploadFile = File(...),
    current_user: UserModel = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db)
):

    return await upload_attachment(
        work_item_id=work_item_id,
        file=file,
        current_user=current_user,
        db=db
    )