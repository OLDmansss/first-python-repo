from fastapi import APIRouter, Depends

from app.api.deps import DbSession, get_current_user
from app.core.response import success_response
from app.schemas.auth import ChangePasswordRequest, LoginRequest, RegisterRequest
from app.services.auth_service import AuthService


router = APIRouter()


@router.post('/register')
def register(payload: RegisterRequest, db: DbSession):
    user = AuthService.register(db, payload)
    return success_response({'id': user.id, 'username': user.username, 'email': user.email, 'role': user.role.name})


@router.post('/login')
def login(payload: LoginRequest, db: DbSession):
    return success_response(AuthService.login(db, payload))


@router.post('/change-password')
def change_password(payload: ChangePasswordRequest, db: DbSession, current_user=Depends(get_current_user)):
    AuthService.change_password(db, current_user, payload)
    return success_response({'changed': True})
