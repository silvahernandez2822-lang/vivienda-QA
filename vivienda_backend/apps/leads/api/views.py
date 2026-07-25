from django.utils import timezone
from django_filters import rest_framework as filters
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.common.idempotency import get_cached_response, store_response
from apps.leads.api.permissions import CanCaptureLeads, CanManageLeads
from apps.leads.api.serializers import (
    CaptureLeadRequestSerializer,
    LeadListSerializer,
    LeadSerializer,
    MergeLeadSerializer,
    StatusTransitionSerializer,
)
from apps.leads.models import Lead
from apps.leads.selectors import leads_queryset
from apps.leads.services import (
    CaptureLeadCommand,
    CaptureLeadService,
    ConsentInput,
    IdentityInput,
    MergeLeadsService,
    SourceInput,
    TransitionLeadStatusService,
)


class LeadFilter(filters.FilterSet):
    status = filters.CharFilter(field_name="status")
    source_channel = filters.CharFilter(field_name="sources__channel")
    score_min = filters.NumberFilter(field_name="current_score", lookup_expr="gte")
    project_id = filters.UUIDFilter(field_name="profile__interested_project_id")
    affiliation_status = filters.CharFilter(field_name="profile__affiliation_status")
    advisor_id = filters.UUIDFilter(field_name="owner_id")
    created_from = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_to = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    search = filters.CharFilter(method="filter_search")

    class Meta:
        model = Lead
        fields = ["status"]

    def filter_search(self, queryset, name, value):
        from django.db.models import Q

        return queryset.filter(
            Q(primary_phone__icontains=value) | Q(primary_email__icontains=value) | Q(preferred_name__icontains=value)
        )


class LeadViewSet(viewsets.ModelViewSet):
    serializer_class = LeadSerializer
    filterset_class = LeadFilter
    ordering_fields = ["created_at", "current_score", "next_action_at"]
    permission_classes = [CanManageLeads]

    def get_queryset(self):
        return leads_queryset().select_related("profile", "owner").prefetch_related("identities", "sources", "consents")

    def get_serializer_class(self):
        if self.action == "list":
            return LeadListSerializer
        return LeadSerializer

    def get_permissions(self):
        if self.action == "create":
            return [CanCaptureLeads()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        """POST /api/v1/leads/ — create or consolidate a lead (idempotent)."""
        idempotency_key = request.headers.get("Idempotency-Key", "")
        endpoint = request.path
        cached = get_cached_response(idempotency_key, endpoint)
        if cached:
            status_code, body = cached
            return Response(body, status=status_code)

        serializer = CaptureLeadRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        identities_data = serializer.get_identity_inputs()
        source_data = serializer.validated_data.get("source", {})
        consents_data = serializer.validated_data.get("consents", [])

        command = CaptureLeadCommand(
            identities=[IdentityInput(**i) for i in identities_data],
            source=SourceInput(
                channel=source_data.get("channel"),
                source=source_data.get("source", ""),
                medium=source_data.get("medium", ""),
                campaign=source_data.get("campaign", ""),
                campaign_id=source_data.get("campaign_id", ""),
                adset_id=source_data.get("adset_id", ""),
                ad_id=source_data.get("ad_id", ""),
                landing_page=source_data.get("landing_page", ""),
                referrer=source_data.get("referrer", ""),
                external_lead_id=source_data.get("external_lead_id", ""),
                captured_at=source_data.get("captured_at") or timezone.now(),
                raw_payload=source_data.get("raw_payload", {}),
            ),
            profile_seed=serializer.validated_data.get("profile", {}),
            consents=[ConsentInput(**c) for c in consents_data],
            idempotency_key=idempotency_key,
        )
        lead, dedup = CaptureLeadService().execute(command)

        body = {
            "id": str(lead.id),
            "status": lead.status,
            "deduplication": dedup,
            "next_action": "start_profiling" if lead.status != Lead.Status.NEW else "await_capture",
        }
        response_status = status.HTTP_200_OK if dedup["matched_existing_lead"] else status.HTTP_201_CREATED
        store_response(idempotency_key, endpoint, response_status, body)
        return Response(body, status=response_status)

    @action(detail=False, methods=["post"], url_path="capture", permission_classes=[CanCaptureLeads])
    def quick_capture(self, request):
        """POST /api/v1/leads/capture/ — minimal payload capture for channels
        that only send phone, name and campaign."""
        data = request.data
        command = CaptureLeadCommand(
            identities=[IdentityInput(identity_type="phone", raw_value=data.get("phone", ""))],
            source=SourceInput(
                channel=data.get("channel", "landing"),
                campaign=data.get("campaign", ""),
                external_lead_id=data.get("external_lead_id", ""),
                captured_at=timezone.now(),
            ),
            profile_seed={"preferred_name": data.get("name", "")},
        )
        lead, dedup = CaptureLeadService().execute(command)
        return Response(
            {"id": str(lead.id), "status": lead.status, "deduplication": dedup},
            status=status.HTTP_200_OK if dedup["matched_existing_lead"] else status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], url_path="merge")
    def merge(self, request, pk=None):
        primary = self.get_object()
        serializer = MergeLeadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        duplicate = Lead.objects.get(id=serializer.validated_data["duplicate_lead_id"])
        MergeLeadsService().execute(
            primary=primary,
            duplicate=duplicate,
            actor_type="advisor",
            actor_id=str(getattr(request.user, "id", "")),
        )
        return Response(LeadSerializer(primary).data)

    @action(detail=True, methods=["post"], url_path="status-transition")
    def status_transition(self, request, pk=None):
        lead = self.get_object()
        serializer = StatusTransitionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        TransitionLeadStatusService().execute(
            lead=lead,
            target_status=serializer.validated_data["target_status"],
            actor_type="advisor",
            actor_id=str(getattr(request.user, "id", "")),
            reason=serializer.validated_data.get("reason", ""),
        )
        return Response(LeadSerializer(lead).data)

    @action(detail=True, methods=["get"], url_path="timeline")
    def timeline(self, request, pk=None):
        from apps.leads.timeline import build_lead_timeline

        return Response(build_lead_timeline(pk))

    @action(detail=True, methods=["get"], url_path="summary")
    def summary(self, request, pk=None):
        from apps.leads.timeline import build_lead_summary

        return Response(build_lead_summary(pk))

    @action(detail=True, methods=["get"], url_path="next-best-action")
    def next_best_action(self, request, pk=None):
        from apps.decisions.selectors import current_decision_for_lead

        decision = current_decision_for_lead(pk)
        if not decision:
            return Response({"next_best_action": None})
        return Response(
            {
                "next_best_action": decision.next_action,
                "decision_type": decision.decision_type,
                "explanation": decision.explanation,
                "reason_codes": decision.reason_codes,
            }
        )
