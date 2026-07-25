from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.rules.models import RuleDefinition

# Initial rules per spec section 7.9 ("Reglas iniciales"). Weights/priorities
# are starting points to be calibrated with real data, per spec section 33.
RULES = [
    {
        "code": "RULE_90_10_CAPACITY_REACHED",
        "name": "Prioridad de afiliados bajo la regla 90/10",
        "priority": 10,
        "condition": {
            "all": [
                {"field": "profile.affiliation_status", "operator": "eq", "value": "non_affiliate"},
                {"field": "metrics.non_affiliate_sales_ratio", "operator": "gte", "value": 0.10},
            ]
        },
        "consequence": {
            "decision": "nurture",
            "segment": "non_affiliate_quota_restricted",
            "reason_code": "RULE_90_10_CAPACITY_REACHED",
            "score_delta": -20,
        },
    },
    {
        "code": "RULE_MISSING_CONSENT",
        "name": "Consentimiento de contacto requerido",
        "priority": 5,
        "condition": {"field": "consents.marketing_contact", "operator": "eq", "value": False},
        "consequence": {"decision": "pause_contact", "reason_code": "MISSING_CONSENT", "hard_block": True},
    },
    {
        "code": "RULE_CREDIT_ISSUES",
        "name": "Problemas crediticios declarados",
        "priority": 50,
        "condition": {"field": "profile.credit_status", "operator": "eq", "value": "self_reported_issues"},
        "consequence": {"segment": "credit_recovery", "reason_code": "CREDIT_ISSUES_DECLARED", "score_delta": -20},
    },
    {
        "code": "RULE_EXPLORING_ONLY",
        "name": "Horizonte de compra: solo exploración",
        "priority": 60,
        "condition": {"field": "profile.purchase_horizon", "operator": "eq", "value": "exploring"},
        "consequence": {"segment": "exploring", "reason_code": "PURCHASE_HORIZON_EXPLORING", "score_delta": -10},
    },
    {
        "code": "RULE_LONG_PURCHASE_HORIZON",
        "name": "Horizonte de compra superior a 12 meses",
        "priority": 61,
        "condition": {"field": "profile.purchase_horizon", "operator": "eq", "value": "over_12_months"},
        "consequence": {"segment": "long_purchase_horizon", "reason_code": "PURCHASE_HORIZON_OVER_12_MONTHS"},
    },
]


class Command(BaseCommand):
    help = "Seeds the initial configurable business rules (spec section 7.9)."

    def handle(self, *args, **options):
        for rule in RULES:
            RuleDefinition.objects.update_or_create(
                code=rule["code"],
                defaults={
                    "name": rule["name"],
                    "description": rule["name"],
                    "scope": "lead_evaluation",
                    "version": 1,
                    "priority": rule["priority"],
                    "condition": rule["condition"],
                    "consequence": rule["consequence"],
                    "active": True,
                    "effective_from": timezone.now(),
                },
            )
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(RULES)} rule definitions."))
