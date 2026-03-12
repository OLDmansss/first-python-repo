from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.role import Role
from app.models.sla_rule import SlaRule
from app.models.user import User
from app.utils.enums import RoleType, TicketPriority


ROLE_DESCRIPTIONS = {
    RoleType.CUSTOMER.value: "Default end user",
    RoleType.CUSTOMER_SERVICE.value: "Customer service agent",
    RoleType.ENGINEER.value: "Field engineer",
    RoleType.ADMIN.value: "System administrator",
}

DEFAULT_USERS = [
    {"username": "admin", "email": "admin@example.com", "phone": "13800000001", "password": "Admin123!", "role": RoleType.ADMIN.value},
    {"username": "service01", "email": "service01@example.com", "phone": "13800000002", "password": "Service123!", "role": RoleType.CUSTOMER_SERVICE.value},
    {"username": "engineer01", "email": "engineer01@example.com", "phone": "13800000003", "password": "Engineer123!", "role": RoleType.ENGINEER.value},
    {"username": "customer01", "email": "customer01@example.com", "phone": "13800000004", "password": "Customer123!", "role": RoleType.CUSTOMER.value},
]


def seed_data(db: Session) -> None:
    roles: dict[str, Role] = {}
    for role_name, description in ROLE_DESCRIPTIONS.items():
        role = db.scalar(select(Role).where(Role.name == role_name))
        if not role:
            role = Role(name=role_name, description=description)
            db.add(role)
            db.flush()
        roles[role_name] = role

    for item in DEFAULT_USERS:
        exists = db.scalar(select(User).where(User.username == item["username"]))
        if exists:
            continue
        db.add(
            User(
                username=item["username"],
                email=item["email"],
                phone=item["phone"],
                password_hash=get_password_hash(item["password"]),
                role_id=roles[item["role"]].id,
            )
        )

    if not db.scalar(select(SlaRule).where(SlaRule.name == "urgent_default")):
        db.add(SlaRule(name="urgent_default", priority=TicketPriority.URGENT, response_hours=2, resolve_hours=8))
    if not db.scalar(select(SlaRule).where(SlaRule.name == "normal_default")):
        db.add(SlaRule(name="normal_default", priority=TicketPriority.NORMAL, response_hours=24, resolve_hours=48))


def run(session_factory: Callable[[], Session] | None = None) -> None:
    session_factory = session_factory or SessionLocal
    db = session_factory()
    try:
        seed_data(db)
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    run()
