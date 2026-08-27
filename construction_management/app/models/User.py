from datetime import datetime

from sqlalchemy import String, Column, Integer, DateTime, Boolean

from sqlalchemy.orm import relationship

from app.db.database import Base


class UserModel(Base):
    __tablename__ = "users"
    id = Column(Integer,primary_key=True,index=True)
    email = Column(String(255),nullable=False,unique=True)
    password_hash = Column(String(255),nullable=False)
    full_name = Column(String(255),nullable=False)
    role = Column(String(50),default="user",nullable=False)
    is_active = Column(Boolean,default=True,nullable=False)

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    owned_construction_sites = relationship(
        "ConstructionSiteModel",
        back_populates="owner"
    )

    assigned_work_items = relationship(
        "WorkItemModel",
        back_populates="assignee"
    )

    site_members = relationship(
        "SiteMemberModel",
        back_populates="user"
    )

    comments = relationship(
        "CommentModel",
        back_populates="user",
        cascade="all, delete-orphan"
    )