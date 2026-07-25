import uuid

from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    """Abstract base model shared by every mutable domain entity.

    UUID primary keys avoid record enumeration and make it easier to merge
    data coming from distributed/external systems (channels, integrations).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class VersionedModel(TimeStampedModel):
    """Adds an optimistic-locking version counter.

    Critical updates (Lead, LeadProfile) must check this version before
    persisting changes to avoid silently losing concurrent updates.
    """

    version = models.PositiveIntegerField(default=1)

    class Meta:
        abstract = True


class IdempotencyKey(TimeStampedModel):
    """Database-backed idempotency store so repeated requests with the same
    `Idempotency-Key` header return the original response instead of
    creating duplicate leads/side-effects."""

    key = models.CharField(max_length=255, unique=True, db_index=True)
    endpoint = models.CharField(max_length=255)
    response_status = models.PositiveSmallIntegerField(null=True, blank=True)
    response_body = models.JSONField(null=True, blank=True)
    locked_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = "common"
