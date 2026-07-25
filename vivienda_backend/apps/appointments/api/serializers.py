from rest_framework import serializers

from apps.appointments.models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = [
            "id",
            "lead",
            "advisor",
            "project",
            "appointment_type",
            "status",
            "start_at",
            "end_at",
            "location",
            "meeting_url",
            "notes",
            "external_calendar_id",
        ]
