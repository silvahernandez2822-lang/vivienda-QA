from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.assignments.api.views import (
    AcceptAssignmentView,
    AdvisorAvailabilityView,
    AdvisorViewSet,
    CompleteAssignmentView,
    LeadAssignmentListCreateView,
    ReassignAssignmentView,
)

router = DefaultRouter()
router.register("advisors", AdvisorViewSet, basename="advisor")

urlpatterns = router.urls + [
    path("advisors/<uuid:advisor_id>/availability/", AdvisorAvailabilityView.as_view(), name="advisor-availability"),
    path("leads/<uuid:lead_id>/assignments/", LeadAssignmentListCreateView.as_view(), name="lead-assignments"),
    path("assignments/<uuid:assignment_id>/accept/", AcceptAssignmentView.as_view(), name="assignment-accept"),
    path("assignments/<uuid:assignment_id>/complete/", CompleteAssignmentView.as_view(), name="assignment-complete"),
    path("assignments/<uuid:assignment_id>/reassign/", ReassignAssignmentView.as_view(), name="assignment-reassign"),
]
