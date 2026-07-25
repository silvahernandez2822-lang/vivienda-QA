from django.db import models

from apps.common.models import TimeStampedModel


class NurtureSegment(TimeStampedModel):
    code = models.CharField(max_length=60, unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    entry_conditions = models.JSONField(default=dict, blank=True)
    exit_conditions = models.JSONField(default=dict, blank=True)
    active = models.BooleanField(default=True)

    class Meta:
        app_label = "nurturing"

    def __str__(self):
        return self.code


class NurtureEnrollment(TimeStampedModel):
    lead = models.ForeignKey("leads.Lead", related_name="nurture_enrollments", on_delete=models.CASCADE)
    segment = models.ForeignKey(NurtureSegment, on_delete=models.PROTECT, related_name="enrollments")
    status = models.CharField(max_length=20, default="active")
    enrolled_at = models.DateTimeField()
    next_step_at = models.DateTimeField(null=True, blank=True, db_index=True)
    exited_at = models.DateTimeField(null=True, blank=True)
    exit_reason = models.CharField(max_length=80, blank=True)
    context = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "nurturing"
        indexes = [models.Index(fields=["status", "next_step_at"])]

    def __str__(self):
        return f"{self.lead_id} -> {self.segment.code}"


class NurtureStep(TimeStampedModel):
    enrollment = models.ForeignKey(NurtureEnrollment, related_name="steps", on_delete=models.CASCADE)
    sequence = models.PositiveIntegerField()
    action_type = models.CharField(max_length=40)
    channel = models.CharField(max_length=24)
    template_code = models.CharField(max_length=100, blank=True)
    scheduled_at = models.DateTimeField()
    executed_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, default="pending")
    result = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "nurturing"
        ordering = ["sequence"]

    def __str__(self):
        return f"Step {self.sequence} ({self.status})"
