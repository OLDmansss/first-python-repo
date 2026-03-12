from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.exceptions import BusinessException, ResourceNotFound
from app.models.role import Role
from app.models.user import User
from app.schemas.user import UserRoleUpdateRequest, UserUpdateRequest
from app.utils.enums import RoleType


class UserService:
    @staticmethod
    def list_users(
        db: Session,
        page: int = 1,
        page_size: int = 20,
        keyword: str | None = None,
        role_name: str | None = None,
        is_active: bool | None = None,
    ) -> dict:
        query = select(User).options(joinedload(User.role))
        count_query = select(func.count(User.id))

        if keyword:
            condition = or_(User.username.ilike(f"%{keyword}%"), User.email.ilike(f"%{keyword}%"))
            query = query.where(condition)
            count_query = count_query.where(condition)

        if role_name:
            role_condition = User.role.has(name=role_name)
            query = query.where(role_condition)
            count_query = count_query.where(role_condition)

        if is_active is not None:
            active_condition = User.is_active == is_active
            query = query.where(active_condition)
            count_query = count_query.where(active_condition)

        total = db.scalar(count_query) or 0
        users = list(
            db.scalars(query.order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size)).unique()
        )
        return {"items": users, "total": total, "page": page, "page_size": page_size}

    @staticmethod
    def get_user(db: Session, user_id: int) -> User:
        user = db.scalar(select(User).options(joinedload(User.role)).where(User.id == user_id))
        if not user:
            raise ResourceNotFound("User not found")
        return user

    @staticmethod
    def get_user_by_username(db: Session, username: str) -> User:
        user = db.scalar(select(User).options(joinedload(User.role)).where(User.username == username))
        if not user:
            raise ResourceNotFound("User not found")
        return user

    @staticmethod
    def update_user(db: Session, user_id: int, payload: UserUpdateRequest) -> User:
        user = UserService.get_user(db, user_id)
        updates = payload.model_dump(exclude_unset=True)

        if "email" in updates and updates["email"] != user.email:
            exists = db.scalar(select(User).where(User.email == updates["email"], User.id != user.id))
            if exists:
                raise BusinessException("Email already used")

        if "phone" in updates and updates["phone"]:
            exists = db.scalar(select(User).where(User.phone == updates["phone"], User.id != user.id))
            if exists:
                raise BusinessException("Phone already used")

        for field, value in updates.items():
            setattr(user, field, value)

        db.commit()
        return UserService.get_user(db, user_id)

    @staticmethod
    def update_role(db: Session, user_id: int, payload: UserRoleUpdateRequest) -> User:
        user = UserService.get_user(db, user_id)
        role = db.scalar(select(Role).where(Role.name == payload.role_name.value))
        if not role:
            raise ResourceNotFound("Role not found")

        user.role_id = role.id
        db.commit()
        return UserService.get_user(db, user_id)

    @staticmethod
    def activate_user(db: Session, user_id: int, is_active: bool) -> User:
        user = UserService.get_user(db, user_id)
        if user.role.name == RoleType.ADMIN.value and not is_active:
            raise BusinessException("Admin user cannot be disabled")
        user.is_active = is_active
        db.commit()
        return UserService.get_user(db, user_id)
