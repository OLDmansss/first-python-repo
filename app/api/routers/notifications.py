from fastapi import APIRouter, Depends, Query

from app.api.deps import DbSession, get_current_user
from app.core.response import success_response
from app.services.notification_service import NotificationService
from app.utils.enums import NotificationEvent


router = APIRouter()


@router.get('')
def list_notifications(
    db: DbSession,
    current_user=Depends(get_current_user),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_read: bool | None = None,
    event_type: NotificationEvent | None = None,
):
    result = NotificationService.list_notifications(
        db,
        user_id=current_user.id,
        page=page,
        page_size=page_size,
        is_read=is_read,
        event_type=event_type,
    )
    return success_response({
        'items': [
            {
                'id': item.id,
                'title': item.title,
                'content': item.content,
                'event_type': item.event_type.value,
                'is_read': item.is_read,
                'related_ticket_id': item.related_ticket_id,
                'created_at': item.created_at.isoformat() if item.created_at else None,
                'read_at': item.read_at.isoformat() if item.read_at else None,
            }
            for item in result['items']
        ],
        'total': result['total'],
        'page': result['page'],
        'page_size': result['page_size'],
    })


@router.get('/summary')
def summary(db: DbSession, current_user=Depends(get_current_user)):
    return success_response(NotificationService.unread_summary(db, current_user.id))


@router.post('/{notification_id}/read')
def mark_read(notification_id: int, db: DbSession, current_user=Depends(get_current_user)):
    notification = NotificationService.mark_read(db, notification_id, current_user.id)
    return success_response({'id': notification.id, 'is_read': notification.is_read})


@router.post('/read-all')
def mark_all_read(db: DbSession, current_user=Depends(get_current_user)):
    count = NotificationService.mark_all_read(db, current_user.id)
    return success_response({'updated': count})
