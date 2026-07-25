from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.nurturing.api.views import (
    EnrollNurtureView,
    ExitNurtureView,
    LeadNurtureView,
    NurtureSegmentViewSet,
    PauseNurtureView,
    ReprofileLeadView,
    ResumeNurtureView,
)

router = DefaultRouter()
router.register("nurture-segments", NurtureSegmentViewSet, basename="nurture-segment")

urlpatterns = router.urls + [
    path("leads/<uuid:lead_id>/nurture/enroll/", EnrollNurtureView.as_view(), name="lead-nurture-enroll"),
    path("leads/<uuid:lead_id>/nurture/", LeadNurtureView.as_view(), name="lead-nurture"),
    path("leads/<uuid:lead_id>/nurture/pause/", PauseNurtureView.as_view(), name="lead-nurture-pause"),
    path("leads/<uuid:lead_id>/nurture/resume/", ResumeNurtureView.as_view(), name="lead-nurture-resume"),
    path("leads/<uuid:lead_id>/nurture/exit/", ExitNurtureView.as_view(), name="lead-nurture-exit"),
    path("leads/<uuid:lead_id>/reprofile/", ReprofileLeadView.as_view(), name="lead-reprofile"),
]
