from rest_framework import serializers

from apps.profiling.models import LeadProfile, LeadProfileField


class LeadProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeadProfile
        exclude = ["lead"]
        read_only_fields = ["completeness_percentage", "last_profiled_at"]


class LeadProfileFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeadProfileField
        fields = [
            "id",
            "field_name",
            "value",
            "normalized_value",
            "source_type",
            "source_reference",
            "confidence",
            "is_inferred",
            "is_verified",
            "verified_by",
            "valid_from",
            "valid_until",
        ]
        read_only_fields = ["is_verified", "verified_by"]


class ProfileAnswerSerializer(serializers.Serializer):
    question_code = serializers.CharField()
    raw_answer = serializers.CharField(required=False, allow_blank=True, default="")
    structured_value = serializers.JSONField()
    source = serializers.CharField(required=False, default="lead_answer")
    confidence = serializers.FloatField(required=False, default=1.0)
    conversation_id = serializers.UUIDField(required=False, allow_null=True)
    message_id = serializers.UUIDField(required=False, allow_null=True)


class VerifyFieldSerializer(serializers.Serializer):
    field_id = serializers.UUIDField()
