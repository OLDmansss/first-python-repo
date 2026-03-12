# Acceptance Checklist

This checklist validates the repository as a publishable backend portfolio project.

## Architecture and Layering

- [x] Clear layered structure: router -> service -> model -> schema
- [x] Router layer avoids heavy business logic
- [x] Service layer owns workflow/state/permission logic
- [x] SQLAlchemy models separated by domain files
- [x] Pydantic schemas separated by domain files

## Authentication and RBAC

- [x] Register and login endpoints implemented
- [x] JWT generation and parsing implemented
- [x] Password hashing via passlib+bcrypt
- [x] Current-user dependency and role guard implemented
- [x] Role set includes customer/customer_service/engineer/admin

## Device and Ticket Domain

- [x] Device CRUD + owner binding implemented
- [x] Ticket CRUD + my-ticket query implemented
- [x] Ticket list supports pagination and filtering
- [x] Ticket status machine with illegal-transition blocking
- [x] Every transition writes a ticket_records entry

## Notification / Attachment / SLA

- [x] Notification create/list/read/read-all implemented
- [x] Attachment upload and ticket binding implemented
- [x] SLA rule model available
- [x] APScheduler task scans SLA timeout periodically
- [x] Timeout notifications generated with dedup guard

## Engineering Assets

- [x] `.env.example` complete (DB/JWT/Redis/scheduler)
- [x] `requirements.txt` covers runtime + test dependencies
- [x] `Dockerfile` and `docker-compose.yml` available
- [x] Alembic baseline files available
- [x] Seed script initializes roles/users/SLA defaults
- [x] `Makefile` includes install/dev/run/test/migrate/seed/docker tasks

## Documentation

- [x] `README.md` contains project intro/startup/deploy/env/API overview
- [x] `docs/architecture.md` explains layered design and workflow
- [x] `docs/database-design.md` explains schema and relationships
- [x] `docs/api-overview.md` lists endpoint groups
- [x] `docs/api-examples.md` includes example requests

## Tests

- [x] Auth tests present and passing
- [x] Device tests present and passing
- [x] Ticket workflow tests present and passing
- [x] Dashboard permission tests present and passing
- [x] `python -m pytest -q` passes
