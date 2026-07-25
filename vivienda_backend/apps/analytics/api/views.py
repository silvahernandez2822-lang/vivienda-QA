from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.analytics import selectors


def _filters_from_request(request):
    params = request.query_params
    return {
        "channel": params.get("channel"),
        "campaign": params.get("campaign"),
        "project_id": params.get("project_id"),
        "affiliation": params.get("affiliation"),
        "status": params.get("status"),
        "date_from": params.get("date_from"),
        "date_to": params.get("date_to"),
    }


class BaseAnalyticsView(APIView):
    permission_classes = [IsAuthenticated]
    selector = None

    def get(self, request):
        return Response(self.selector(_filters_from_request(request)))


class FunnelView(BaseAnalyticsView):
    selector = staticmethod(selectors.funnel)


class ConversionView(BaseAnalyticsView):
    selector = staticmethod(selectors.conversion)


class ChannelsView(BaseAnalyticsView):
    selector = staticmethod(selectors.by_channel)


class ProjectsAnalyticsView(BaseAnalyticsView):
    selector = staticmethod(selectors.by_project)


class NurtureAnalyticsView(BaseAnalyticsView):
    selector = staticmethod(selectors.nurture_metrics)


class AdvisorsAnalyticsView(BaseAnalyticsView):
    selector = staticmethod(selectors.advisor_metrics)


class ScoringAnalyticsView(BaseAnalyticsView):
    selector = staticmethod(selectors.scoring_metrics)


class Regulatory9010View(BaseAnalyticsView):
    selector = staticmethod(selectors.regulatory_90_10)


class LeadCycleTimeView(BaseAnalyticsView):
    selector = staticmethod(selectors.lead_cycle_time)


class AdvisorInboxView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        advisor_id = request.query_params.get("advisor_id") or getattr(request.user, "id", None)
        return Response(selectors.advisor_inbox(advisor_id))


class AdvisorLeadWorkspaceView(APIView):
    """Single optimized response for the advisor's lead dossier (spec 25 and
    the frontend contract in `cursor_frontend_instructions.md`, section 4:
    `AdvisorWorkspaceResponse`). Shape is intentionally flat and pre-joined so
    the Lead Workspace 360 screen never needs more than this one request:

        {
          lead: {...},              # matches the frontend `Lead` interface
          profile: {...} | null,
          score: {value, grade, factors: ScoreFactor[]} | null,
          recommendations: ProjectRecommendation[],
          next_best_action: str | null,
          timeline: LeadEvent[],
          # bonus fields the frontend may use later (appointments, next_actions)
        }
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, lead_id):
        from apps.appointments.models import Appointment
        from apps.decisions.selectors import current_decision_for_lead
        from apps.events.models import LeadEvent
        from apps.leads.api.serializers import LeadSerializer
        from apps.leads.models import Lead
        from apps.profiling.api.serializers import LeadProfileSerializer

        lead = (
            Lead.objects.select_related("profile", "owner")
            .prefetch_related(
                "scores__factors",
                "recommendation_runs__recommendations__project",
            )
            .get(id=lead_id)
        )

        profile = getattr(lead, "profile", None)
        profile_data = LeadProfileSerializer(profile).data if profile else None

        latest_score = lead.scores.order_by("-calculated_at").first()
        score_data = None
        if latest_score:
            score_data = {
                "value": latest_score.score,
                "grade": latest_score.grade,
                "factors": [
                    {
                        "code": f.code,
                        "label": f.label,
                        "contribution": f.contribution,
                        "direction": f.direction,
                        "explanation": f.explanation,
                    }
                    for f in latest_score.factors.all()
                ],
            }

        latest_run = lead.recommendation_runs.order_by("-generated_at").first()
        recommendations_data = []
        if latest_run:
            recommendations_data = [
                {
                    "project_id": str(r.project_id),
                    "name": r.project.name,
                    "compatibility_score": r.compatibility_score,
                    "eligible": r.eligible,
                    "reasons": r.reasons,
                    "blockers": r.blockers,
                    "estimated_financing": r.estimated_financing,
                }
                for r in latest_run.recommendations.order_by("rank")
            ]

        events = LeadEvent.objects.filter(lead_id=lead_id).order_by("-occurred_at")[:50]
        timeline_data = [
            {
                "id": str(e.id),
                "event_type": e.event_type,
                "occurred_at": e.occurred_at,
                "actor_type": e.actor_type,
                "payload": e.payload,
            }
            for e in events
        ]

        appointments = list(
            Appointment.objects.filter(lead_id=lead_id).order_by("-start_at").values(
                "id", "appointment_type", "status", "start_at", "end_at", "location"
            )
        )
        decision = current_decision_for_lead(lead_id)

        return Response(
            {
                "lead": LeadSerializer(lead).data,
                "profile": profile_data,
                "score": score_data,
                "recommendations": recommendations_data,
                "next_best_action": (decision.next_action if decision else None) or lead.current_decision or None,
                "timeline": timeline_data,
                # Bonus fields (not in the minimal spec interface, additive only):
                "appointments": appointments,
                "next_actions": {
                    "decision_type": decision.decision_type if decision else None,
                    "next_action": decision.next_action if decision else None,
                    "explanation": decision.explanation if decision else None,
                },
            }
        )
