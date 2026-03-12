# Roadmap

## Near-term (1-2 weeks)

1. Add OpenAPI request/response examples for all routes.
2. Add migration verification step in CI (`alembic upgrade head` on clean DB).
3. Add endpoint-level role matrix in docs.
4. Introduce API request id middleware for tracing.

## Mid-term (2-6 weeks)

1. Split service layer into domain services + repository abstraction.
2. Add rate limiting and anti-abuse controls for auth endpoints.
3. Add structured JSON logging for easier ingestion by ELK/Loki.
4. Add Redis cache invalidation strategy for dashboard metrics.

## Long-term

1. Replace local attachment storage with object storage (S3/OSS/MinIO).
2. Replace in-process APScheduler with distributed task queue (Celery/RQ).
3. Build websocket or webhook notification channel.
4. Add multi-tenant support and tenant-isolated RBAC.
5. Add observability stack (Prometheus + Grafana + OpenTelemetry).

## Quality Gates to Add

1. Static typing check (`mypy`) and linting (`ruff`).
2. Minimum test coverage threshold.
3. Contract tests for critical workflow transitions.
4. Security scan in CI (dependency and secret scan).
