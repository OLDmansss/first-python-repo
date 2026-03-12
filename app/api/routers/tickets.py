from fastapi import APIRouter, Depends, File, Query, UploadFile

from app.api.deps import DbSession, get_current_user
from app.core.exceptions import PermissionDenied
from app.core.response import success_response
from app.schemas.record import TicketRecordCreateRequest
from app.schemas.ticket import TicketActionRequest, TicketCommentRequest, TicketCreateRequest, TicketUpdateRequest
from app.services.ticket_service import TicketService
from app.utils.enums import RoleType, TicketPriority, TicketStatus, TicketType
from app.utils.file_handler import save_upload_file


router = APIRouter()


@router.post('')
def create_ticket(payload: TicketCreateRequest, db: DbSession, current_user=Depends(get_current_user)):
    ticket = TicketService.create_ticket(db, payload, current_user)
    return success_response({'id': ticket.id, 'ticket_no': ticket.ticket_no, 'status': ticket.status.value})


@router.get('')
def list_tickets(
    db: DbSession,
    current_user=Depends(get_current_user),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    keyword: str | None = None,
    status: TicketStatus | None = None,
    ticket_type: TicketType | None = None,
    priority: TicketPriority | None = None,
    customer_id: int | None = None,
    assigned_engineer_id: int | None = None,
):
    result = TicketService.list_tickets(
        db,
        actor=current_user,
        page=page,
        page_size=page_size,
        keyword=keyword,
        status=status,
        ticket_type=ticket_type.value if ticket_type else None,
        priority=priority.value if priority else None,
        customer_id=customer_id,
        assigned_engineer_id=assigned_engineer_id,
    )
    return success_response({
        'items': [
            {
                'id': ticket.id,
                'ticket_no': ticket.ticket_no,
                'title': ticket.title,
                'status': ticket.status.value,
                'priority': ticket.priority.value,
                'ticket_type': ticket.ticket_type.value,
                'customer_id': ticket.customer_id,
                'assigned_engineer_id': ticket.assigned_engineer_id,
                'created_at': ticket.created_at.isoformat() if ticket.created_at else None,
            }
            for ticket in result['items']
        ],
        'total': result['total'],
        'page': result['page'],
        'page_size': result['page_size'],
    })


@router.get('/my')
def my_tickets(db: DbSession, current_user=Depends(get_current_user), page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100)):
    result = TicketService.list_tickets(db, actor=current_user, page=page, page_size=page_size)
    return success_response({
        'items': [{'id': t.id, 'ticket_no': t.ticket_no, 'title': t.title, 'status': t.status.value} for t in result['items']],
        'total': result['total'],
        'page': result['page'],
        'page_size': result['page_size'],
    })


@router.get('/{ticket_id}')
def get_ticket(ticket_id: int, db: DbSession, current_user=Depends(get_current_user)):
    ticket = TicketService.get_ticket(db, ticket_id)
    if current_user.role.name == RoleType.CUSTOMER.value and ticket.customer_id != current_user.id:
        raise PermissionDenied()
    if current_user.role.name == RoleType.ENGINEER.value and ticket.assigned_engineer_id != current_user.id:
        raise PermissionDenied()

    return success_response({
        'id': ticket.id,
        'ticket_no': ticket.ticket_no,
        'title': ticket.title,
        'description': ticket.description,
        'ticket_type': ticket.ticket_type.value,
        'priority': ticket.priority.value,
        'status': ticket.status.value,
        'customer_id': ticket.customer_id,
        'device_id': ticket.device_id,
        'assigned_engineer_id': ticket.assigned_engineer_id,
        'created_at': ticket.created_at.isoformat() if ticket.created_at else None,
        'accepted_at': ticket.accepted_at.isoformat() if ticket.accepted_at else None,
        'finished_at': ticket.finished_at.isoformat() if ticket.finished_at else None,
        'closed_at': ticket.closed_at.isoformat() if ticket.closed_at else None,
        'records': [
            {
                'id': record.id,
                'action': record.action.value,
                'from_status': record.from_status.value if record.from_status else None,
                'to_status': record.to_status.value if record.to_status else None,
                'content': record.content,
                'created_at': record.created_at.isoformat() if record.created_at else None,
            }
            for record in ticket.records
        ],
    })


@router.put('/{ticket_id}')
def update_ticket(ticket_id: int, payload: TicketUpdateRequest, db: DbSession, current_user=Depends(get_current_user)):
    ticket = TicketService.update_ticket(db, ticket_id, payload, current_user)
    return success_response({'id': ticket.id, 'ticket_no': ticket.ticket_no, 'status': ticket.status.value})


@router.post('/{ticket_id}/cancel')
def cancel_ticket(ticket_id: int, payload: TicketActionRequest, db: DbSession, current_user=Depends(get_current_user)):
    ticket = TicketService.cancel_ticket(db, ticket_id, current_user, payload)
    return success_response({'id': ticket.id, 'status': ticket.status.value})


@router.post('/{ticket_id}/records')
def add_record(ticket_id: int, payload: TicketRecordCreateRequest, db: DbSession, current_user=Depends(get_current_user)):
    record = TicketService.add_record(db, ticket_id, current_user, payload)
    return success_response({'id': record.id, 'action': record.action.value})


@router.get('/{ticket_id}/records')
def list_records(ticket_id: int, db: DbSession, current_user=Depends(get_current_user)):
    records = TicketService.list_records(db, ticket_id, current_user)
    return success_response([
        {
            'id': record.id,
            'operator_id': record.operator_id,
            'action': record.action.value,
            'from_status': record.from_status.value if record.from_status else None,
            'to_status': record.to_status.value if record.to_status else None,
            'content': record.content,
            'created_at': record.created_at.isoformat() if record.created_at else None,
        }
        for record in records
    ])


@router.post('/{ticket_id}/comment')
def create_comment(ticket_id: int, payload: TicketCommentRequest, db: DbSession, current_user=Depends(get_current_user)):
    comment = TicketService.create_comment(db, ticket_id, current_user, payload)
    return success_response({'id': comment.id, 'score': comment.score})


@router.get('/{ticket_id}/attachments')
def list_attachments(ticket_id: int, db: DbSession, current_user=Depends(get_current_user)):
    attachments = TicketService.list_attachments(db, ticket_id, current_user)
    return success_response([
        {
            'id': attachment.id,
            'file_name': attachment.file_name,
            'file_url': attachment.file_url,
            'content_type': attachment.content_type,
        }
        for attachment in attachments
    ])


@router.post('/{ticket_id}/attachments')
def upload_attachment(ticket_id: int, db: DbSession, current_user=Depends(get_current_user), file: UploadFile = File(...)):
    filename, file_path, file_url = save_upload_file(file)
    attachment = TicketService.add_attachment(db, ticket_id, current_user, filename, file_path, file_url, file.content_type or 'application/octet-stream')
    return success_response({'id': attachment.id, 'file_url': attachment.file_url})
