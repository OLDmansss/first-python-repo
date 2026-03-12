# Database Design

## 1. Database Choice

Default database engine is PostgreSQL.

Reasons:

- strong transaction consistency
- good indexing and aggregation support
- stable SQLAlchemy compatibility

## 2. Tables and Fields

## `roles`

- `id` (PK)
- `name` (unique)
- `description`

Indexes:

- `ix_roles_name` unique

## `users`

- `id` (PK)
- `username` (unique)
- `email` (unique)
- `phone` (nullable unique)
- `password_hash`
- `is_active`
- `role_id` (FK -> roles.id)
- `created_at`
- `updated_at`

Indexes:

- `ix_users_username`
- `ix_users_email`

## `devices`

- `id` (PK)
- `device_sn` (unique)
- `device_name`
- `model`
- `owner_user_id` (FK -> users.id)
- `purchase_date`
- `active_date`
- `warranty_expire_at`
- `online_status`
- `device_status`
- `created_at`
- `updated_at`

Indexes:

- `ix_devices_device_sn`

## `tickets`

- `id` (PK)
- `ticket_no` (unique)
- `title`
- `description`
- `ticket_type`
- `priority`
- `status`
- `customer_id` (FK -> users.id)
- `device_id` (FK -> devices.id)
- `assigned_engineer_id` (FK -> users.id)
- `accepted_at`
- `finished_at`
- `closed_at`
- `created_at`
- `updated_at`

Indexes:

- `ix_tickets_ticket_no`
- status/priority/customer/engineer indexes from ORM definitions

## `ticket_records`

- `id` (PK)
- `ticket_id` (FK -> tickets.id)
- `operator_id` (FK -> users.id)
- `action`
- `from_status`
- `to_status`
- `content`
- `created_at`
- `updated_at`

Purpose:

- operation audit trail
- timeline reconstruction
- transition compliance analysis

## `ticket_attachments`

- `id` (PK)
- `ticket_id` (FK -> tickets.id)
- `file_name`
- `file_path`
- `file_url`
- `content_type`
- `uploaded_by` (FK -> users.id)
- `created_at`
- `updated_at`

## `ticket_comments`

- `id` (PK)
- `ticket_id` (FK -> tickets.id)
- `user_id` (FK -> users.id)
- `score`
- `content`
- `is_resolved`
- `created_at`
- `updated_at`

Constraints:

- one comment per ticket: `uq_ticket_comment_ticket_id`

## `notifications`

- `id` (PK)
- `user_id` (FK -> users.id)
- `title`
- `content`
- `event_type`
- `is_read`
- `related_ticket_id` (FK -> tickets.id)
- `read_at`
- `created_at`
- `updated_at`

## `sla_rules`

- `id` (PK)
- `name` (unique)
- `priority`
- `ticket_type` (nullable)
- `response_hours`
- `resolve_hours`
- `is_active`
- `created_at`
- `updated_at`

## 3. SQL DDL (PostgreSQL)

