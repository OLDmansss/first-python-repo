import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import get_settings
from app.tasks.sla_checker import run_sla_scan


logger = logging.getLogger(__name__)
scheduler: BackgroundScheduler | None = None


def start_scheduler() -> None:
    global scheduler

    settings = get_settings()
    if not settings.scheduler_enabled:
        logger.info("Scheduler is disabled by configuration")
        return

    if scheduler is not None:
        logger.info("Scheduler already started")
        return

    scheduler = BackgroundScheduler(timezone=settings.scheduler_timezone)
    scheduler.add_job(
        run_sla_scan,
        trigger="interval",
        minutes=settings.sla_scan_interval_minutes,
        id="sla_scan",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started with SLA scan interval %s min", settings.sla_scan_interval_minutes)


def stop_scheduler() -> None:
    global scheduler
    if scheduler is None:
        return

    scheduler.shutdown(wait=False)
    scheduler = None
    logger.info("Scheduler stopped")
