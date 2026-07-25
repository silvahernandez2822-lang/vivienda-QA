from django.contrib import admin

from apps.appointments.models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("lead", "advisor", "project", "appointment_type", "status", "start_at")
    list_filter = ("status", "appointment_type")
