from django.db import models

from apps.common.models import TimeStampedModel
from apps.projects.enums import EligibilityRuleType, ProjectStatus, RuleOperator


class Project(TimeStampedModel):
    code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    status = models.CharField(max_length=20, choices=ProjectStatus.choices, default=ProjectStatus.DRAFT)
    city = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    locality_or_municipality = models.CharField(max_length=120, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    min_price = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    max_price = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    min_income = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    max_income = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    allows_non_affiliates = models.BooleanField(default=True)
    affiliate_priority = models.BooleanField(default=True)
    available_units = models.PositiveIntegerField(null=True, blank=True)
    brochure_url = models.URLField(blank=True)
    virtual_tour_url = models.URLField(blank=True)
    description = models.TextField(blank=True)
    amenities = models.JSONField(default=list, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "projects"
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def is_active(self):
        return self.status == ProjectStatus.ACTIVE and (self.available_units is None or self.available_units > 0)


class ProjectStage(TimeStampedModel):
    project = models.ForeignKey(Project, related_name="stages", on_delete=models.CASCADE)
    code = models.CharField(max_length=40)
    name = models.CharField(max_length=120)
    status = models.CharField(max_length=20, default="active")
    delivery_date = models.DateField(null=True, blank=True)
    min_price = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    max_price = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    available_units = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        app_label = "projects"
        unique_together = ("project", "code")

    def __str__(self):
        return f"{self.project.name} - {self.name}"


class ProjectEligibilityRule(TimeStampedModel):
    project = models.ForeignKey(Project, related_name="eligibility_rules", on_delete=models.CASCADE)
    rule_type = models.CharField(max_length=50, choices=EligibilityRuleType.choices)
    operator = models.CharField(max_length=20, choices=RuleOperator.choices)
    expected_value = models.JSONField()
    weight = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    is_hard_constraint = models.BooleanField(default=False)
    active = models.BooleanField(default=True)
    reason_template = models.TextField(blank=True)

    class Meta:
        app_label = "projects"
        ordering = ["-weight"]

    def __str__(self):
        return f"{self.project.code}:{self.rule_type}"


class ProjectBuyerProfile(TimeStampedModel):
    """Historical buyer-persona distributions per project. Used exclusively
    as a *signal* for recommendation/explanation, never as a hard exclusion
    rule (see spec section 24)."""

    project = models.ForeignKey(Project, related_name="buyer_profiles", on_delete=models.CASCADE)
    snapshot_date = models.DateField()
    sample_size = models.PositiveIntegerField(null=True, blank=True)
    distributions = models.JSONField()
    source = models.CharField(max_length=100, blank=True)

    class Meta:
        app_label = "projects"
        ordering = ["-snapshot_date"]

    def __str__(self):
        return f"{self.project.code} buyer profile @ {self.snapshot_date}"
