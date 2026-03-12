# smart-ticket-system

Smart Ticket System is a portfolio-ready Python backend that simulates a real enterprise after-sales ticket operation lifecycle.

It is built with FastAPI + SQLAlchemy and includes RBAC, ticket workflow state machine, operation records, notifications, SLA scan, dashboard statistics, migration, seed data, and Docker deployment.

## Business Workflow

Customer submits ticket -> customer service accepts -> customer service assigns engineer -> engineer takes and processes -> engineer finishes -> customer confirms -> customer rates -> scheduler scans SLA timeout.

## Core Features

- JWT authentication and role-based authorization
- Roles: `customer`, `customer_service`, `engineer`, `admin`
- Device management and owner binding
- Ticket CRUD and full lifecycle state machine
- Ticket operation records (`ticket_records`)
- Attachment upload and binding (`ticket_attachments`)
- One-time ticket comment (`ticket_comments`)
- In-app notifications (`notifications`)
- SLA rule matching and periodic timeout scan (`sla_rules`)
- Dashboard metrics APIs for operation analysis
- Redis-backed short-term cache for dashboard overview

## Tech Stack

- Python 3.12+
- FastAPI
- SQLAlchemy 2.x
- Pydantic v2
- Alembic
- PostgreSQL
- Redis
- APScheduler
- Docker / Docker Compose
- pytest

## Project Structure

```text
smart-ticket-system/
  app/
    main.py
    core/
      config.py
      database.py
      security.py
      exceptions.py
      response.py
      logger.py
    models/
      role.py
      user.py
      device.py
      ticket.py
      ticket_record.py
      ticket_attachment.py
      ticket_comment.py
      notification.py
      sla_rule.py
    schemas/
      common.py
      auth.py
      user.py
      device.py
      ticket.py
      record.py
      notification.py
      dashboard.py
    api/
      deps.py
      router.py
      routers/
        auth.py
        users.py
        devices.py
        tickets.py
        upload.py
        notifications.py
        dashboard.py
    services/
      auth_service.py
      user_service.py
      device_service.py
      ticket_service.py
      notification_service.py
      sla_service.py
      dashboard_service.py
    tasks/
      scheduler.py
      sla_checker.py
    utils/
      enums.py
      ticket_no.py
      file_handler.py
      time_utils.py
    seed/
      seed_data.py
  alembic/
  docs/
    architecture.md
    database-design.md
    api-overview.md
  tests/
    conftest.py
    test_auth.py
    test_devices.py
    test_tickets.py
    test_dashboard.py
  uploads/
  .env.example
  alembic.ini
  Dockerfile
  docker-compose.yml
  Makefile
  requirements.txt
```

## Role and Permission Model

### customer

- create ticket
- view own tickets
- cancel own unprocessed tickets
- confirm/reopen own tickets
- create comment
- upload and view own ticket attachments
- view own notifications

### customer_service

- accept ticket
- assign engineer
- view global tickets
- rebind device owner (supported endpoint)
- access dashboard

### engineer

- view assigned tickets
- take ticket
- add progress record
- finish ticket
- view own notifications

### admin

- full platform permissions
- manage users and roles
- manage devices globally
- access all dashboard metrics

## Ticket Status and State Machine

Statuses:

- `pending_accept`
- `pending_assign`
- `processing`
- `pending_confirm`
- `completed`
- `closed`
- `cancelled`

Actions:

- `accept`: pending_accept -> pending_assign
- `assign`: pending_assign -> processing
- `take`: processing -> processing
- `finish`: processing -> pending_confirm
- `confirm`: pending_confirm -> completed
- `reopen`: pending_confirm/completed -> processing
- `cancel`: pending_accept/pending_assign -> cancelled

Every action inserts one `ticket_records` row.

## Unified Response

All APIs return:

```json
{
  "code": 0,
  "message": "success",
  "data": {}
}
```

## Quick Start (Local)

### 1. Create environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure env

```bash
copy .env.example .env
```

### 4. Run migration and seed

```bash
alembic upgrade head
python -m app.seed.seed_data
```

