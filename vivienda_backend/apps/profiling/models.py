from django.db import models

from apps.common.models import TimeStampedModel
from apps.profiling.enums import AffiliationStatus, CreditStatus, PurchaseHorizon, SourceType


class LeadProfile(TimeStampedModel):
    lead = models.OneToOneField("leads.Lead", related_name="profile", on_delete=models.CASCADE)

    affiliation_status = models.CharField(max_length=24, choices=AffiliationStatus.choices, blank=True)
    affiliation_verified = models.BooleanField(default=False)
    affiliation_verified_at = models.DateTimeField(null=True, blank=True)

    birth_date = models.DateField(null=True, blank=True)
    age_range = models.CharField(max_length=32, blank=True)
    gender = models.CharField(max_length=24, blank=True)

    monthly_household_income = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    income_range = models.CharField(max_length=40, blank=True)
    employment_type = models.CharField(max_length=40, blank=True)
    employer_name = models.CharField(max_length=200, blank=True)
    company_segment = models.CharField(max_length=40, blank=True)

    dependents_count = models.PositiveSmallIntegerField(null=True, blank=True)
    family_segment = models.CharField(max_length=40, blank=True)
    colsubsidio_segment = models.CharField(max_length=24, blank=True)

    city = models.CharField(max_length=100, blank=True)
    department = models.CharField(max_length=100, blank=True)
    locality = models.CharField(max_length=100, blank=True)
    socioeconomic_stratum = models.PositiveSmallIntegerField(null=True, blank=True)

    owns_home = models.BooleanField(null=True, blank=True)
    first_home = models.BooleanField(null=True, blank=True)
    has_down_payment = models.BooleanField(null=True, blank=True)
    down_payment_amount = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    has_savings = models.BooleanField(null=True, blank=True)
    savings_amount = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    has_severance_funds = models.BooleanField(null=True, blank=True)
    severance_funds_amount = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)

    subsidy_interest = models.BooleanField(null=True, blank=True)
    subsidy_status = models.CharField(max_length=40, blank=True)
    subsidy_estimated_amount = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)

    credit_status = models.CharField(max_length=40, choices=CreditStatus.choices, blank=True)
    has_preapproval = models.BooleanField(null=True, blank=True)
    preapproved_amount = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    preferred_financial_entity = models.CharField(max_length=120, blank=True)

    purchase_horizon = models.CharField(max_length=32, choices=PurchaseHorizon.choices, blank=True)
    purchase_intent = models.CharField(max_length=24, blank=True)
    desired_location = models.JSONField(default=list, blank=True)
    desired_property_type = models.CharField(max_length=40, blank=True)
    bedrooms_needed = models.PositiveSmallIntegerField(null=True, blank=True)
    max_budget = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)

    interested_project = models.ForeignKey(
        "projects.Project", null=True, blank=True, on_delete=models.SET_NULL, related_name="interested_leads"
    )

    completeness_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    last_profiled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = "profiling"

    def __str__(self):
        return f"Profile({self.lead_id})"


class LeadProfileField(TimeStampedModel):
    """Tracks provenance, confidence and validity window of every individual
    datum profiled for a lead. Key for AI-assisted profiling and audits."""

    SourceType = SourceType

    lead = models.ForeignKey("leads.Lead", related_name="profile_fields", on_delete=models.CASCADE)
    field_name = models.CharField(max_length=100, db_index=True)
    value = models.JSONField()
    normalized_value = models.JSONField(null=True, blank=True)
    source_type = models.CharField(max_length=32, choices=SourceType.choices)
    source_reference = models.CharField(max_length=255, blank=True)
    confidence = models.DecimalField(max_digits=4, decimal_places=3, default=1)
    is_inferred = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL
    )
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField(null=True, blank=True)
    superseded_by = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        app_label = "profiling"
        indexes = [models.Index(fields=["lead", "field_name"])]

    def __str__(self):
        return f"{self.field_name}={self.value!r}"
