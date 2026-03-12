from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.models.user import User
from app.schemas.ticket import TicketActionRequest, TicketAssignRequest
from app.services.ticket_service import TicketService


class TicketFlowService:
    """Workflow-only service wrapper.

    Keep transition APIs isolated from ticket CRUD API surface.
    """

    @staticmethod
    def accept(db: Session, ticket_id: int, actor: User, payload: TicketActionRequest) -> Ticket:
        return TicketService.accept_ticket(db, ticket_id, actor, payload)

    @staticmethod
    def assign(db: Session, ticket_id: int, actor: User, payload: TicketAssignRequest) -> Ticket:
        return TicketService.assign_ticket(db, ticket_id, actor, payload)

    @staticmethod
    def take(db: Session, ticket_id: int, actor: User, payload: TicketActionRequest) -> Ticket:
        return TicketService.take_ticket(db, ticket_id, actor, payload)

    @staticmethod
    def finish(db: Session, ticket_id: int, actor: User, payload: TicketActionRequest) -> Ticket:
        return TicketService.finish_ticket(db, ticket_id, actor, payload)

    @staticmethod
    def confirm(db: Session, ticket_id: int, actor: User, payload: TicketActionRequest) -> Ticket:
        return TicketService.confirm_ticket(db, ticket_id, actor, payload)

    @staticmethod
    def reopen(db: Session, ticket_id: int, actor: User, payload: TicketActionRequest) -> Ticket:
        return TicketService.reopen_ticket(db, ticket_id, actor, payload)
