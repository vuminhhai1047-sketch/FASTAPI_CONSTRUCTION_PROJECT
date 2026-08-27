from fastapi import FastAPI

from app.db.database import Base, engine

from app.models.User import UserModel
from app.models.ConstructionSite import ConstructionSiteModel
from app.models.SiteMember import SiteMemberModel
from app.models.WorkItem import WorkItemModel
from app.models.ActivityLog import ActivityLogModel
from app.models.Comment import CommentModel
from app.models.Attachment import AttachmentModel

from app.core.exceptions import AppException
from app.core.exceptions_handler import app_exception_handler

from app.routers.auth import router as auth_router
from app.routers.users import router as user_router
from app.routers.site import router as site_router
from app.routers.work_item import router as work_item_router
from app.routers.Comment import router as comment_router
from app.routers.Attachment import router as attachment_router

Base.metadata.create_all(bind=engine)


app = FastAPI()


app.add_exception_handler(
    AppException,
    app_exception_handler
)


app.include_router(auth_router)
app.include_router(user_router)
app.include_router(site_router)


app.include_router(work_item_router)


app.include_router(comment_router)

app.include_router(attachment_router)