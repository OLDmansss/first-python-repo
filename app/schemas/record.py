from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel
from app.utils.enums import RecordAction, TicketStatus


class TicketRecordCreateRequest(BaseModel):
    content: str = Field(min_length=2, max_length=2000)


class TicketRecordQueryParams(BaseModel):
    action: RecordAction | None = None
    operator_id: int | None = None
    from_status: TicketStatus | None = None
    to_status: TicketStatus | None = None


class TicketRecordOut(ORMModel):
    id: int
    ticket_id: int
    operator_id: int
    action: RecordAction
    from_status: TicketStatus | None = None
    to_status: TicketStatus | None = None
    content: str | None = None
    created_at: datetime


class TicketAuditOut(BaseModel):
    ticket_id: int
    total_records: int
    transitions: list[TicketRecordOut]
