from django.db import models

from apps.common.models import TimeStampedModel


class ExternalSync(TimeStampedModel):
    """Tracks synchronization status of a lead against an external system
    (CRM, calendar, affiliation service, ...). Kept generic so new
    integrations don't require schema changes."""

    lead = models.ForeignKey("leads.Lead", related_name="external_syncs", on_delete=models.CASCADE)
    system = models.CharField(max_length=50)  # e.g. "crm", "calendar"
    external_id = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, default="pending")  # pending, synced, failed
    last_attempted_at = models.DateTimeField(null=True, blank=True)
    last_synced_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True)
    payload = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "integrations"
        indexes = [models.Index(fields=["system", "status"])]

    def __str__(self):
        return f"{self.system}:{self.lead_id} -> {self.status}"
