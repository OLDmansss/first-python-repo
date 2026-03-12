from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import get_settings
from app.core.exceptions import BusinessException


ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def save_upload_file(file: UploadFile) -> tuple[str, str, str]:
    settings = get_settings()
    extension = Path(file.filename or "").suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise BusinessException("Only image uploads are supported", code=4221)
    filename = f"{uuid4().hex}{extension}"
    target = settings.upload_dir / filename
    with target.open("wb") as buffer:
        buffer.write(file.file.read())
    return filename, str(target), f"{settings.static_url_prefix}/{filename}"
