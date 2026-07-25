from django.db import models

from apps.common.models import TimeStampedModel


class AIInvocation(TimeStampedModel):
    """Every AI call the platform makes must be logged here (spec section
    13): use case, provider/model, prompt version, redacted input, output,
    confidence, cost/latency and status. AI never writes to the domain
    directly — its output is *proposed* data that a service must validate."""

    lead = models.ForeignKey("leads.Lead", null=True, blank=True, on_delete=models.SET_NULL, related_name="ai_invocations")
    use_case = models.CharField(max_length=50)
    provider = models.CharField(max_length=50)
    model = models.CharField(max_length=100)
    prompt_version = models.CharField(max_length=50)
    input_hash = models.CharField(max_length=128)
    input_redacted = models.JSONField(default=dict, blank=True)
    output = models.JSONField(default=dict, blank=True)
    confidence = models.DecimalField(max_digits=4, decimal_places=3, null=True, blank=True)
    latency_ms = models.PositiveIntegerField(null=True, blank=True)
    tokens_in = models.PositiveIntegerField(null=True, blank=True)
    tokens_out = models.PositiveIntegerField(null=True, blank=True)
    status = models.CharField(max_length=20, default="pending")
    error_code = models.CharField(max_length=80, blank=True)

    class Meta:
        app_label = "ai"
        verbose_name = "AI invocation"

    def __str__(self):
        return f"{self.use_case}:{self.provider}/{self.model}"
