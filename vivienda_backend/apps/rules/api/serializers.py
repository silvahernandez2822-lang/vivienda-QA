from rest_framework import serializers

from apps.rules.models import RuleDefinition, RuleExecution


class RuleDefinitionSerializer(serializers.ModelSerializer):
    class Meta:
        model = RuleDefinition
        fields = [
            "id",
            "code",
            "name",
            "description",
            "scope",
            "version",
            "priority",
            "condition",
            "consequence",
            "active",
            "effective_from",
            "effective_until",
        ]


class RuleExecutionSerializer(serializers.ModelSerializer):
    rule_code = serializers.CharField(source="rule.code", read_only=True)

    class Meta:
        model = RuleExecution
        fields = [
            "id",
            "lead",
            "rule",
            "rule_code",
            "rule_version",
            "matched",
            "result",
            "execution_time_ms",
            "created_at",
        ]
        read_only_fields = fields


class EvaluateRulesRequestSerializer(serializers.Serializer):
    lead_id = serializers.UUIDField()
