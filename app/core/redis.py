import json
import logging
from functools import lru_cache
from typing import Any

from redis import Redis

from app.core.config import get_settings


logger = logging.getLogger(__name__)


@lru_cache
def get_redis_client() -> Redis:
    settings = get_settings()
    return Redis.from_url(settings.redis_url, decode_responses=True)


def redis_get_json(key: str) -> dict[str, Any] | None:
    try:
        raw = get_redis_client().get(key)
        if not raw:
            return None
        return json.loads(raw)
    except Exception as exc:  # pragma: no cover
        logger.warning("Redis get failed for key=%s: %s", key, exc)
        return None


def redis_set_json(key: str, value: dict[str, Any], ttl_seconds: int) -> None:
    try:
        get_redis_client().setex(key, ttl_seconds, json.dumps(value))
    except Exception as exc:  # pragma: no cover
        logger.warning("Redis set failed for key=%s: %s", key, exc)
