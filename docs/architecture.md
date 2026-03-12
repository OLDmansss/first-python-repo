# Architecture

## 1. Project Goal

`smart-ticket-system` is a backend-only service that simulates the full after-sales operation lifecycle used in enterprise support teams.

Core workflow:

1. Customer creates a ticket.
2. Customer service accepts and dispatches the ticket.
3. Engineer takes and processes work.
4. Customer confirms completion or reopens ticket.
5. Customer leaves comment.
6. System scans SLA and creates timeout notifications.

This repository is designed for:

- portfolio showcase
- fast local startup
- realistic service-layer business flow
- extensible architecture

## 2. Layered Design

### `app/api`

Responsibilities:

- Route definition and HTTP mapping
- Input validation delegation to schema models
- Authentication dependencies
- Calling service layer only

Rules:

- No heavy business logic
- No database transaction logic

### `app/services`

Responsibilities:

- Business orchestration
- State transition validation
- Permission checks
- Transaction boundaries
- Notification trigger

### `app/models`

Responsibilities:

- SQLAlchemy ORM entities
- Table mapping
- Relationship mapping

### `app/schemas`

Responsibilities:

- API request validation
- API response contracts
- Query parameter contracts

### `app/core`

Responsibilities:

- settings and environment parsing
- DB session factory
- Redis client and cache helper
- JWT and password hashing
- exception definitions
- uniform response wrapper

### `app/tasks`

Responsibilities:

- scheduler startup and shutdown
- periodic SLA scan dispatch

### `app/seed`

Responsibilities:

- initialize roles
- initialize default users
- initialize default SLA rules

## 3. Request Lifecycle

1. Request reaches FastAPI router.
2. Dependency `get_current_user` decodes JWT.
3. Router validates request body using schema.
4. Router invokes service method.
5. Service validates role and state.
6. Service writes ticket/record/notification.
7. Router wraps result into unified response:

```json
{
  "code": 0,
  "message": "success",
  "data": {}
}
```

## 4. Ticket State Machine

State set:

- `pending_accept`
- `pending_assign`
- `processing`
- `pending_confirm`
- `completed`
- `closed`
- `cancelled`

Action map:

- `accept`: `pending_accept -> pending_assign`
- `assign`: `pending_assign -> processing`
- `take`: `processing -> processing` (timestamp update)
- `finish`: `processing -> pending_confirm`
- `confirm`: `pending_confirm -> completed`
- `reopen`: `pending_confirm/completed -> processing`
- `cancel`: `pending_accept/pending_assign -> cancelled`

Every action writes one `ticket_records` entry.

## 5. RBAC Model

Roles:

- `customer`
- `customer_service`
- `engineer`
- `admin`

Examples:

- Customer can create own tickets and confirm/reopen/comment.
- Customer service can accept/assign.
- Engineer can take/finish and write progress records.
- Admin can bypass most restrictions.

## 6. Notification Strategy

Notification events:

- `ticket_created`
- `ticket_assigned`
- `ticket_updated`
- `ticket_finished`
- `ticket_pending_comment`
- `ticket_sla_timeout`

Triggered by service layer on key transitions.

## 7. Scheduler Design

Scheduler implementation uses APScheduler background mode.

At startup:

- register `sla_scan` interval job
- enforce `max_instances=1`
- use configurable timezone and interval

At shutdown:

- gracefully stop scheduler

## 8. Error Handling

`BusinessException` is converted to code/message response.

Categories:

- auth errors (`4010`, `4011`)
- permission errors (`4030`)
- not found (`4040`)
- generic business errors (`4000`)

## 9. Extensibility Plan

Potential next steps:

- permission table (`permissions`, `role_permissions`)
- webhook-based outbound notification
- operation audit middleware and request-id tracing
- Celery for distributed async jobs
- OpenTelemetry integration
- CI pipeline and quality gates
