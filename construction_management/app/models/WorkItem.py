from datetime import datetime

from sqlalchemy import String  , Integer , Column , ForeignKey , Text , DateTime
from sqlalchemy.orm import relationship
from app.db.database import Base


class WorkItemModel(Base):
    __tablename__ = "work_items"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text , nullable=True)
    status = Column(String(50), nullable=False)
    priority = Column(String(50), nullable=False)
    due_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    site_id = Column(
        Integer,
        ForeignKey("construction_sites.id"),
        nullable=False
    )

    assignee_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    construction_site = relationship(
        "ConstructionSiteModel",
        back_populates="work_items"
    )

    assignee = relationship(
        "UserModel",
        back_populates="assigned_work_items"
    )

    comments = relationship(
        "CommentModel",
        back_populates="work_item",
        cascade="all, delete-orphan"
    )