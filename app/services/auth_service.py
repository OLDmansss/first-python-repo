from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.exceptions import BusinessException, ResourceNotFound
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.role import Role
from app.models.user import User
from app.schemas.auth import ChangePasswordRequest, LoginRequest, RegisterRequest
from app.utils.enums import RoleType


class AuthService:
    """Authentication and account bootstrap service."""

    @staticmethod
    def _load_user_with_role(db: Session, user_id: int) -> User:
        user = db.scalar(select(User).options(joinedload(User.role)).where(User.id == user_id))
        if not user:
            raise ResourceNotFound("User not found")
        return user

    @staticmethod
    def register(db: Session, payload: RegisterRequest) -> User:
        existing = db.scalar(select(User).where((User.username == payload.username) | (User.email == payload.email)))
        if existing:
            raise BusinessException("Username or email already exists")

        customer_role = db.scalar(select(Role).where(Role.name == RoleType.CUSTOMER.value))
        if not customer_role:
            raise BusinessException("Default customer role is missing")

        user = User(
            username=payload.username,
            email=payload.email,
            phone=payload.phone,
            password_hash=get_password_hash(payload.password),
            role_id=customer_role.id,
        )
        db.add(user)
        db.commit()
        return AuthService._load_user_with_role(db, user.id)

    @staticmethod
    def login(db: Session, payload: LoginRequest) -> dict:
        user = db.scalar(select(User).options(joinedload(User.role)).where(User.username == payload.username))
        if not user or not verify_password(payload.password, user.password_hash):
            raise BusinessException("Invalid username or password", code=4010)
        if not user.is_active:
            raise BusinessException("User is inactive", code=4011)

        return {
            "access_token": create_access_token(user.id),
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "role": user.role.name,
            },
        }

    @staticmethod
    def change_password(db: Session, user: User, payload: ChangePasswordRequest) -> None:
        if not verify_password(payload.old_password, user.password_hash):
            raise BusinessException("Old password is incorrect")
        if payload.old_password == payload.new_password:
            raise BusinessException("New password must be different")

        user.password_hash = get_password_hash(payload.new_password)
        db.commit()

    @staticmethod
    def issue_token_for_user_id(db: Session, user_id: int) -> str:
        user = AuthService._load_user_with_role(db, user_id)
        if not user.is_active:
            raise BusinessException("User is inactive", code=4011)
        return create_access_token(user.id)
