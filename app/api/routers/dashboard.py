from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import DbSession, require_roles
from app.core.response import success_response
from app.services.dashboard_service import DashboardService
from app.utils.enums import RoleType


router = APIRouter()


@router.get('/overview')
def overview(db: DbSession, _: Annotated[object, Depends(require_roles(RoleType.ADMIN.value, RoleType.CUSTOMER_SERVICE.value))]):
    return success_response(DashboardService.overview(db))


@router.get('/ticket-status')
def ticket_status(db: DbSession, _: Annotated[object, Depends(require_roles(RoleType.ADMIN.value, RoleType.CUSTOMER_SERVICE.value))]):
    return success_response(DashboardService.ticket_status_stats(db))


@router.get('/ticket-type')
def ticket_type(db: DbSession, _: Annotated[object, Depends(require_roles(RoleType.ADMIN.value, RoleType.CUSTOMER_SERVICE.value))]):
    return success_response(DashboardService.ticket_type_stats(db))


@router.get('/engineer-rank')
def engineer_rank(
    db: DbSession,
    _: Annotated[object, Depends(require_roles(RoleType.ADMIN.value, RoleType.CUSTOMER_SERVICE.value))],
    days: int = Query(30, ge=1, le=365),
):
    return success_response(DashboardService.engineer_rank(db, days=days))


@router.get('/ticket-time')
def ticket_time(db: DbSession, _: Annotated[object, Depends(require_roles(RoleType.ADMIN.value, RoleType.CUSTOMER_SERVICE.value))]):
    return success_response(DashboardService.ticket_time_metrics(db))
