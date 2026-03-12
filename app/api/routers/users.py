from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import DbSession, get_current_user, require_roles
from app.core.response import success_response
from app.schemas.user import UserRoleUpdateRequest, UserUpdateRequest
from app.services.user_service import UserService
from app.utils.enums import RoleType


router = APIRouter()


@router.get('/me')
def me(current_user=Depends(get_current_user)):
    return success_response({
        'id': current_user.id,
        'username': current_user.username,
        'email': current_user.email,
        'phone': current_user.phone,
        'role': current_user.role.name,
        'is_active': current_user.is_active,
    })


@router.get('')
def list_users(
    db: DbSession,
    _: Annotated[object, Depends(require_roles(RoleType.ADMIN.value))],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str | None = None,
    role_name: RoleType | None = None,
    is_active: bool | None = None,
):
    result = UserService.list_users(
        db,
        page=page,
        page_size=page_size,
        keyword=keyword,
        role_name=role_name.value if role_name else None,
        is_active=is_active,
    )
    data = [
        {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'phone': user.phone,
            'role': user.role.name,
            'is_active': user.is_active,
        }
        for user in result['items']
    ]
    return success_response({'items': data, 'total': result['total'], 'page': page, 'page_size': page_size})


@router.get('/{user_id}')
def get_user(user_id: int, db: DbSession, _: Annotated[object, Depends(require_roles(RoleType.ADMIN.value))]):
    user = UserService.get_user(db, user_id)
    return success_response({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'phone': user.phone,
        'role': user.role.name,
        'is_active': user.is_active,
    })


@router.put('/{user_id}')
def update_user(user_id: int, payload: UserUpdateRequest, db: DbSession, _: Annotated[object, Depends(require_roles(RoleType.ADMIN.value))]):
    user = UserService.update_user(db, user_id, payload)
    return success_response({'id': user.id, 'username': user.username, 'email': user.email, 'phone': user.phone, 'is_active': user.is_active, 'role': user.role.name})


@router.patch('/{user_id}/role')
def update_role(user_id: int, payload: UserRoleUpdateRequest, db: DbSession, _: Annotated[object, Depends(require_roles(RoleType.ADMIN.value))]):
    user = UserService.update_role(db, user_id, payload)
    return success_response({'id': user.id, 'username': user.username, 'role': user.role.name})


@router.patch('/{user_id}/active')
def set_active(user_id: int, is_active: bool, db: DbSession, _: Annotated[object, Depends(require_roles(RoleType.ADMIN.value))]):
    user = UserService.activate_user(db, user_id, is_active)
    return success_response({'id': user.id, 'is_active': user.is_active})
