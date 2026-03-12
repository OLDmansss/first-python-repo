from fastapi import APIRouter

from app.api.routers import auth, dashboard, devices, notifications, ticket_flow, tickets, upload, users


api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(devices.router, prefix="/devices", tags=["devices"])
api_router.include_router(tickets.router, prefix="/tickets", tags=["tickets"])
api_router.include_router(ticket_flow.router, prefix="/tickets", tags=["ticket-flow"])
api_router.include_router(upload.router, prefix="/upload", tags=["upload"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
