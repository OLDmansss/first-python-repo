from datetime import date, timedelta

from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.core.redis import redis_get_json, redis_set_json
from app.models.ticket import Ticket
from app.models.ticket_comment import TicketComment
from app.models.user import User
from app.utils.enums import RoleType, TicketStatus


class DashboardService:
    @staticmethod
    def overview(db: Session) -> dict:
        cache_key = f"dashboard:overview:{date.today().isoformat()}"
        cached = redis_get_json(cache_key)
        if cached:
            return cached

        total_tickets = db.scalar(select(func.count(Ticket.id))) or 0
        today_new_tickets = db.scalar(
            select(func.count(Ticket.id)).where(func.date(Ticket.created_at) == date.today())
        ) or 0
        pending_tickets = db.scalar(
            select(func.count(Ticket.id)).where(Ticket.status.in_([TicketStatus.PENDING_ACCEPT, TicketStatus.PENDING_ASSIGN]))
        ) or 0
        processing_tickets = db.scalar(
            select(func.count(Ticket.id)).where(Ticket.status == TicketStatus.PROCESSING)
        ) or 0

        avg_process_hours = db.scalar(
            select(
                func.coalesce(
                    func.avg(func.extract("epoch", Ticket.finished_at - Ticket.created_at) / 3600),
                    0,
                )
            ).where(Ticket.finished_at.is_not(None))
        ) or 0

        avg_score = db.scalar(select(func.coalesce(func.avg(TicketComment.score), 0))) or 0

        data = {
            "total_tickets": int(total_tickets),
            "today_new_tickets": int(today_new_tickets),
            "pending_tickets": int(pending_tickets),
            "processing_tickets": int(processing_tickets),
            "avg_process_hours": round(float(avg_process_hours), 2),
            "avg_satisfaction_score": round(float(avg_score), 2),
        }
        redis_set_json(cache_key, data, ttl_seconds=60)
        return data

    @staticmethod
    def ticket_status_stats(db: Session) -> list[dict]:
        rows = db.execute(select(Ticket.status, func.count(Ticket.id)).group_by(Ticket.status)).all()
        return [{"name": row[0].value if hasattr(row[0], "value") else row[0], "value": int(row[1])} for row in rows]

    @staticmethod
    def ticket_type_stats(db: Session) -> list[dict]:
        rows = db.execute(select(Ticket.ticket_type, func.count(Ticket.id)).group_by(Ticket.ticket_type)).all()
        return [{"name": row[0].value if hasattr(row[0], "value") else row[0], "value": int(row[1])} for row in rows]

    @staticmethod
    def engineer_rank(db: Session, days: int = 30) -> list[dict]:
        since = date.today() - timedelta(days=days)
        rows = db.execute(
            select(User.id, User.username, func.count(Ticket.id).label("handled_count"))
            .join(Ticket, Ticket.assigned_engineer_id == User.id)
            .where(
                and_(
                    User.role.has(name=RoleType.ENGINEER.value),
                    Ticket.status.in_([TicketStatus.COMPLETED, TicketStatus.CLOSED]),
                    func.date(Ticket.created_at) >= since,
                )
            )
            .group_by(User.id, User.username)
            .order_by(func.count(Ticket.id).desc())
            .limit(20)
        ).all()
        return [
            {"engineer_id": int(row[0]), "engineer_name": row[1], "handled_count": int(row[2])}
            for row in rows
        ]

    @staticmethod
    def ticket_time_metrics(db: Session) -> dict:
        accept_hours = db.scalar(
            select(
                func.coalesce(
                    func.avg(func.extract("epoch", Ticket.accepted_at - Ticket.created_at) / 3600),
                    0,
                )
            ).where(Ticket.accepted_at.is_not(None))
        ) or 0

        finish_hours = db.scalar(
            select(
                func.coalesce(
                    func.avg(func.extract("epoch", Ticket.finished_at - Ticket.accepted_at) / 3600),
                    0,
                )
            ).where(Ticket.finished_at.is_not(None), Ticket.accepted_at.is_not(None))
        ) or 0

        return {
            "avg_accept_hours": round(float(accept_hours), 2),
            "avg_finish_hours": round(float(finish_hours), 2),
        }
