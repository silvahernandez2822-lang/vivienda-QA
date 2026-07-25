"""Lightweight idempotency-key store.

For the MVP this is backed by a database table (`apps.common.models.IdempotencyKey`)
so it works without Redis. A migration to a Redis-based store with TTL is a
drop-in replacement later since callers only use the two functions below.
"""
from apps.common.models import IdempotencyKey


def get_cached_response(key: str, endpoint: str):
    if not key:
        return None
    record = IdempotencyKey.objects.filter(
        key=key, endpoint=endpoint, completed_at__isnull=False
    ).first()
    if record:
        return record.response_status, record.response_body
    return None


def store_response(key: str, endpoint: str, status_code: int, body: dict):
    if not key:
        return
    IdempotencyKey.objects.update_or_create(
        key=key,
        defaults={
            "endpoint": endpoint,
            "response_status": status_code,
            "response_body": body,
        },
    )