### 5. Start service

```bash
uvicorn app.main:app --reload
```

Open docs:

- Swagger: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Docker Deployment

```bash
docker compose up --build -d
```

Container startup command includes:

1. `alembic upgrade head`
2. `python -m app.seed.seed_data`
3. `uvicorn app.main:app --host 0.0.0.0 --port 8000`

## Environment Variables

See `.env.example`.

Key items:

- `APP_NAME`
- `APP_ENV`
- `APP_DEBUG`
- `API_PREFIX`
- `SECRET_KEY`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `DATABASE_URL`
- `REDIS_URL`
- `UPLOAD_DIR`
- `STATIC_URL_PREFIX`
- `LOG_LEVEL`
- `SCHEDULER_ENABLED`
- `SCHEDULER_TIMEZONE`
- `SLA_SCAN_INTERVAL_MINUTES`

## Database Migration

```bash
alembic upgrade head
```

Create a new migration (if schema changed):

```bash
alembic revision --autogenerate -m "describe-change"
```

## Seed Data

```bash
python -m app.seed.seed_data
```

Default users:

- `admin / Admin123!`
- `service01 / Service123!`
- `engineer01 / Engineer123!`
- `customer01 / Customer123!`

## Makefile Commands

- `make install`: install dependencies
- `make dev`: run uvicorn with reload
- `make run`: run uvicorn in normal mode
- `make test`: run tests
- `make lint`: compile check
- `make migrate`: run migrations
- `make seed`: run seed script
- `make docker-up`: start Docker stack
- `make docker-down`: stop Docker stack

## API Quick List

Auth:

- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/change-password`

Users:

- `GET /api/users/me`
- `GET /api/users`
- `GET /api/users/{id}`
- `PUT /api/users/{id}`
- `PATCH /api/users/{id}/role`

Devices:

- `POST /api/devices`
- `GET /api/devices`
- `GET /api/devices/{id}`
- `PUT /api/devices/{id}`
- `PATCH /api/devices/{id}/bind`

Tickets:

- `POST /api/tickets`
- `GET /api/tickets`
- `GET /api/tickets/my`
- `GET /api/tickets/{id}`
- `PUT /api/tickets/{id}`
- `POST /api/tickets/{id}/cancel`
- `POST /api/tickets/{id}/accept`
- `POST /api/tickets/{id}/assign`
- `POST /api/tickets/{id}/take`
- `POST /api/tickets/{id}/finish`
- `POST /api/tickets/{id}/confirm`
- `POST /api/tickets/{id}/reopen`
- `POST /api/tickets/{id}/records`
- `GET /api/tickets/{id}/records`
- `POST /api/tickets/{id}/comment`
- `GET /api/tickets/{id}/attachments`
- `POST /api/tickets/{id}/attachments`

Notifications:

- `GET /api/notifications`
- `GET /api/notifications/summary`
- `POST /api/notifications/{id}/read`
- `POST /api/notifications/read-all`

Dashboard:

- `GET /api/dashboard/overview`
- `GET /api/dashboard/ticket-status`
- `GET /api/dashboard/ticket-type`
- `GET /api/dashboard/engineer-rank`
- `GET /api/dashboard/ticket-time`


## Project Docs

- docs/architecture.md
- docs/database-design.md
- docs/api-overview.md
- docs/api-examples.md
- docs/acceptance-checklist.md`n- docs/roadmap.md

## Testing

Run all tests:

```bash
pytest -q
```

Implemented suites:

- auth tests
- device tests
- ticket workflow tests
- dashboard permission tests

## SLA Design

- SLA rules stored in `sla_rules`
- scheduler triggers periodic scan
- timeout notification dedup by `(user_id, ticket_id, event_type)` check
- both response and resolution timeout paths are considered

## Extension Suggestions

1. Add OpenAPI example payloads and response samples for all endpoints.
2. Add CI pipeline for lint + test + migration validation.
3. Replace background scheduler with distributed worker (Celery) in multi-instance deployment.
4. Add operation audit middleware and request-id tracing.
5. Add websocket or webhook channel for real-time notifications.


