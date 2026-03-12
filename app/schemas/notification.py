from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMModel, PaginationParams
from app.utils.enums import NotificationEvent


class NotificationOut(ORMModel):
    id: int
    title: str
    content: str
    event_type: NotificationEvent
    is_read: bool
    related_ticket_id: int | None = None
    created_at: datetime
    read_at: datetime | None = None


class NotificationQueryParams(PaginationParams):
    is_read: bool | None = None
    event_type: NotificationEvent | None = None


class NotificationMarkReadOut(BaseModel):
    id: int
    is_read: bool
    read_at: datetime | None = None


class NotificationUnreadSummary(BaseModel):
    total: int
    by_event: dict[str, int]
