from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.core.exceptions import ResourceNotFound
from app.models.notification import Notification
from app.utils.enums import NotificationEvent
from app.utils.time_utils import utcnow


class NotificationService:
    @staticmethod
    def create_notification(
        db: Session,
        user_id: int,
        title: str,
        content: str,
        event_type: NotificationEvent,
        related_ticket_id: int | None = None,
    ) -> Notification:
        notification = Notification(
            user_id=user_id,
            title=title,
            content=content,
            event_type=event_type,
            related_ticket_id=related_ticket_id,
        )
        db.add(notification)
        db.flush()
        return notification

    @staticmethod
    def notify_ticket_created(db: Session, ticket_id: int, customer_id: int, csr_user_ids: list[int]) -> None:
        for csr_id in csr_user_ids:
            NotificationService.create_notification(
                db,
                user_id=csr_id,
                title="New ticket awaiting acceptance",
                content=f"Ticket#{ticket_id} is waiting for customer service acceptance.",
                event_type=NotificationEvent.TICKET_CREATED,
                related_ticket_id=ticket_id,
            )
        NotificationService.create_notification(
            db,
            user_id=customer_id,
            title="Ticket created",
            content=f"Your ticket#{ticket_id} was created successfully.",
            event_type=NotificationEvent.TICKET_CREATED,
            related_ticket_id=ticket_id,
        )

    @staticmethod
    def list_notifications(
        db: Session,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        is_read: bool | None = None,
        event_type: NotificationEvent | None = None,
    ) -> dict:
        query = select(Notification).where(Notification.user_id == user_id)
        count_query = select(func.count(Notification.id)).where(Notification.user_id == user_id)

        if is_read is not None:
            read_condition = Notification.is_read == is_read
            query = query.where(read_condition)
            count_query = count_query.where(read_condition)

        if event_type:
            event_condition = Notification.event_type == event_type
            query = query.where(event_condition)
            count_query = count_query.where(event_condition)

        total = db.scalar(count_query) or 0
        items = list(
            db.scalars(
                query.order_by(Notification.created_at.desc())
                .offset((page - 1) * page_size)
                .limit(page_size)
            )
        )
        return {"items": items, "total": total, "page": page, "page_size": page_size}

    @staticmethod
    def mark_read(db: Session, notification_id: int, user_id: int) -> Notification:
        notification = db.scalar(
            select(Notification).where(Notification.id == notification_id, Notification.user_id == user_id)
        )
        if not notification:
            raise ResourceNotFound("Notification not found")
        notification.is_read = True
        notification.read_at = utcnow()
        db.commit()
        db.refresh(notification)
        return notification

    @staticmethod
    def mark_all_read(db: Session, user_id: int) -> int:
        notifications = list(
            db.scalars(
                select(Notification).where(Notification.user_id == user_id, Notification.is_read.is_(False))
            )
        )
        for item in notifications:
            item.is_read = True
            item.read_at = utcnow()
        db.commit()
        return len(notifications)

    @staticmethod
    def unread_summary(db: Session, user_id: int) -> dict:
        total = db.scalar(
            select(func.count(Notification.id)).where(Notification.user_id == user_id, Notification.is_read.is_(False))
        ) or 0

        rows = db.execute(
            select(
                Notification.event_type,
                func.sum(case((Notification.is_read.is_(False), 1), else_=0)),
            )
            .where(Notification.user_id == user_id)
            .group_by(Notification.event_type)
        ).all()
        by_event = {
            (row[0].value if hasattr(row[0], "value") else str(row[0])): int(row[1] or 0)
            for row in rows
        }
        return {"total": int(total), "by_event": by_event}
