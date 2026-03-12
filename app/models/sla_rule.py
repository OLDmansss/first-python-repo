from sqlalchemy import Boolean, Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin
from app.utils.enums import TicketPriority, TicketType


class SlaRule(TimestampMixin, Base):
    __tablename__ = "sla_rules"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    priority: Mapped[TicketPriority] = mapped_column(Enum(TicketPriority, native_enum=False), nullable=False)
    ticket_type: Mapped[TicketType | None] = mapped_column(Enum(TicketType, native_enum=False), nullable=True)
    response_hours: Mapped[int] = mapped_column(Integer, nullable=False)
    resolve_hours: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
