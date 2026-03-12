from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.sla_rule import SlaRule
from app.models.ticket import Ticket
from app.services.notification_service import NotificationService
from app.utils.enums import NotificationEvent, TicketPriority, TicketStatus
from app.utils.time_utils import utcnow


class SlaService:
    @staticmethod
    def list_rules(db: Session) -> list[SlaRule]:
        return list(db.scalars(select(SlaRule).where(SlaRule.is_active.is_(True)).order_by(SlaRule.id.asc())))

    @staticmethod
    def match_rule(db: Session, ticket: Ticket) -> SlaRule | None:
        """Pick the most specific active SLA rule.

        Priority + ticket_type rule is preferred over priority-only rule.
        """
        rules = SlaService.list_rules(db)
        exact = [
            rule
            for rule in rules
            if rule.priority == ticket.priority and (rule.ticket_type is None or rule.ticket_type == ticket.ticket_type)
        ]
        if not exact:
            return None

        exact.sort(key=lambda r: 0 if r.ticket_type is not None else 1)
        return exact[0]

    @staticmethod
    def response_deadline(ticket: Ticket, rule: SlaRule | None) -> object:
        hours = 2 if ticket.priority == TicketPriority.URGENT else 24
        if rule:
            hours = rule.response_hours
        return ticket.created_at + timedelta(hours=hours)

    @staticmethod
    def resolve_deadline(ticket: Ticket, rule: SlaRule | None) -> object:
        hours = 8 if ticket.priority == TicketPriority.URGENT else 48
        if rule:
            hours = rule.resolve_hours
        return ticket.created_at + timedelta(hours=hours)

    @staticmethod
    def is_response_timeout(db: Session, ticket: Ticket) -> bool:
        if ticket.status in {TicketStatus.COMPLETED, TicketStatus.CLOSED, TicketStatus.CANCELLED}:
            return False
        rule = SlaService.match_rule(db, ticket)
        deadline = SlaService.response_deadline(ticket, rule)
        if ticket.accepted_at:
            return ticket.accepted_at > deadline
        return utcnow() > deadline

    @staticmethod
    def is_resolve_timeout(db: Session, ticket: Ticket) -> bool:
        if ticket.status in {TicketStatus.CANCELLED}:
            return False
        rule = SlaService.match_rule(db, ticket)
        deadline = SlaService.resolve_deadline(ticket, rule)
        if ticket.finished_at:
            return ticket.finished_at > deadline
        return utcnow() > deadline and ticket.status not in {TicketStatus.COMPLETED, TicketStatus.CLOSED}

    @staticmethod
    def _has_existing_timeout_notice(db: Session, ticket_id: int, user_id: int) -> bool:
        from app.models.notification import Notification

        existing = db.scalar(
            select(Notification.id).where(
                Notification.user_id == user_id,
                Notification.related_ticket_id == ticket_id,
                Notification.event_type == NotificationEvent.TICKET_SLA_TIMEOUT,
            )
        )
        return bool(existing)

    @staticmethod
    def scan_timeout_tickets(db: Session) -> int:
        count = 0
        open_tickets = list(
            db.scalars(
                select(Ticket).where(Ticket.status.not_in([TicketStatus.COMPLETED, TicketStatus.CLOSED, TicketStatus.CANCELLED]))
            )
        )

        for ticket in open_tickets:
            response_timeout = SlaService.is_response_timeout(db, ticket)
            resolve_timeout = SlaService.is_resolve_timeout(db, ticket)
            if not response_timeout and not resolve_timeout:
                continue

            if SlaService._has_existing_timeout_notice(db, ticket.id, ticket.customer_id):
                continue

            timeout_type = "response" if response_timeout else "resolution"
            NotificationService.create_notification(
                db,
                ticket.customer_id,
                title="Ticket SLA timeout",
                content=f"Ticket {ticket.ticket_no} exceeded {timeout_type} SLA.",
                event_type=NotificationEvent.TICKET_SLA_TIMEOUT,
                related_ticket_id=ticket.id,
            )
            count += 1

        db.commit()
        return count
