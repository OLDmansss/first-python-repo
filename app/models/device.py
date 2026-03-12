from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin
from app.utils.enums import DeviceStatus, OnlineStatus


class Device(TimestampMixin, Base):
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    device_sn: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    device_name: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    owner_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    purchase_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    active_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    warranty_expire_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    online_status: Mapped[OnlineStatus] = mapped_column(
        Enum(OnlineStatus, native_enum=False), default=OnlineStatus.UNKNOWN, nullable=False
    )
    device_status: Mapped[DeviceStatus] = mapped_column(
        Enum(DeviceStatus, native_enum=False), default=DeviceStatus.ACTIVE, nullable=False
    )

    owner = relationship("User", back_populates="owned_devices")
    tickets = relationship("Ticket", back_populates="device")
