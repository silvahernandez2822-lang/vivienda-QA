from django.db.models import Q

from apps.leads.models import Lead, LeadIdentity


def find_lead_by_identity(identity_type: str, normalized_value: str):
    if not normalized_value:
        return None
    identity = (
        LeadIdentity.objects.filter(identity_type=identity_type, normalized_value=normalized_value)
        .select_related("lead")
        .first()
    )
    if identity is None:
        return None
    lead = identity.lead
    # Follow merge chain to the canonical lead.
    while lead.merged_into_id:
        lead = lead.merged_into
    return lead


def find_lead_by_any_identity(identities: list[tuple[str, str]]):
    """Order of matching per spec section 12: document > phone > email > external id."""
    priority = {"document_hash": 0, "phone": 1, "whatsapp": 1, "email": 2}
    ordered = sorted(identities, key=lambda pair: priority.get(pair[0], 9))
    for identity_type, value in ordered:
        lead = find_lead_by_identity(identity_type, value)
        if lead:
            return lead, identity_type
    return None, None


def leads_queryset(filters: dict | None = None):
    qs = Lead.objects.filter(merged_into__isnull=True)
    filters = filters or {}

    status = filters.get("status")
    if status:
        qs = qs.filter(status=status)

    source_channel = filters.get("source_channel")
    if source_channel:
        qs = qs.filter(sources__channel=source_channel).distinct()

    score_min = filters.get("score_min")
    if score_min is not None:
        qs = qs.filter(current_score__gte=score_min)

    project_id = filters.get("project_id")
    if project_id:
        qs = qs.filter(profile__interested_project_id=project_id)

    affiliation_status = filters.get("affiliation_status")
    if affiliation_status:
        qs = qs.filter(profile__affiliation_status=affiliation_status)

    advisor_id = filters.get("advisor_id")
    if advisor_id:
        qs = qs.filter(owner_id=advisor_id)

    created_from = filters.get("created_from")
    if created_from:
        qs = qs.filter(created_at__gte=created_from)

    created_to = filters.get("created_to")
    if created_to:
        qs = qs.filter(created_at__lte=created_to)

    search = filters.get("search")
    if search:
        qs = qs.filter(
            Q(primary_phone__icontains=search)
            | Q(primary_email__icontains=search)
            | Q(preferred_name__icontains=search)
            | Q(first_name__icontains=search)
            | Q(last_name__icontains=search)
        )

    return qs.distinct()
