from datetime import datetime

from sqlalchemy import String  , Integer , Column , ForeignKey , Text , DateTime
from sqlalchemy.orm import relationship
from app.db.database import Base


class SiteMemberModel(Base):
    __tablename__ = "site_members"
    site_id = Column(
        Integer,
        ForeignKey("construction_sites.id"),
        primary_key=True
    )
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        primary_key=True
    )

    role = Column(
        String(50),
        nullable=False
    )

    joined_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    construction_site = relationship(
        "ConstructionSiteModel",
        back_populates="site_members"
    )

    user = relationship(
        "UserModel",
        back_populates="site_members"
    )