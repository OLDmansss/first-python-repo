from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel, PaginationParams
from app.utils.enums import RecordAction, TicketPriority, TicketStatus, TicketType


class TicketCreateRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5, max_length=5000)
    ticket_type: TicketType
    priority: TicketPriority = TicketPriority.NORMAL
    device_id: int | None = None


class TicketUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    description: str | None = Field(default=None, min_length=5, max_length=5000)
    ticket_type: TicketType | None = None
    priority: TicketPriority | None = None
    device_id: int | None = None


class TicketActionRequest(BaseModel):
    content: str | None = Field(default=None, max_length=2000)


class TicketAssignRequest(BaseModel):
    engineer_id: int
    content: str | None = Field(default=None, max_length=2000)


class TicketCommentRequest(BaseModel):
    score: int = Field(ge=1, le=5)
    content: str | None = Field(default=None, max_length=2000)
    is_resolved: bool = True


class TicketQueryParams(PaginationParams):
    keyword: str | None = None
    status: TicketStatus | None = None
    ticket_type: TicketType | None = None
    priority: TicketPriority | None = None
    customer_id: int | None = None
    assigned_engineer_id: int | None = None


class TicketRecordOut(ORMModel):
    id: int
    ticket_id: int
    operator_id: int
    action: RecordAction
    from_status: TicketStatus | None = None
    to_status: TicketStatus | None = None
    content: str | None = None
    created_at: datetime


class TicketAttachmentOut(ORMModel):
    id: int
    file_name: str
    file_url: str
    content_type: str
    uploaded_by: int
    created_at: datetime


class TicketCommentOut(ORMModel):
    id: int
    ticket_id: int
    user_id: int
    score: int
    content: str | None = None
    is_resolved: bool
    created_at: datetime


class TicketOut(ORMModel):
    id: int
    ticket_no: str
    title: str
    description: str
    ticket_type: TicketType
    priority: TicketPriority
    status: TicketStatus
    customer_id: int
    device_id: int | None = None
    assigned_engineer_id: int | None = None
    created_at: datetime
    accepted_at: datetime | None = None
    finished_at: datetime | None = None
    closed_at: datetime | None = None


class TicketDetailOut(TicketOut):
    records: list[TicketRecordOut] = []
    attachments: list[TicketAttachmentOut] = []
    comment: TicketCommentOut | None = None


class TicketTransitionRule(BaseModel):
    action: RecordAction
    from_status: list[TicketStatus]
    to_status: TicketStatus


class TicketLifecycleItem(BaseModel):
    action: RecordAction
    operator_id: int
    created_at: datetime
    note: str | None = None
