from django.db import models

from apps.common.models import TimeStampedModel


class RuleDefinition(TimeStampedModel):
    code = models.CharField(max_length=80, unique=True)
    name = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    scope = models.CharField(max_length=40, default="lead_evaluation")
    version = models.PositiveIntegerField(default=1)
    priority = models.PositiveIntegerField(default=100)
    condition = models.JSONField()
    consequence = models.JSONField()
    active = models.BooleanField(default=True)
    effective_from = models.DateTimeField()
    effective_until = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = "rules"
        ordering = ["priority", "code"]

    def __str__(self):
        return f"{self.code} v{self.version}"


class RuleExecution(TimeStampedModel):
    lead = models.ForeignKey("leads.Lead", related_name="rule_executions", on_delete=models.CASCADE)
    rule = models.ForeignKey(RuleDefinition, on_delete=models.PROTECT, related_name="executions")
    rule_version = models.PositiveIntegerField()
    input_snapshot = models.JSONField()
    matched = models.BooleanField()
    result = models.JSONField()
    execution_time_ms = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        app_label = "rules"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.rule.code} -> {self.matched}"
