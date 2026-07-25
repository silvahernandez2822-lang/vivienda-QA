from django.db import models

from apps.common.models import TimeStampedModel
from apps.decisions.enums import DecisionStatus, DecisionType


class Decision(TimeStampedModel):
    Type = DecisionType
    Status = DecisionStatus

    lead = models.ForeignKey("leads.Lead", related_name="decisions", on_delete=models.CASCADE)
    decision_type = models.CharField(max_length=40, choices=DecisionType.choices)
    status = models.CharField(max_length=20, choices=DecisionStatus.choices, default=DecisionStatus.ACTIVE)
    score_snapshot = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    recommendation_run = models.ForeignKey(
        "recommendations.RecommendationRun", null=True, blank=True, on_delete=models.SET_NULL, related_name="decisions"
    )
    reason_codes = models.JSONField(default=list, blank=True)
    explanation = models.TextField()
    next_action = models.CharField(max_length=50)
    execute_at = models.DateTimeField(null=True, blank=True)
    decided_by = models.CharField(max_length=20, default="engine")
    engine_version = models.CharField(max_length=40, default="decision_engine_v1")
    superseded_by = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        app_label = "decisions"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.decision_type} ({self.lead_id})"


class DecisionOverride(TimeStampedModel):
    """Audit trail for humans overriding an engine decision (spec 10.10)."""

    decision = models.ForeignKey(Decision, related_name="overrides", on_delete=models.CASCADE)
    user = models.ForeignKey("accounts.User", on_delete=models.PROTECT)
    reason = models.TextField()
    previous_value = models.JSONField()
    new_value = models.JSONField()

    class Meta:
        app_label = "decisions"
