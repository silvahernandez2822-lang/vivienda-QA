from django.core.management.base import BaseCommand

from apps.scoring.engine import DEFAULT_THRESHOLDS, DEFAULT_WEIGHTS
from apps.scoring.models import ScoreModel


class Command(BaseCommand):
    help = "Seeds and activates the initial rules-based score model (spec section 7.10)."

    def handle(self, *args, **options):
        ScoreModel.objects.filter(active=True).update(active=False)
        model, _ = ScoreModel.objects.update_or_create(
            code="rules_v1",
            version=1,
            defaults={
                "name": "Rules-based scoring v1",
                "configuration": {"weights": DEFAULT_WEIGHTS, "thresholds": DEFAULT_THRESHOLDS},
                "active": True,
            },
        )
        self.stdout.write(self.style.SUCCESS(f"Seeded and activated score model {model.code} v{model.version}."))
