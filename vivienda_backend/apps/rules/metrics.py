"""Business metrics fed into the rule engine (e.g. the 90/10 regulatory
quota). Backed by simple DB aggregates for the MVP; can be swapped for a
materialized view / warehouse query later without touching the engine."""
from django.conf import settings


def non_affiliate_sales_ratio() -> float:
    from apps.leads.enums import LeadStatus
    from apps.leads.models import Lead

    won_qs = Lead.objects.filter(status=LeadStatus.WON, merged_into__isnull=True)
    total_won = won_qs.count()
    if total_won == 0:
        return 0.0
    non_affiliate_won = won_qs.filter(profile__affiliation_status="non_affiliate").count()
    return round(non_affiliate_won / total_won, 4)


def business_metrics_snapshot() -> dict:
    return {
        "non_affiliate_sales_ratio": non_affiliate_sales_ratio(),
        "non_affiliate_quota_ratio": settings.NON_AFFILIATE_QUOTA_RATIO,
    }
