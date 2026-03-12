from fastapi import APIRouter

from app.api.routers import auth, dashboard, devices, notifications, ticket_flow, tickets, upload, users

__all__ = [
    'auth',
    'dashboard',
    'devices',
    'notifications',
    'ticket_flow',
    'tickets',
    'upload',
    'users',
]
