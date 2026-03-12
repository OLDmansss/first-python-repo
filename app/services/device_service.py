from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException, PermissionDenied, ResourceNotFound
from app.models.device import Device
from app.models.user import User
from app.schemas.device import DeviceCreateRequest, DeviceUpdateRequest
from app.utils.enums import RoleType


class DeviceService:
    @staticmethod
    def create_device(db: Session, payload: DeviceCreateRequest, actor: User) -> Device:
        exists = db.scalar(select(Device).where(Device.device_sn == payload.device_sn))
        if exists:
            raise BusinessException("Device serial number already exists")

        data = payload.model_dump()
        owner_user_id = data.get("owner_user_id")

        if actor.role.name == RoleType.CUSTOMER.value:
            data["owner_user_id"] = actor.id
        elif owner_user_id:
            owner = db.get(User, owner_user_id)
            if not owner:
                raise ResourceNotFound("Owner user not found")

        device = Device(**data)
        db.add(device)
        db.commit()
        db.refresh(device)
        return device

    @staticmethod
    def list_devices(
        db: Session,
        actor: User,
        page: int = 1,
        page_size: int = 20,
        keyword: str | None = None,
        owner_user_id: int | None = None,
        online_status: str | None = None,
        device_status: str | None = None,
    ) -> dict:
        query = select(Device)
        count_query = select(func.count(Device.id))

        if actor.role.name == RoleType.CUSTOMER.value:
            customer_condition = Device.owner_user_id == actor.id
            query = query.where(customer_condition)
            count_query = count_query.where(customer_condition)

        if keyword:
            keyword_condition = or_(
                Device.device_sn.ilike(f"%{keyword}%"),
                Device.device_name.ilike(f"%{keyword}%"),
                Device.model.ilike(f"%{keyword}%"),
            )
            query = query.where(keyword_condition)
            count_query = count_query.where(keyword_condition)

        if owner_user_id:
            owner_condition = Device.owner_user_id == owner_user_id
            query = query.where(owner_condition)
            count_query = count_query.where(owner_condition)

        if online_status:
            online_condition = Device.online_status == online_status
            query = query.where(online_condition)
            count_query = count_query.where(online_condition)

        if device_status:
            status_condition = Device.device_status == device_status
            query = query.where(status_condition)
            count_query = count_query.where(status_condition)

        total = db.scalar(count_query) or 0
        items = list(
            db.scalars(query.order_by(Device.id.desc()).offset((page - 1) * page_size).limit(page_size))
        )
        return {"items": items, "total": total, "page": page, "page_size": page_size}

    @staticmethod
    def get_device(db: Session, device_id: int) -> Device:
        device = db.get(Device, device_id)
        if not device:
            raise ResourceNotFound("Device not found")
        return device

    @staticmethod
    def update_device(db: Session, device_id: int, payload: DeviceUpdateRequest, actor: User) -> Device:
        device = DeviceService.get_device(db, device_id)

        if actor.role.name == RoleType.CUSTOMER.value and device.owner_user_id != actor.id:
            raise PermissionDenied("You can only update your own device")

        updates = payload.model_dump(exclude_unset=True)
        if "owner_user_id" in updates and updates["owner_user_id"] is not None:
            if actor.role.name != RoleType.ADMIN.value:
                raise PermissionDenied("Only admin can change owner binding")
            owner = db.get(User, updates["owner_user_id"])
            if not owner:
                raise ResourceNotFound("Owner user not found")

        for field, value in updates.items():
            setattr(device, field, value)

        db.commit()
        db.refresh(device)
        return device

    @staticmethod
    def bind_owner(db: Session, device_id: int, owner_user_id: int, actor: User) -> Device:
        if actor.role.name not in {RoleType.ADMIN.value, RoleType.CUSTOMER_SERVICE.value}:
            raise PermissionDenied("Insufficient permission to bind device owner")

        device = DeviceService.get_device(db, device_id)
        owner = db.get(User, owner_user_id)
        if not owner:
            raise ResourceNotFound("Owner user not found")

        device.owner_user_id = owner_user_id
        db.commit()
        db.refresh(device)
        return device
