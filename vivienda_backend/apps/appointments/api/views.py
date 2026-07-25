from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.appointments.api.serializers import AppointmentSerializer
from apps.appointments.models import Appointment
from apps.appointments.selectors import advisor_availability, project_availability
from apps.appointments.services import cancel_appointment, complete_appointment, confirm_appointment, mark_no_show, schedule_appointment
from apps.leads.models import Lead


class AvailabilityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        project_id = request.query_params.get("project_id")
        date = request.query_params.get("date")
        advisor_id = request.query_params.get("advisor_id")
        if advisor_id:
            return Response(advisor_availability(advisor_id, date))
        return Response(project_availability(project_id, date))


class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        lead = Lead.objects.get(id=request.data["lead"])
        appointment = schedule_appointment(
            lead,
            advisor_id=request.data["advisor"],
            project_id=request.data.get("project"),
            appointment_type=request.data.get("appointment_type", "visit"),
            start_at=request.data["start_at"],
            end_at=request.data["end_at"],
            location=request.data.get("location", ""),
            meeting_url=request.data.get("meeting_url", ""),
            notes=request.data.get("notes", ""),
        )
        return Response(AppointmentSerializer(appointment).data, status=201)

    @action(detail=True, methods=["post"], url_path="confirm")
    def confirm(self, request, pk=None):
        return Response(AppointmentSerializer(confirm_appointment(self.get_object())).data)

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        return Response(AppointmentSerializer(cancel_appointment(self.get_object())).data)

    @action(detail=True, methods=["post"], url_path="complete")
    def complete(self, request, pk=None):
        return Response(AppointmentSerializer(complete_appointment(self.get_object())).data)

    @action(detail=True, methods=["post"], url_path="no-show")
    def no_show(self, request, pk=None):
        return Response(AppointmentSerializer(mark_no_show(self.get_object())).data)
