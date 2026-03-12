# API Overview

Base API prefix: `/api`

All routes return the unified response shape:

```json
{
  "code": 0,
  "message": "success",
  "data": {}
}
```

## 1. Authentication

### `POST /auth/register`

Create customer account.

### `POST /auth/login`

Return JWT token.

### `POST /auth/change-password`

Authenticated user changes own password.

## 2. User APIs

### `GET /users/me`

Current user profile.

### `GET /users`

Admin only. Supports pagination and filters:

- `page`
- `page_size`
- `keyword`
- `role_name`
- `is_active`

### `GET /users/{id}`

Admin only.

### `PUT /users/{id}`

Admin only.

### `PATCH /users/{id}/role`

Admin only.

### `PATCH /users/{id}/active`

Admin only.

## 3. Device APIs

### `POST /devices`

- customer: create and auto-bind to self
- admin/customer_service: can assign owner

### `GET /devices`

Supports:

- `page`
- `page_size`
- `keyword`
- `owner_user_id`
- `online_status`
- `device_status`

### `GET /devices/{id}`

Role-aware visibility.

### `PUT /devices/{id}`

Update device fields. Owner rebind is restricted.

### `PATCH /devices/{id}/bind`

Bind owner explicitly. Allowed: admin/customer_service.

## 4. Ticket APIs

### CRUD

- `POST /tickets`
- `GET /tickets`
- `GET /tickets/{id}`
- `PUT /tickets/{id}`
- `POST /tickets/{id}/cancel`
- `GET /tickets/my`

Query fields for list:

- `page`
- `page_size`
- `keyword`
- `status`
- `ticket_type`
- `priority`
- `customer_id`
- `assigned_engineer_id`

### Workflow endpoints

- `POST /tickets/{id}/accept`
- `POST /tickets/{id}/assign`
- `POST /tickets/{id}/take`
- `POST /tickets/{id}/finish`
- `POST /tickets/{id}/confirm`
- `POST /tickets/{id}/reopen`

### Ticket records

- `POST /tickets/{id}/records`
- `GET /tickets/{id}/records`

### Attachments and comments

- `POST /tickets/{id}/attachments`
- `GET /tickets/{id}/attachments`
- `POST /tickets/{id}/comment`

## 5. Upload API

### `POST /upload?ticket_id={id}`

Upload image and bind to ticket.

## 6. Notification APIs

- `GET /notifications`
- `GET /notifications/summary`
- `POST /notifications/{id}/read`
- `POST /notifications/read-all`

## 7. Dashboard APIs

Restricted to `admin` and `customer_service`.

- `GET /dashboard/overview`
- `GET /dashboard/ticket-status`
- `GET /dashboard/ticket-type`
- `GET /dashboard/engineer-rank?days=30`
- `GET /dashboard/ticket-time`

## 8. Example: Workflow Sequence

1. Customer `POST /tickets`
2. Customer service `POST /tickets/{id}/accept`
3. Customer service `POST /tickets/{id}/assign`
4. Engineer `POST /tickets/{id}/take`
5. Engineer `POST /tickets/{id}/finish`
6. Customer `POST /tickets/{id}/confirm`
7. Customer `POST /tickets/{id}/comment`

## 9. Error Code Examples

- `4010`: invalid username/password or invalid token
- `4011`: inactive or unavailable account
- `4030`: permission denied
- `4040`: resource not found
- `4000`: business constraint violation

## 10. Example Request/Response

### Create Ticket

Request:

```http
POST /api/tickets
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Air conditioner not cooling",
  "description": "The device stops cooling after 10 minutes.",
  "ticket_type": "repair",
  "priority": "urgent",
  "device_id": 12
}
```

Response:

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 101,
    "ticket_no": "TK20260312120000123",
    "status": "pending_accept"
  }
}
```

### Login

Request:

```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "customer01",
  "password": "Customer123!"
}
```

Response:

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "access_token": "<jwt>",
    "token_type": "bearer",
    "user": {
      "id": 4,
      "username": "customer01",
      "role": "customer"
    }
  }
}
```
