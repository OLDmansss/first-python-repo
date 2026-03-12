import logging

from app.core.database import SessionLocal
from app.services.sla_service import SlaService


logger = logging.getLogger(__name__)


def run_sla_scan() -> None:
    db = SessionLocal()
    try:
        count = SlaService.scan_timeout_tickets(db)
        logger.info("SLA scan completed, created_timeout_notifications=%s", count)
    except Exception as exc:  # pragma: no cover
        logger.exception("SLA scan failed: %s", exc)
    finally:
        db.close()
