from django.db import models

from apps.appointments.enums import AppointmentStatus, AppointmentType
from apps.common.models import TimeStampedModel


class Appointment(TimeStampedModel):
    Type = AppointmentType
    Status = AppointmentStatus

    lead = models.ForeignKey("leads.Lead", related_name="appointments", on_delete=models.CASCADE)
    advisor = models.ForeignKey("accounts.User", on_delete=models.PROTECT, related_name="appointments")
    project = models.ForeignKey("projects.Project", null=True, blank=True, on_delete=models.SET_NULL)
    appointment_type = models.CharField(max_length=24, choices=AppointmentType.choices, default=AppointmentType.VISIT)
    status = models.CharField(max_length=24, choices=AppointmentStatus.choices, default=AppointmentStatus.SCHEDULED)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    location = models.CharField(max_length=255, blank=True)
    meeting_url = models.URLField(blank=True)
    notes = models.TextField(blank=True)
    external_calendar_id = models.CharField(max_length=255, blank=True)

    class Meta:
        app_label = "appointments"
        indexes = [models.Index(fields=["advisor", "start_at"])]
        ordering = ["start_at"]

    def __str__(self):
        return f"{self.lead_id} @ {self.start_at}"
