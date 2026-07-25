"""Read-side helpers that assemble the lead's timeline and summary/dossier
in a single optimized response, so the frontend never needs to make twenty
requests to build one screen (spec sections 9.4, 10.4 and 25)."""
from apps.leads.models import Lead


def build_lead_timeline(lead_id) -> dict:
    from apps.events.selectors import events_for_lead

    events = events_for_lead(lead_id)[:200]
    items = [
        {
            "kind": "event",
            "occurred_at": e.occurred_at,
            "event_type": e.event_type,
            "payload": e.payload,
            "actor_type": e.actor_type,
        }
        for e in events
    ]
    items.sort(key=lambda x: x["occurred_at"], reverse=True)
    return {"lead_id": str(lead_id), "items": items}


def build_lead_summary(lead_id) -> dict:
    lead = (
        Lead.objects.select_related("profile", "owner")
        .prefetch_related("identities", "sources", "scores__factors", "recommendation_runs__recommendations__project")
        .get(id=lead_id)
    )

    latest_source = lead.sources.order_by("-captured_at").first()
    latest_score = lead.scores.order_by("-calculated_at").first()
    latest_run = lead.recommendation_runs.order_by("-generated_at").first()
    recommendations = latest_run.recommendations.order_by("rank") if latest_run else []

    profile = getattr(lead, "profile", None)

    top_positive = []
    top_blockers = []
    if latest_score:
        factors = list(latest_score.factors.all())
        top_positive = [f.label for f in sorted(factors, key=lambda f: f.contribution, reverse=True) if f.contribution > 0][:3]
        top_blockers = [f.label for f in factors if f.contribution < 0][:3]

    return {
        "id": str(lead.id),
        "status": lead.status,
        "identity": {
            "name": lead.full_name or lead.preferred_name,
            "phone": lead.primary_phone,
            "email": lead.primary_email,
        },
        "source": {
            "channel": latest_source.channel if latest_source else None,
            "campaign": latest_source.campaign if latest_source else None,
        },
        "profile": {
            "affiliation_status": getattr(profile, "affiliation_status", ""),
            "income_range": getattr(profile, "income_range", ""),
            "purchase_horizon": getattr(profile, "purchase_horizon", ""),
            "completeness_percentage": getattr(profile, "completeness_percentage", 0),
        }
        if profile
        else None,
        "score": {
            "value": latest_score.score if latest_score else None,
            "grade": latest_score.grade if latest_score else None,
            "top_positive_factors": top_positive,
            "top_blockers": top_blockers,
        }
        if latest_score
        else None,
        "recommendations": [
            {
                "project_id": str(r.project_id),
                "name": r.project.name,
                "compatibility_score": r.compatibility_score,
            }
            for r in recommendations
        ],
        "next_best_action": lead.current_decision or None,
    }


def build_lead_snapshot(lead) -> dict:
    """Full structured snapshot fed to the rule engine / score engine /
    recommender. Kept in one place so every engine sees a consistent view."""
    profile = getattr(lead, "profile", None)
    latest_source = lead.sources.order_by("-captured_at").first()

    profile_dict = {}
    if profile:
        for f in profile._meta.get_fields():
            if f.concrete and not f.many_to_many:
                value = getattr(profile, f.name, None)
                profile_dict[f.name] = str(value) if value is not None and not isinstance(value, (int, float, bool, str, list, dict)) else value

    return {
        "lead": {
            "id": str(lead.id),
            "status": lead.status,
            "temperature": lead.temperature,
        },
        "profile": profile_dict,
        "source": {"channel": latest_source.channel if latest_source else None},
        "consents": {c.consent_type: c.is_active for c in lead.consents.all()},
        "metrics": {},
    }
