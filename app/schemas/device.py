from datetime import date, datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel, PaginationParams
from app.utils.enums import DeviceStatus, OnlineStatus


class DeviceCreateRequest(BaseModel):
    device_sn: str = Field(min_length=4, max_length=64)
    device_name: str = Field(min_length=2, max_length=100)
    model: str = Field(min_length=2, max_length=100)
    owner_user_id: int | None = None
    purchase_date: date | None = None
    active_date: date | None = None
    warranty_expire_at: datetime | None = None
    online_status: OnlineStatus = OnlineStatus.UNKNOWN
    device_status: DeviceStatus = DeviceStatus.ACTIVE


class DeviceUpdateRequest(BaseModel):
    device_name: str | None = Field(default=None, min_length=2, max_length=100)
    model: str | None = Field(default=None, min_length=2, max_length=100)
    owner_user_id: int | None = None
    purchase_date: date | None = None
    active_date: date | None = None
    warranty_expire_at: datetime | None = None
    online_status: OnlineStatus | None = None
    device_status: DeviceStatus | None = None


class DeviceBindOwnerRequest(BaseModel):
    owner_user_id: int


class DeviceQueryParams(PaginationParams):
    keyword: str | None = None
    owner_user_id: int | None = None
    online_status: OnlineStatus | None = None
    device_status: DeviceStatus | None = None


class DeviceOut(ORMModel):
    id: int
    device_sn: str
    device_name: str
    model: str
    owner_user_id: int | None = None
    purchase_date: date | None = None
    active_date: date | None = None
    warranty_expire_at: datetime | None = None
    online_status: OnlineStatus
    device_status: DeviceStatus
    created_at: datetime
    updated_at: datetime


class DeviceSimpleOut(BaseModel):
    id: int
    device_sn: str
    device_name: str
