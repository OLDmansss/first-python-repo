from fastapi import APIRouter, Depends, Query

from app.api.deps import DbSession, get_current_user
from app.core.exceptions import PermissionDenied
from app.core.response import success_response
from app.schemas.device import DeviceCreateRequest, DeviceUpdateRequest
from app.services.device_service import DeviceService
from app.utils.enums import DeviceStatus, OnlineStatus


router = APIRouter()


@router.post('')
def create_device(payload: DeviceCreateRequest, db: DbSession, current_user=Depends(get_current_user)):
    device = DeviceService.create_device(db, payload, current_user)
    return success_response({'id': device.id, 'device_sn': device.device_sn})


@router.get('')
def list_devices(
    db: DbSession,
    current_user=Depends(get_current_user),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str | None = None,
    owner_user_id: int | None = None,
    online_status: OnlineStatus | None = None,
    device_status: DeviceStatus | None = None,
):
    result = DeviceService.list_devices(
        db,
        actor=current_user,
        page=page,
        page_size=page_size,
        keyword=keyword,
        owner_user_id=owner_user_id,
        online_status=online_status.value if online_status else None,
        device_status=device_status.value if device_status else None,
    )
    return success_response({
        'items': [
            {
                'id': device.id,
                'device_sn': device.device_sn,
                'device_name': device.device_name,
                'model': device.model,
                'owner_user_id': device.owner_user_id,
                'online_status': device.online_status.value,
                'device_status': device.device_status.value,
            }
            for device in result['items']
        ],
        'total': result['total'],
        'page': result['page'],
        'page_size': result['page_size'],
    })


@router.get('/{device_id}')
def get_device(device_id: int, db: DbSession, current_user=Depends(get_current_user)):
    device = DeviceService.get_device(db, device_id)
    if current_user.role.name == 'customer' and device.owner_user_id != current_user.id:
        raise PermissionDenied("You can only view your own device")
    return success_response({
        'id': device.id,
        'device_sn': device.device_sn,
        'device_name': device.device_name,
        'model': device.model,
        'owner_user_id': device.owner_user_id,
        'purchase_date': str(device.purchase_date) if device.purchase_date else None,
        'active_date': str(device.active_date) if device.active_date else None,
        'warranty_expire_at': device.warranty_expire_at.isoformat() if device.warranty_expire_at else None,
        'online_status': device.online_status.value,
        'device_status': device.device_status.value,
    })


@router.put('/{device_id}')
def update_device(device_id: int, payload: DeviceUpdateRequest, db: DbSession, current_user=Depends(get_current_user)):
    device = DeviceService.update_device(db, device_id, payload, current_user)
    return success_response({'id': device.id, 'device_sn': device.device_sn, 'device_name': device.device_name})


@router.patch('/{device_id}/bind')
def bind_owner(device_id: int, owner_user_id: int, db: DbSession, current_user=Depends(get_current_user)):
    device = DeviceService.bind_owner(db, device_id, owner_user_id, current_user)
    return success_response({'id': device.id, 'owner_user_id': device.owner_user_id})
