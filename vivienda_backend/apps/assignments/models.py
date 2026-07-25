from django.db import models

from apps.assignments.enums import AssignmentStatus
from apps.common.models import TimeStampedModel


class Assignment(TimeStampedModel):
    Status = AssignmentStatus

    lead = models.ForeignKey("leads.Lead", related_name="assignments", on_delete=models.CASCADE)
    advisor = models.ForeignKey("accounts.User", on_delete=models.PROTECT, related_name="assignments")
    project = models.ForeignKey("projects.Project", null=True, blank=True, on_delete=models.SET_NULL)
    status = models.CharField(max_length=20, choices=AssignmentStatus.choices, default=AssignmentStatus.PENDING)
    assigned_at = models.DateTimeField()
    accepted_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    assignment_reason = models.TextField(blank=True)
    priority = models.PositiveSmallIntegerField(default=3)
    sla_due_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = "assignments"
        indexes = [models.Index(fields=["advisor", "status"])]
        ordering = ["-assigned_at"]

    def __str__(self):
        return f"{self.lead_id} -> {self.advisor}"
