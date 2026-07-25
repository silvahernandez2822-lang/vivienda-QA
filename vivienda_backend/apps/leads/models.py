from django.db import models

from apps.common.models import TimeStampedModel
from apps.leads.enums import Channel, ConsentType, IdentityType, LeadStatus, LeadTemperature, OutcomeLabel


class Lead(TimeStampedModel):
    Status = LeadStatus
    Temperature = LeadTemperature

    status = models.CharField(max_length=32, choices=LeadStatus.choices, default=LeadStatus.NEW, db_index=True)
    temperature = models.CharField(max_length=16, choices=LeadTemperature.choices, null=True, blank=True)
    preferred_name = models.CharField(max_length=120, blank=True)
    first_name = models.CharField(max_length=120, blank=True)
    last_name = models.CharField(max_length=120, blank=True)
    primary_email = models.EmailField(blank=True, null=True)
    primary_phone = models.CharField(max_length=32, blank=True, null=True)
    document_type = models.CharField(max_length=16, blank=True)
    document_hash = models.CharField(max_length=128, blank=True, db_index=True)
    locale = models.CharField(max_length=16, default="es-CO")
    timezone = models.CharField(max_length=64, default="America/Bogota")
    owner = models.ForeignKey(
        "accounts.User", related_name="owned_leads", null=True, blank=True, on_delete=models.SET_NULL
    )
    current_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    current_score_grade = models.CharField(max_length=8, blank=True)
    current_decision = models.CharField(max_length=40, blank=True)
    next_action_at = models.DateTimeField(null=True, blank=True, db_index=True)
    last_interaction_at = models.DateTimeField(null=True, blank=True, db_index=True)
    merged_into = models.ForeignKey(
        "self", related_name="merged_leads", null=True, blank=True, on_delete=models.SET_NULL
    )
    outcome_label = models.CharField(max_length=32, choices=OutcomeLabel.choices, blank=True)
    version = models.PositiveIntegerField(default=1)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "leads"
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["current_score", "status"]),
            models.Index(fields=["next_action_at"]),
        ]

    def __str__(self):
        return self.preferred_name or self.primary_phone or str(self.id)

    @property
    def full_name(self):
        return " ".join(part for part in [self.first_name, self.last_name] if part).strip()

    @property
    def is_merged(self):
        return self.merged_into_id is not None


class LeadIdentity(TimeStampedModel):
    Type = IdentityType

    lead = models.ForeignKey(Lead, related_name="identities", on_delete=models.CASCADE)
    identity_type = models.CharField(max_length=32, choices=IdentityType.choices)
    normalized_value = models.CharField(max_length=255)
    raw_value_encrypted = models.TextField(blank=True)
    is_primary = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(null=True, blank=True)
    source = models.CharField(max_length=50, blank=True)

    class Meta:
        app_label = "leads"
        constraints = [
            models.UniqueConstraint(
                fields=["identity_type", "normalized_value"],
                name="uq_lead_identity_type_value",
            )
        ]
        indexes = [models.Index(fields=["identity_type", "normalized_value"])]

    def __str__(self):
        return f"{self.identity_type}:{self.normalized_value}"


class LeadSource(TimeStampedModel):
    Channel = Channel

    lead = models.ForeignKey(Lead, related_name="sources", on_delete=models.CASCADE)
    channel = models.CharField(max_length=32, choices=Channel.choices)
    source = models.CharField(max_length=100, blank=True)
    medium = models.CharField(max_length=100, blank=True)
    campaign = models.CharField(max_length=200, blank=True)
    campaign_id = models.CharField(max_length=120, blank=True)
    adset_id = models.CharField(max_length=120, blank=True)
    ad_id = models.CharField(max_length=120, blank=True)
    landing_page = models.URLField(blank=True)
    referrer = models.URLField(blank=True)
    external_lead_id = models.CharField(max_length=255, blank=True, db_index=True)
    first_touch = models.BooleanField(default=False)
    last_touch = models.BooleanField(default=False)
    captured_at = models.DateTimeField()
    raw_payload = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "leads"
        indexes = [models.Index(fields=["channel", "campaign_id", "captured_at"])]

    def __str__(self):
        return f"{self.channel}:{self.campaign or self.source}"


class Consent(TimeStampedModel):
    Type = ConsentType

    lead = models.ForeignKey(Lead, related_name="consents", on_delete=models.CASCADE)
    consent_type = models.CharField(max_length=50, choices=ConsentType.choices)
    granted = models.BooleanField()
    channel = models.CharField(max_length=32, blank=True)
    text_version = models.CharField(max_length=40, blank=True)
    evidence = models.JSONField(default=dict, blank=True)
    granted_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = "leads"

    def __str__(self):
        return f"{self.consent_type}={'granted' if self.granted else 'denied'}"

    @property
    def is_active(self):
        return self.granted and self.revoked_at is None
