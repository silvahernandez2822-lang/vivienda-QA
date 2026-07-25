from rest_framework import serializers

from apps.events.models import LeadEvent


class LeadEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeadEvent
        fields = [
            "id",
            "lead",
            "event_type",
            "occurred_at",
            "actor_type",
            "actor_id",
            "correlation_id",
            "causation_id",
            "payload",
            "metadata",
            "schema_version",
        ]
        read_only_fields = fields
