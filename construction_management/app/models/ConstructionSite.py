from datetime import datetime

from sqlalchemy import String, Integer, Column, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from app.db.database import Base


class ConstructionSiteModel(Base):
    __tablename__ = "construction_sites"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)

    owner_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    owner = relationship(
        "UserModel",
        back_populates="owned_construction_sites"
    )

    work_items = relationship(
        "WorkItemModel",
        back_populates="construction_site"
    )

    site_members = relationship(
        "SiteMemberModel",
        back_populates="construction_site"
    )