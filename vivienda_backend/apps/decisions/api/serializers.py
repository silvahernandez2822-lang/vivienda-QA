from rest_framework import serializers

from apps.decisions.models import Decision


class DecisionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Decision
        fields = [
            "id",
            "lead",
            "decision_type",
            "status",
            "score_snapshot",
            "recommendation_run",
            "reason_codes",
            "explanation",
            "next_action",
            "execute_at",
            "decided_by",
            "engine_version",
            "created_at",
        ]
        read_only_fields = fields


class OverrideDecisionSerializer(serializers.Serializer):
    new_next_action = serializers.CharField()
    reason = serializers.CharField()
