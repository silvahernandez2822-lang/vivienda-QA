from django.urls import path

from apps.profiling.api.views import (
    LeadProfileView,
    MissingFieldsView,
    NextProfilingQuestionView,
    ProfileAnswersView,
    RecalculateCompletenessView,
    VerifyFieldView,
)

urlpatterns = [
    path("leads/<uuid:lead_id>/profile/", LeadProfileView.as_view(), name="lead-profile"),
    path("leads/<uuid:lead_id>/profile/missing-fields/", MissingFieldsView.as_view(), name="lead-profile-missing-fields"),
    path("leads/<uuid:lead_id>/profile/answers/", ProfileAnswersView.as_view(), name="lead-profile-answers"),
    path("leads/<uuid:lead_id>/profile/verify-field/", VerifyFieldView.as_view(), name="lead-profile-verify-field"),
    path(
        "leads/<uuid:lead_id>/profile/recalculate-completeness/",
        RecalculateCompletenessView.as_view(),
        name="lead-profile-recalculate-completeness",
    ),
    path(
        "leads/<uuid:lead_id>/profiling/next-question/",
        NextProfilingQuestionView.as_view(),
        name="lead-profiling-next-question",
    ),
]
