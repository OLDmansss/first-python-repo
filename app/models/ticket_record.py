from sqlalchemy import Enum, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin
from app.utils.enums import RecordAction, TicketStatus


class TicketRecord(TimestampMixin, Base):
    __tablename__ = "ticket_records"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id"), nullable=False, index=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    action: Mapped[RecordAction] = mapped_column(Enum(RecordAction, native_enum=False), nullable=False)
    from_status: Mapped[TicketStatus | None] = mapped_column(Enum(TicketStatus, native_enum=False), nullable=True)
    to_status: Mapped[TicketStatus | None] = mapped_column(Enum(TicketStatus, native_enum=False), nullable=True)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)

    ticket = relationship("Ticket", back_populates="records")
    operator = relationship("User")
