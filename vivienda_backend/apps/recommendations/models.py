from django.db import models

from apps.common.models import TimeStampedModel


class RecommendationRun(TimeStampedModel):
    lead = models.ForeignKey("leads.Lead", related_name="recommendation_runs", on_delete=models.CASCADE)
    engine_version = models.CharField(max_length=40, default="recommender_v1")
    input_snapshot = models.JSONField()
    status = models.CharField(max_length=20, default="completed")
    generated_at = models.DateTimeField()

    class Meta:
        app_label = "recommendations"
        ordering = ["-generated_at"]

    def __str__(self):
        return f"RecommendationRun({self.lead_id}, {self.generated_at})"


class ProjectRecommendation(TimeStampedModel):
    run = models.ForeignKey(RecommendationRun, related_name="recommendations", on_delete=models.CASCADE)
    project = models.ForeignKey("projects.Project", on_delete=models.PROTECT, related_name="recommendations")
    rank = models.PositiveSmallIntegerField()
    compatibility_score = models.DecimalField(max_digits=5, decimal_places=2)
    eligible = models.BooleanField(default=True)
    reasons = models.JSONField(default=list, blank=True)
    blockers = models.JSONField(default=list, blank=True)
    estimated_financing = models.JSONField(default=dict, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = "recommendations"
        ordering = ["rank"]

    def __str__(self):
        return f"{self.project.code} #{self.rank} ({self.compatibility_score})"
