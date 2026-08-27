from datetime import datetime

from pydantic import BaseModel, ConfigDict , Field


class ConstructionSiteCreate(BaseModel):
    name: str = Field(... , min_length= 1 , max_length= 255)
    description: str | None = None


class ConstructionSiteUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class ConstructionSiteResponse(BaseModel):
    id: int
    name: str
    description: str | None
    owner_id: int
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )



class SiteMemberCreates(BaseModel):
    user_id: int