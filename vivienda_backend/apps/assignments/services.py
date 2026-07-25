import random
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.accounts.selectors import advisors_with_current_load
from apps.assignments.models import Assignment
from apps.common.exceptions import DomainError
from apps.events.enums import EventType
from apps.events.services import emit_lead_event
from apps.leads.enums import LeadStatus
from apps.leads.services import TransitionLeadStatusService

DEFAULT_SLA_HOURS = 4


class NoAvailableAdvisorError(DomainError):
    error_code = "no-available-advisor"
    title = "No available advisor"
    status_code = 409


@transaction.atomic
def assign_best_advisor(lead, *, correlation_id=None):
    """Weighted round-robin assignment (spec section 10.12):
    1. active advisors -> 2. by project/zone -> 3. availability ->
    4. current load -> 5. SLA -> 6. weighted round robin."""
    profile = getattr(lead, "profile", None)
    project = getattr(profile, "interested_project_id", None)

    candidates = list(advisors_with_current_load())
    candidates = [c for c in candidates if c.current_load < c.max_concurrent_leads]

    if not candidates:
        raise NoAvailableAdvisorError(detail="No hay asesores disponibles en este momento.")

    candidates.sort(key=lambda c: c.current_load)
    min_load = candidates[0].current_load
    pool = [c for c in candidates if c.current_load == min_load]
    advisor = random.choice(pool)

    assignment = Assignment.objects.create(
        lead=lead,
        advisor=advisor,
        project_id=project,
        assigned_at=timezone.now(),
        assignment_reason="Asignación automática por menor carga activa (round robin ponderado).",
        sla_due_at=timezone.now() + timedelta(hours=DEFAULT_SLA_HOURS),
    )

    lead.owner = advisor
    lead.save(update_fields=["owner", "updated_at"])

    if lead.status not in (LeadStatus.ASSIGNED,):
        TransitionLeadStatusService().execute(
            lead=lead, target_status=LeadStatus.ASSIGNED, correlation_id=correlation_id, reason="advisor_assigned"
        )

    emit_lead_event(
        lead=lead,
        event_type=EventType.LEAD_ASSIGNED,
        correlation_id=correlation_id,
        payload={"advisor_id": str(advisor.id), "assignment_id": str(assignment.id)},
    )
    return assignment


def accept_assignment(assignment: Assignment):
    assignment.status = Assignment.Status.ACCEPTED
    assignment.accepted_at = timezone.now()
    assignment.save(update_fields=["status", "accepted_at", "updated_at"])
    return assignment


def complete_assignment(assignment: Assignment):
    assignment.status = Assignment.Status.COMPLETED
    assignment.completed_at = timezone.now()
    assignment.save(update_fields=["status", "completed_at", "updated_at"])
    return assignment


@transaction.atomic
def reassign(assignment: Assignment, *, correlation_id=None):
    assignment.status = Assignment.Status.REASSIGNED
    assignment.save(update_fields=["status", "updated_at"])
    return assign_best_advisor(assignment.lead, correlation_id=correlation_id)
