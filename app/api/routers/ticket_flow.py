from fastapi import APIRouter, Depends

from app.api.deps import DbSession, get_current_user
from app.core.response import success_response
from app.schemas.ticket import TicketActionRequest, TicketAssignRequest
from app.services.ticket_flow_service import TicketFlowService


router = APIRouter()


@router.post('/{ticket_id}/accept')
def accept_ticket(ticket_id: int, payload: TicketActionRequest, db: DbSession, current_user=Depends(get_current_user)):
    ticket = TicketFlowService.accept(db, ticket_id, current_user, payload)
    return success_response({'id': ticket.id, 'status': ticket.status.value})


@router.post('/{ticket_id}/assign')
def assign_ticket(ticket_id: int, payload: TicketAssignRequest, db: DbSession, current_user=Depends(get_current_user)):
    ticket = TicketFlowService.assign(db, ticket_id, current_user, payload)
    return success_response({'id': ticket.id, 'assigned_engineer_id': ticket.assigned_engineer_id, 'status': ticket.status.value})


@router.post('/{ticket_id}/take')
def take_ticket(ticket_id: int, payload: TicketActionRequest, db: DbSession, current_user=Depends(get_current_user)):
    ticket = TicketFlowService.take(db, ticket_id, current_user, payload)
    return success_response({'id': ticket.id, 'status': ticket.status.value, 'accepted_at': ticket.accepted_at.isoformat() if ticket.accepted_at else None})


@router.post('/{ticket_id}/finish')
def finish_ticket(ticket_id: int, payload: TicketActionRequest, db: DbSession, current_user=Depends(get_current_user)):
    ticket = TicketFlowService.finish(db, ticket_id, current_user, payload)
    return success_response({'id': ticket.id, 'status': ticket.status.value})


@router.post('/{ticket_id}/confirm')
def confirm_ticket(ticket_id: int, payload: TicketActionRequest, db: DbSession, current_user=Depends(get_current_user)):
    ticket = TicketFlowService.confirm(db, ticket_id, current_user, payload)
    return success_response({'id': ticket.id, 'status': ticket.status.value})


@router.post('/{ticket_id}/reopen')
def reopen_ticket(ticket_id: int, payload: TicketActionRequest, db: DbSession, current_user=Depends(get_current_user)):
    ticket = TicketFlowService.reopen(db, ticket_id, current_user, payload)
    return success_response({'id': ticket.id, 'status': ticket.status.value})