```sql
CREATE TABLE roles (
  id SERIAL PRIMARY KEY,
  name VARCHAR(50) NOT NULL UNIQUE,
  description VARCHAR(255)
);

CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  email VARCHAR(100) NOT NULL UNIQUE,
  phone VARCHAR(20) UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  role_id INT NOT NULL REFERENCES roles(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE devices (
  id SERIAL PRIMARY KEY,
  device_sn VARCHAR(64) NOT NULL UNIQUE,
  device_name VARCHAR(100) NOT NULL,
  model VARCHAR(100) NOT NULL,
  owner_user_id INT REFERENCES users(id),
  purchase_date DATE,
  active_date DATE,
  warranty_expire_at TIMESTAMPTZ,
  online_status VARCHAR(20) NOT NULL,
  device_status VARCHAR(20) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE tickets (
  id SERIAL PRIMARY KEY,
  ticket_no VARCHAR(40) NOT NULL UNIQUE,
  title VARCHAR(200) NOT NULL,
  description TEXT NOT NULL,
  ticket_type VARCHAR(20) NOT NULL,
  priority VARCHAR(20) NOT NULL,
  status VARCHAR(20) NOT NULL,
  customer_id INT NOT NULL REFERENCES users(id),
  device_id INT REFERENCES devices(id),
  assigned_engineer_id INT REFERENCES users(id),
  accepted_at TIMESTAMPTZ,
  finished_at TIMESTAMPTZ,
  closed_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE ticket_records (
  id SERIAL PRIMARY KEY,
  ticket_id INT NOT NULL REFERENCES tickets(id),
  operator_id INT NOT NULL REFERENCES users(id),
  action VARCHAR(30) NOT NULL,
  from_status VARCHAR(20),
  to_status VARCHAR(20),
  content TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE ticket_attachments (
  id SERIAL PRIMARY KEY,
  ticket_id INT NOT NULL REFERENCES tickets(id),
  file_name VARCHAR(255) NOT NULL,
  file_path VARCHAR(500) NOT NULL,
  file_url VARCHAR(500) NOT NULL,
  content_type VARCHAR(100) NOT NULL,
  uploaded_by INT NOT NULL REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE ticket_comments (
  id SERIAL PRIMARY KEY,
  ticket_id INT NOT NULL REFERENCES tickets(id),
  user_id INT NOT NULL REFERENCES users(id),
  score INT NOT NULL,
  content TEXT,
  is_resolved BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_ticket_comment_ticket_id UNIQUE (ticket_id)
);

CREATE TABLE notifications (
  id SERIAL PRIMARY KEY,
  user_id INT NOT NULL REFERENCES users(id),
  title VARCHAR(200) NOT NULL,
  content TEXT NOT NULL,
  event_type VARCHAR(40) NOT NULL,
  is_read BOOLEAN NOT NULL DEFAULT FALSE,
  related_ticket_id INT REFERENCES tickets(id),
  read_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE sla_rules (
  id SERIAL PRIMARY KEY,
  name VARCHAR(100) NOT NULL UNIQUE,
  priority VARCHAR(20) NOT NULL,
  ticket_type VARCHAR(20),
  response_hours INT NOT NULL,
  resolve_hours INT NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX ix_users_role_id ON users(role_id);
CREATE INDEX ix_devices_owner_user_id ON devices(owner_user_id);
CREATE INDEX ix_tickets_status ON tickets(status);
CREATE INDEX ix_tickets_priority ON tickets(priority);
CREATE INDEX ix_tickets_customer_id ON tickets(customer_id);
CREATE INDEX ix_tickets_assigned_engineer_id ON tickets(assigned_engineer_id);
CREATE INDEX ix_ticket_records_ticket_id ON ticket_records(ticket_id);
CREATE INDEX ix_notifications_user_id ON notifications(user_id);
CREATE INDEX ix_notifications_event_type ON notifications(event_type);
```

## 4. Relationships

- `roles (1) -> (N) users`
- `users (1) -> (N) devices`
- `users (1) -> (N) tickets` as customer
- `users (1) -> (N) tickets` as assigned engineer
- `tickets (1) -> (N) ticket_records`
- `tickets (1) -> (N) ticket_attachments`
- `tickets (1) -> (1) ticket_comments`
- `users (1) -> (N) notifications`

## 5. Enum Conventions

Role enum:

- `customer`
- `customer_service`
- `engineer`
- `admin`

Ticket status enum:

- `pending_accept`
- `pending_assign`
- `processing`
- `pending_confirm`
- `completed`
- `closed`
- `cancelled`

## 6. SLA Interpretation

Matching order:

1. exact match: `(priority + ticket_type)`
2. fallback: `(priority only)`
3. fallback default: urgent=`2h`, normal/high/low=`24h response`

Timeout dimensions:

- response timeout
- resolution timeout

## 7. Migration Baseline

Current migration baseline file:

- `alembic/versions/0001_initial.py`

Expected command:

```bash
alembic upgrade head
```

## 8. Production Recommendations

- add partial indexes for open tickets
- add composite index for `(status, assigned_engineer_id)`
- add archival strategy for old `ticket_records`
- add notification dedup key for high-frequency alert events
