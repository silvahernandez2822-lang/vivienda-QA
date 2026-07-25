from rest_framework import serializers

from apps.leads.models import Consent, Lead, LeadIdentity, LeadSource


class LeadIdentityInputSerializer(serializers.Serializer):
    identity_type = serializers.ChoiceField(choices=LeadIdentity.Type.choices)
    raw_value = serializers.CharField()
    is_verified = serializers.BooleanField(default=False)
    source = serializers.CharField(required=False, allow_blank=True, default="")


class LeadSourceInputSerializer(serializers.Serializer):
    channel = serializers.ChoiceField(choices=LeadSource.Channel.choices)
    source = serializers.CharField(required=False, allow_blank=True, default="")
    medium = serializers.CharField(required=False, allow_blank=True, default="")
    campaign = serializers.CharField(required=False, allow_blank=True, default="")
    campaign_id = serializers.CharField(required=False, allow_blank=True, default="")
    adset_id = serializers.CharField(required=False, allow_blank=True, default="")
    ad_id = serializers.CharField(required=False, allow_blank=True, default="")
    landing_page = serializers.CharField(required=False, allow_blank=True, default="")
    referrer = serializers.CharField(required=False, allow_blank=True, default="")
    external_lead_id = serializers.CharField(required=False, allow_blank=True, default="")
    captured_at = serializers.DateTimeField(required=False)
    raw_payload = serializers.JSONField(required=False, default=dict)


class ConsentInputSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=Consent.Type.choices, source="consent_type")
    granted = serializers.BooleanField()
    channel = serializers.CharField(required=False, allow_blank=True, default="")
    text_version = serializers.CharField(required=False, allow_blank=True, default="")
    evidence = serializers.JSONField(required=False, default=dict)


class CaptureLeadRequestSerializer(serializers.Serializer):
    identity = serializers.DictField(required=False)
    identities = LeadIdentityInputSerializer(many=True, required=False)
    source = LeadSourceInputSerializer()
    profile = serializers.DictField(required=False, default=dict)
    consents = ConsentInputSerializer(many=True, required=False, default=list)

    def get_identity_inputs(self) -> list[LeadIdentityInputSerializer.__class__]:
        """Supports both the explicit `identities: [...]` list and the
        convenience `identity: {phone, email}` shorthand used in the spec's
        example payload."""
        data = self.validated_data
        identities = list(data.get("identities") or [])
        shorthand = self.initial_data.get("identity") or {}
        for key, identity_type in (("phone", "phone"), ("email", "email"), ("document", "document_hash")):
            value = shorthand.get(key)
            if value:
                identities.append({"identity_type": identity_type, "raw_value": value, "is_verified": False, "source": ""})
        return identities


class LeadIdentitySerializer(serializers.ModelSerializer):
    class Meta:
        model = LeadIdentity
        fields = ["id", "identity_type", "normalized_value", "is_primary", "is_verified", "verified_at", "source"]


class LeadSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeadSource
        fields = [
            "id",
            "channel",
            "source",
            "medium",
            "campaign",
            "campaign_id",
            "adset_id",
            "ad_id",
            "landing_page",
            "external_lead_id",
            "first_touch",
            "last_touch",
            "captured_at",
        ]


class ConsentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Consent
        fields = ["id", "consent_type", "granted", "channel", "text_version", "granted_at", "revoked_at"]


class LeadSerializer(serializers.ModelSerializer):
    identities = LeadIdentitySerializer(many=True, read_only=True)
    sources = LeadSourceSerializer(many=True, read_only=True)
    consents = ConsentSerializer(many=True, read_only=True)
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = Lead
        fields = [
            "id",
            "status",
            "temperature",
            "preferred_name",
            "first_name",
            "last_name",
            "full_name",
            "primary_email",
            "primary_phone",
            "locale",
            "timezone",
            "owner",
            "current_score",
            "current_score_grade",
            "current_decision",
            "next_action_at",
            "last_interaction_at",
            "outcome_label",
            "metadata",
            "identities",
            "sources",
            "consents",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "current_score",
            "current_score_grade",
            "current_decision",
            "identities",
            "sources",
            "consents",
        ]


class LeadListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lead
        fields = [
            "id",
            "status",
            "temperature",
            "preferred_name",
            "primary_phone",
            "primary_email",
            "current_score",
            "current_score_grade",
            "owner",
            "created_at",
        ]


class StatusTransitionSerializer(serializers.Serializer):
    target_status = serializers.ChoiceField(choices=Lead.Status.choices)
    reason = serializers.CharField(required=False, allow_blank=True, default="")


class MergeLeadSerializer(serializers.Serializer):
    duplicate_lead_id = serializers.UUIDField()
