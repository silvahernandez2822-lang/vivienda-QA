from django.db import transaction
from django.utils import timezone

from apps.appointments.models import Appointment
from apps.events.enums import EventType
from apps.events.services import emit_lead_event
from apps.leads.enums import LeadStatus
from apps.leads.services import TransitionLeadStatusService


@transaction.atomic
def schedule_appointment(lead, *, advisor_id, project_id=None, appointment_type, start_at, end_at, location="", meeting_url="", notes=""):
    appointment = Appointment.objects.create(
        lead=lead,
        advisor_id=advisor_id,
        project_id=project_id,
        appointment_type=appointment_type,
        start_at=start_at,
        end_at=end_at,
        location=location,
        meeting_url=meeting_url,
        notes=notes,
    )

    if lead.status not in (LeadStatus.APPOINTMENT_SCHEDULED,):
        TransitionLeadStatusService().execute(lead=lead, target_status=LeadStatus.APPOINTMENT_SCHEDULED, reason="appointment_created")

    emit_lead_event(
        lead=lead,
        event_type=EventType.LEAD_APPOINTMENT_SCHEDULED,
        payload={"appointment_id": str(appointment.id), "start_at": start_at.isoformat()},
    )
    return appointment


def confirm_appointment(appointment: Appointment):
    appointment.status = Appointment.Status.CONFIRMED
    appointment.save(update_fields=["status", "updated_at"])
    return appointment


def cancel_appointment(appointment: Appointment):
    appointment.status = Appointment.Status.CANCELLED
    appointment.save(update_fields=["status", "updated_at"])
    return appointment


def complete_appointment(appointment: Appointment):
    appointment.status = Appointment.Status.COMPLETED
    appointment.save(update_fields=["status", "updated_at"])
    lead = appointment.lead
    TransitionLeadStatusService().execute(lead=lead, target_status=LeadStatus.VISITED, reason="appointment_completed")
    emit_lead_event(lead=lead, event_type=EventType.LEAD_VISIT_COMPLETED, payload={"appointment_id": str(appointment.id)})
    return appointment


def mark_no_show(appointment: Appointment):
    appointment.status = Appointment.Status.NO_SHOW
    appointment.save(update_fields=["status", "updated_at"])
    lead = appointment.lead
    TransitionLeadStatusService().execute(lead=lead, target_status=LeadStatus.NURTURING, reason="appointment_no_show")
    return appointment
