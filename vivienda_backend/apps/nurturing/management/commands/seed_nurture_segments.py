from django.core.management.base import BaseCommand

from apps.nurturing.models import NurtureSegment

# Segments per spec section 7.13.
SEGMENTS = [
    "non_affiliate",
    "non_affiliate_quota_restricted",
    "insufficient_income",
    "insufficient_down_payment",
    "credit_recovery",
    "exploring",
    "long_purchase_horizon",
    "missing_information",
    "no_compatible_project",
    "not_contactable",
]


class Command(BaseCommand):
    help = "Seeds the initial nurture segments (spec section 7.13)."

    def handle(self, *args, **options):
        for code in SEGMENTS:
            NurtureSegment.objects.get_or_create(
                code=code,
                defaults={
                    "name": code.replace("_", " ").title(),
                    "description": f"Segmento de nutrición: {code}",
                    "entry_conditions": {},
                    "exit_conditions": {},
                    "active": True,
                },
            )
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(SEGMENTS)} nurture segments."))
