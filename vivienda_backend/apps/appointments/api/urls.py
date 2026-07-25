from rest_framework.routers import DefaultRouter

from apps.appointments.api.views import AppointmentViewSet, AvailabilityView
from django.urls import path

router = DefaultRouter()
router.register("appointments", AppointmentViewSet, basename="appointment")

urlpatterns = router.urls + [
    path("availability/", AvailabilityView.as_view(), name="availability"),
]
