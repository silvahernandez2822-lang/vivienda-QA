from celery import shared_task
from django.utils import timezone


@shared_task(name="apps.appointments.tasks.send_appointment_reminder")
def send_appointment_reminder(appointment_id: str):
    from apps.appointments.models import Appointment
    from apps.integrations.adapters import get_messaging_adapter

    appointment = Appointment.objects.select_related("lead").get(id=appointment_id)
    adapter = get_messaging_adapter()
    recipient = appointment.lead.primary_phone or appointment.lead.primary_email or ""
    return adapter.send_message(recipient, "appointment_reminder", context={"start_at": appointment.start_at.isoformat()})


@shared_task(name="apps.appointments.tasks.send_due_appointment_reminders")
def send_due_appointment_reminders():
    from datetime import timedelta

    from apps.appointments.models import Appointment

    window_start = timezone.now()
    window_end = window_start + timedelta(hours=24)
    due = Appointment.objects.filter(
        status__in=[Appointment.Status.SCHEDULED, Appointment.Status.CONFIRMED],
        start_at__gte=window_start,
        start_at__lte=window_end,
    )
    for appointment in due:
        send_appointment_reminder.delay(str(appointment.id))
    return {"reminders_queued": due.count()}
