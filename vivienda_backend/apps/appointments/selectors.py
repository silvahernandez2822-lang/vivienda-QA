from datetime import datetime, time, timedelta

from django.utils.dateparse import parse_date
from django.utils.timezone import make_aware

from apps.appointments.models import Appointment

WORKDAY_START_HOUR = 8
WORKDAY_END_HOUR = 17
SLOT_MINUTES = 60


def advisor_availability(advisor_id, date_str: str | None):
    target_date = parse_date(date_str) if date_str else None
    if not target_date:
        return {"advisor_id": str(advisor_id), "slots": []}

    day_start = make_aware(datetime.combine(target_date, time(hour=WORKDAY_START_HOUR)))
    day_end = make_aware(datetime.combine(target_date, time(hour=WORKDAY_END_HOUR)))

    busy = list(
        Appointment.objects.filter(
            advisor_id=advisor_id,
            start_at__lt=day_end,
            end_at__gt=day_start,
        ).exclude(status=Appointment.Status.CANCELLED).values_list("start_at", "end_at")
    )

    slots = []
    cursor = day_start
    while cursor + timedelta(minutes=SLOT_MINUTES) <= day_end:
        slot_end = cursor + timedelta(minutes=SLOT_MINUTES)
        is_busy = any(start < slot_end and end > cursor for start, end in busy)
        slots.append({"start_at": cursor.isoformat(), "end_at": slot_end.isoformat(), "available": not is_busy})
        cursor = slot_end

    return {"advisor_id": str(advisor_id), "date": target_date.isoformat(), "slots": slots}


def project_availability(project_id, date_str: str | None):
    return {"project_id": str(project_id) if project_id else None, "date": date_str}
