from django.urls import path

from apps.analytics.api.views import (
    AdvisorInboxView,
    AdvisorLeadWorkspaceView,
    AdvisorsAnalyticsView,
    ChannelsView,
    ConversionView,
    FunnelView,
    LeadCycleTimeView,
    NurtureAnalyticsView,
    ProjectsAnalyticsView,
    Regulatory9010View,
    ScoringAnalyticsView,
)

urlpatterns = [
    path("analytics/funnel/", FunnelView.as_view(), name="analytics-funnel"),
    path("analytics/conversion/", ConversionView.as_view(), name="analytics-conversion"),
    path("analytics/channels/", ChannelsView.as_view(), name="analytics-channels"),
    path("analytics/projects/", ProjectsAnalyticsView.as_view(), name="analytics-projects"),
    path("analytics/nurture/", NurtureAnalyticsView.as_view(), name="analytics-nurture"),
    path("analytics/advisors/", AdvisorsAnalyticsView.as_view(), name="analytics-advisors"),
    path("analytics/scoring/", ScoringAnalyticsView.as_view(), name="analytics-scoring"),
    path("analytics/regulatory-90-10/", Regulatory9010View.as_view(), name="analytics-regulatory-90-10"),
    path("analytics/lead-cycle-time/", LeadCycleTimeView.as_view(), name="analytics-lead-cycle-time"),
    path("advisor/inbox/", AdvisorInboxView.as_view(), name="advisor-inbox"),
    path("advisor/leads/<uuid:lead_id>/workspace/", AdvisorLeadWorkspaceView.as_view(), name="advisor-lead-workspace"),
]
