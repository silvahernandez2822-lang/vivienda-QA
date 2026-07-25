"""Read-only aggregates for the operational dashboard (spec sections 10.15,
17, 18, 25). For the MVP these run directly against PostgreSQL/SQLite;
migrate to materialized views / a warehouse once volume grows."""
from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F, Q
from django.utils import timezone

from apps.leads.enums import LeadStatus
from apps.leads.models import Lead


def _apply_common_filters(qs, filters: dict):
    if filters.get("channel"):
        qs = qs.filter(sources__channel=filters["channel"])
    if filters.get("campaign"):
        qs = qs.filter(sources__campaign=filters["campaign"])
    if filters.get("project_id"):
        qs = qs.filter(profile__interested_project_id=filters["project_id"])
    if filters.get("affiliation"):
        qs = qs.filter(profile__affiliation_status=filters["affiliation"])
    if filters.get("status"):
        qs = qs.filter(status=filters["status"])
    if filters.get("date_from"):
        qs = qs.filter(created_at__gte=filters["date_from"])
    if filters.get("date_to"):
        qs = qs.filter(created_at__lte=filters["date_to"])
    return qs.distinct()


def funnel(filters: dict) -> dict:
    qs = _apply_common_filters(Lead.objects.filter(merged_into__isnull=True), filters)
    stages = [
        LeadStatus.CAPTURED,
        LeadStatus.PROFILED,
        LeadStatus.QUALIFIED,
        LeadStatus.SALES_READY,
        LeadStatus.ASSIGNED,
        LeadStatus.APPOINTMENT_SCHEDULED,
        LeadStatus.VISITED,
        LeadStatus.NEGOTIATION,
        LeadStatus.WON,
    ]
    total = qs.count()
    return {
        "total_leads": total,
        "stages": [{"status": s, "count": qs.filter(status=s).count()} for s in stages],
    }


def conversion(filters: dict) -> dict:
    qs = _apply_common_filters(Lead.objects.filter(merged_into__isnull=True), filters)
    total = qs.count()
    won = qs.filter(status=LeadStatus.WON).count()
    sales_ready = qs.filter(status__in=[LeadStatus.SALES_READY, LeadStatus.ASSIGNED, LeadStatus.APPOINTMENT_SCHEDULED, LeadStatus.VISITED, LeadStatus.NEGOTIATION, LeadStatus.WON]).count()
    visited = qs.filter(status__in=[LeadStatus.VISITED, LeadStatus.NEGOTIATION, LeadStatus.WON]).count()
    return {
        "total_leads": total,
        "conversion_to_sales_ready": round(sales_ready / total, 4) if total else 0,
        "conversion_to_visit": round(visited / total, 4) if total else 0,
        "conversion_to_won": round(won / total, 4) if total else 0,
    }


def by_channel(filters: dict) -> list:
    qs = _apply_common_filters(Lead.objects.filter(merged_into__isnull=True), filters)
    return list(
        qs.values("sources__channel")
        .annotate(total=Count("id", distinct=True), won=Count("id", filter=Q(status=LeadStatus.WON), distinct=True))
        .order_by("-total")
    )


def by_project(filters: dict) -> list:
    qs = _apply_common_filters(Lead.objects.filter(merged_into__isnull=True), filters)
    return list(
        qs.values("profile__interested_project__name")
        .annotate(total=Count("id", distinct=True), won=Count("id", filter=Q(status=LeadStatus.WON), distinct=True))
        .order_by("-total")
    )


def nurture_metrics(filters: dict) -> dict:
    from apps.nurturing.models import NurtureEnrollment

    qs = NurtureEnrollment.objects.all()
    total = qs.count()
    recovered = qs.filter(status="exited", exit_reason="requalified").count()
    return {
        "total_enrollments": total,
        "active": qs.filter(status="active").count(),
        "recovered": recovered,
        "recovery_rate": round(recovered / total, 4) if total else 0,
    }


def advisor_metrics(filters: dict) -> list:
    from apps.assignments.models import Assignment

    return list(
        Assignment.objects.values("advisor__id", "advisor__first_name", "advisor__last_name")
        .annotate(total=Count("id"), completed=Count("id", filter=Q(status="completed")))
        .order_by("-total")
    )


def scoring_metrics(filters: dict) -> dict:
    from apps.scoring.models import LeadScore

    return dict(LeadScore.objects.values("grade").annotate(total=Count("id")).values_list("grade", "total"))


def regulatory_90_10(filters: dict) -> dict:
    from apps.rules.metrics import business_metrics_snapshot

    return business_metrics_snapshot()


def lead_cycle_time(filters: dict) -> dict:
    qs = _apply_common_filters(Lead.objects.filter(merged_into__isnull=True, status=LeadStatus.WON), filters)
    duration = ExpressionWrapper(F("updated_at") - F("created_at"), output_field=DurationField())
    avg_duration = qs.annotate(cycle=duration).aggregate(avg=Avg("cycle"))["avg"]
    return {"average_cycle_seconds": avg_duration.total_seconds() if avg_duration else None}


def advisor_inbox(advisor_id) -> list:
    """Assembles the advisor's worklist (spec 25 / 10.15). Each item carries
    enough denormalized data (`grade`, `temperature`) for the frontend to
    render badges without a second request per row."""
    from apps.appointments.models import Appointment
    from apps.assignments.models import Assignment

    assignments = (
        Assignment.objects.filter(advisor_id=advisor_id, status__in=["pending", "accepted"])
        .select_related("lead")
        .order_by("sla_due_at")
    )
    now = timezone.now()
    items = []
    for assignment in assignments:
        lead = assignment.lead
        next_appointment = (
            Appointment.objects.filter(lead_id=lead.id, start_at__gte=now)
            .exclude(status__in=["cancelled", "completed", "no_show"])
            .order_by("start_at")
            .values_list("start_at", flat=True)
            .first()
        )
        items.append(
            {
                "assignment_id": str(assignment.id),
                "lead_id": str(lead.id),
                "id": str(lead.id),
                "name": lead.full_name or lead.preferred_name or lead.primary_phone or lead.primary_email,
                "first_name": lead.first_name,
                "last_name": lead.last_name,
                "primary_email": lead.primary_email,
                "primary_phone": lead.primary_phone,
                "status": lead.status,
                "temperature": lead.temperature,
                "score": float(lead.current_score) if lead.current_score is not None else None,
                "grade": lead.current_score_grade,
                "current_decision": lead.current_decision,
                "sla_overdue": bool(assignment.sla_due_at and assignment.sla_due_at < now),
                "sla_due_at": assignment.sla_due_at,
                "next_appointment_at": next_appointment,
                "created_at": lead.created_at,
            }
        )
    items.sort(key=lambda i: (not i["sla_overdue"], -(i["score"] or 0)))
    return items
