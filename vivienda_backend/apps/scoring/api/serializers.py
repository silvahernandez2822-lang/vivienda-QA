from rest_framework import serializers

from apps.scoring.models import LeadScore, ScoreFactor, ScoreModel


class ScoreFactorSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScoreFactor
        fields = ["code", "label", "raw_value", "contribution", "direction", "explanation"]


class LeadScoreSerializer(serializers.ModelSerializer):
    factors = ScoreFactorSerializer(many=True, read_only=True)
    model_code = serializers.CharField(source="model.code", read_only=True)

    class Meta:
        model = LeadScore
        fields = [
            "id",
            "lead",
            "model",
            "model_code",
            "score",
            "grade",
            "probability",
            "calculated_at",
            "expires_at",
            "trigger",
            "factors",
        ]
        read_only_fields = fields


class ScoreModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScoreModel
        fields = ["id", "code", "version", "name", "configuration", "active", "trained_at", "metrics"]
