# API Examples

All examples assume:

- base URL: `http://localhost:8000`
- response shape: `{ "code": 0, "message": "success", "data": ... }`

## 1) Register

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "alice",
    "email": "alice@example.com",
    "phone": "13800008888",
    "password": "Alice123!"
  }'
```

## 2) Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "password": "Alice123!"}'
```

## 3) Create Device

```bash
curl -X POST http://localhost:8000/api/devices \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "device_sn": "SN-001",
    "device_name": "Air Purifier",
    "model": "AP-100",
    "online_status": "online",
    "device_status": "active"
  }'
```

## 4) Create Ticket

```bash
curl -X POST http://localhost:8000/api/tickets \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Device not cooling",
    "description": "Cooling function stopped this morning",
    "ticket_type": "repair",
    "priority": "urgent",
    "device_id": 1
  }'
```

## 5) Workflow: Accept -> Assign -> Take -> Finish -> Confirm

```bash
curl -X POST http://localhost:8000/api/tickets/1/accept \
  -H "Authorization: Bearer <CSR_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"content": "accepted"}'

curl -X POST http://localhost:8000/api/tickets/1/assign \
  -H "Authorization: Bearer <CSR_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"engineer_id": 3, "content": "dispatch engineer"}'

curl -X POST http://localhost:8000/api/tickets/1/take \
  -H "Authorization: Bearer <ENGINEER_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"content": "received"}'

curl -X POST http://localhost:8000/api/tickets/1/finish \
  -H "Authorization: Bearer <ENGINEER_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"content": "fixed"}'

curl -X POST http://localhost:8000/api/tickets/1/confirm \
  -H "Authorization: Bearer <CUSTOMER_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"content": "confirmed"}'
```

## 6) Add Ticket Record

```bash
curl -X POST http://localhost:8000/api/tickets/1/records \
  -H "Authorization: Bearer <ENGINEER_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"content": "replaced capacitor"}'
```

## 7) Upload Attachment

```bash
curl -X POST http://localhost:8000/api/tickets/1/attachments \
  -H "Authorization: Bearer <TOKEN>" \
  -F "file=@repair.jpg"
```

## 8) Notification APIs

```bash
curl -X GET http://localhost:8000/api/notifications \
  -H "Authorization: Bearer <TOKEN>"

curl -X POST http://localhost:8000/api/notifications/1/read \
  -H "Authorization: Bearer <TOKEN>"
```
