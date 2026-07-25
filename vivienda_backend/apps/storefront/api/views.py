from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.projects.enums import ProjectStatus
from apps.projects.models import Project
from apps.storefront import services
from apps.storefront.serializers import (
    ChatMessageRequestSerializer,
    ChatStartRequestSerializer,
    PublicProjectDetailSerializer,
    PublicProjectListSerializer,
)


class PublicProjectListView(ListAPIView):
    """Public, unauthenticated catalog for the storefront — never hardcoded
    on the frontend: it's the exact same `Project` table the CRM uses,
    filtered to what's safe/relevant to show publicly."""

    serializer_class = PublicProjectListSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return Project.objects.filter(status__in=[ProjectStatus.ACTIVE, ProjectStatus.PAUSED]).order_by("name")


class PublicProjectDetailView(RetrieveAPIView):
    serializer_class = PublicProjectDetailSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"
    queryset = Project.objects.all()


class ChatStartView(APIView):
    """First interaction of the acquisition journey: creates the Lead
    immediately (spec: 'the first interaction should create a Lead') and
    opens the conversation. Idempotent per browser session is left to the
    frontend (it stores conversation_id and reuses it), matching the 'never
    recreate leads' rule."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ChatStartRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        result = services.start_chat(
            project_slug=data.get("project_slug") or None,
            utm={
                "utm_source": data.get("utm_source", ""),
                "utm_medium": data.get("utm_medium", ""),
                "utm_campaign": data.get("utm_campaign", ""),
                "landing_page": data.get("landing_page", ""),
                "referrer": data.get("referrer", ""),
            },
        )
        return Response(result, status=status.HTTP_201_CREATED)


class ChatMessageView(APIView):
    """Every customer message: logs it, asks the AI advisor for a reply +
    hidden extraction, applies whatever new facts were learned to the real
    Lead/Profile (which in turn drives rules/scoring/recommendations/
    decisions automatically), and returns only the customer-safe reply."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ChatMessageRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        result = services.post_message(
            conversation_id=data["conversation_id"],
            text=data["message"],
        )
        return Response(result, status=status.HTTP_200_OK)
