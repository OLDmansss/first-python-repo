from fastapi import APIRouter, Depends, File, UploadFile

from app.api.deps import DbSession, get_current_user
from app.core.response import success_response
from app.services.ticket_service import TicketService
from app.utils.file_handler import save_upload_file


router = APIRouter()


@router.post('')
def upload(ticket_id: int, db: DbSession, current_user=Depends(get_current_user), file: UploadFile = File(...)):
    filename, file_path, file_url = save_upload_file(file)
    attachment = TicketService.add_attachment(db, ticket_id, current_user, filename, file_path, file_url, file.content_type or 'application/octet-stream')
    return success_response({'id': attachment.id, 'file_url': attachment.file_url})
