from django.db import models

from apps.common.models import TimeStampedModel


class ScoreModel(TimeStampedModel):
    code = models.CharField(max_length=50)
    version = models.PositiveIntegerField()
    name = models.CharField(max_length=120)
    configuration = models.JSONField()
    active = models.BooleanField(default=False)
    trained_at = models.DateTimeField(null=True, blank=True)
    metrics = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "scoring"
        constraints = [
            models.UniqueConstraint(fields=["code", "version"], name="uq_score_model_version")
        ]
        ordering = ["-version"]

    def __str__(self):
        return f"{self.code} v{self.version}"


class LeadScore(TimeStampedModel):
    lead = models.ForeignKey("leads.Lead", related_name="scores", on_delete=models.CASCADE)
    model = models.ForeignKey(ScoreModel, on_delete=models.PROTECT, related_name="scores")
    score = models.DecimalField(max_digits=5, decimal_places=2)
    grade = models.CharField(max_length=8)
    probability = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True)
    input_snapshot = models.JSONField()
    calculated_at = models.DateTimeField(db_index=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    trigger = models.CharField(max_length=50)

    class Meta:
        app_label = "scoring"
        ordering = ["-calculated_at"]
        indexes = [models.Index(fields=["lead", "-calculated_at"])]

    def __str__(self):
        return f"{self.lead_id} -> {self.score} ({self.grade})"


class ScoreFactor(TimeStampedModel):
    lead_score = models.ForeignKey(LeadScore, related_name="factors", on_delete=models.CASCADE)
    code = models.CharField(max_length=80)
    label = models.CharField(max_length=160)
    raw_value = models.JSONField(null=True, blank=True)
    contribution = models.DecimalField(max_digits=7, decimal_places=2)
    direction = models.CharField(max_length=10)
    explanation = models.TextField()

    class Meta:
        app_label = "scoring"

    def __str__(self):
        return f"{self.code}: {self.contribution}"
