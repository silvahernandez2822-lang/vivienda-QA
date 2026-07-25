from rest_framework.routers import DefaultRouter

from apps.events.api.views import LeadEventViewSet

router = DefaultRouter()
router.register("events", LeadEventViewSet, basename="event")

urlpatterns = router.urls
