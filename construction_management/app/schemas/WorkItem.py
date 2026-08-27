from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


StatusType = Literal["TODO", "IN_PROGRESS", "DONE"]
PriorityType = Literal["LOW", "MEDIUM", "HIGH"]


class WorkItemCreate(BaseModel):
    title: str
    description: str | None = None
    assignee_id: int | None = None
    status: StatusType
    priority: PriorityType
    due_date: datetime | None = None


class WorkItemUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    assignee_id: int | None = None
    status: StatusType | None = None
    priority: PriorityType | None = None
    due_date: datetime | None = None


class WorkItemResponse(BaseModel):
    id: int
    site_id: int
    title: str
    description: str | None
    assignee_id: int | None
    status: StatusType
    priority: PriorityType
    due_date: datetime | None
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )