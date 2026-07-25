import uuid

from django.db import models


class LeadEvent(models.Model):
    """Immutable business event. The complete history of a lead is the
    concatenation of its events; corrections are appended as compensating
    events, never edited or deleted through the normal API."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lead = models.ForeignKey("leads.Lead", related_name="events", on_delete=models.CASCADE)
    event_type = models.CharField(max_length=80, db_index=True)
    occurred_at = models.DateTimeField(db_index=True)
    actor_type = models.CharField(max_length=24, default="system")
    actor_id = models.CharField(max_length=100, blank=True)
    correlation_id = models.UUIDField(db_index=True)
    causation_id = models.UUIDField(null=True, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    schema_version = models.PositiveIntegerField(default=1)

    class Meta:
        app_label = "events"
        ordering = ["occurred_at", "id"]
        indexes = [
            models.Index(fields=["lead", "occurred_at"]),
            models.Index(fields=["event_type", "occurred_at"]),
        ]

    def __str__(self):
        return f"{self.event_type} ({self.lead_id})"
