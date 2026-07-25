"""Lead status transition rules (spec section 8).

The status can only change through `apps.leads.services.TransitionLeadStatusService`,
which consults this table. Direct assignment of `lead.status` elsewhere is
considered a bug.
"""
from apps.common.exceptions import DomainError
from apps.leads.enums import LeadStatus as S

ALLOWED_TRANSITIONS = {
    S.NEW: {S.CAPTURED},
    S.CAPTURED: {S.IDENTIFIED, S.PROFILING},
    S.IDENTIFIED: {S.PROFILING},
    S.PROFILING: {S.PROFILED, S.NURTURING},
    S.PROFILED: {S.QUALIFIED, S.PROFILING},
    S.QUALIFIED: {S.SALES_READY, S.NURTURING, S.DISQUALIFIED},
    S.NURTURING: {S.PROFILING, S.QUALIFIED, S.DORMANT},
    S.SALES_READY: {S.ASSIGNED, S.NURTURING},
    S.ASSIGNED: {S.APPOINTMENT_SCHEDULED, S.NURTURING},
    S.APPOINTMENT_SCHEDULED: {S.VISITED, S.NURTURING},
    S.VISITED: {S.NEGOTIATION, S.NURTURING},
    S.NEGOTIATION: {S.WON, S.LOST, S.NURTURING},
    S.DISQUALIFIED: {S.NURTURING},
    S.WON: set(),
    S.LOST: {S.NURTURING},
    S.DORMANT: {S.PROFILING, S.NURTURING},
}


class InvalidStatusTransitionError(DomainError):
    error_code = "invalid-status-transition"
    title = "Invalid lead status transition"
    status_code = 409


def assert_valid_transition(current: str, target: str):
    if current == target:
        return
    allowed = ALLOWED_TRANSITIONS.get(current, set())
    if target not in allowed:
        raise InvalidStatusTransitionError(
            detail=f"Lead cannot transition from '{current}' to '{target}'.",
            errors={"status": [f"Transición no permitida: {current} -> {target}"]},
        )


def _fresh_completeness(lead) -> float:
    """Reads `completeness_percentage` straight from the database instead of
    trusting `lead.profile` — which can be a *stale* cached related object:
    any code path that fetches/creates the profile through a fresh query
    (e.g. `apps.profiling.services.get_or_create_profile`, called repeatedly
    while progressively recording answers in the same request) never
    updates the reverse-relation cache Django may have already attached to
    this exact `lead` Python instance (from an earlier `select_related` or
    from the profile's own first-creation). Reading straight from the DB
    avoids state-machine preconditions ever being evaluated against
    out-of-date in-memory data."""
    from apps.profiling.models import LeadProfile

    profile = LeadProfile.objects.filter(lead_id=lead.id).only("completeness_percentage").first()
    return float(profile.completeness_percentage) if profile else 0.0


def assert_preconditions(lead, target: str):
    """Business preconditions from spec section 8 beyond the raw graph."""
    if target == S.PROFILED:
        completeness = _fresh_completeness(lead)
        if completeness < 60:
            raise InvalidStatusTransitionError(
                detail="No se puede pasar a 'profiled' sin completitud mínima.",
                errors={"status": ["completeness_below_minimum"]},
            )
    if target == S.SALES_READY:
        if lead.current_score is None:
            raise InvalidStatusTransitionError(
                detail="No se puede pasar a 'sales_ready' sin score vigente.",
                errors={"status": ["missing_score"]},
            )
        if not lead.recommendation_runs.filter(recommendations__eligible=True).exists():
            raise InvalidStatusTransitionError(
                detail="No se puede pasar a 'sales_ready' sin al menos un proyecto elegible.",
                errors={"status": ["no_eligible_project"]},
            )
    if target == S.ASSIGNED:
        if not lead.assignments.filter(status__in=["pending", "accepted"]).exists():
            raise InvalidStatusTransitionError(
                detail="No se puede pasar a 'assigned' sin un asesor activo asignado.",
                errors={"status": ["missing_active_assignment"]},
            )
    if target == S.APPOINTMENT_SCHEDULED:
        if not lead.appointments.exists():
            raise InvalidStatusTransitionError(
                detail="No se puede pasar a 'appointment_scheduled' sin una cita creada.",
                errors={"status": ["missing_appointment"]},
            )
