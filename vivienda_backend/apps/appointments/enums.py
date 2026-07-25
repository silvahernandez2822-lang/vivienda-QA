from django.db import models


class AppointmentType(models.TextChoices):
    VISIT = "visit", "Visita"
    CALL = "call", "Llamada"
    VIRTUAL_MEETING = "virtual_meeting", "Reunión virtual"
    GENERAL = "general", "Cita general"


class AppointmentStatus(models.TextChoices):
    SCHEDULED = "scheduled", "Agendada"
    CONFIRMED = "confirmed", "Confirmada"
    COMPLETED = "completed", "Completada"
    CANCELLED = "cancelled", "Cancelada"
    NO_SHOW = "no_show", "No asistió"
