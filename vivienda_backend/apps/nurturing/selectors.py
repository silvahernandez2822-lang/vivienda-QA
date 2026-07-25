from django.utils import timezone

from apps.nurturing.models import NurtureEnrollment, NurtureStep


def active_enrollment_for_lead(lead_id):
    return NurtureEnrollment.objects.filter(lead_id=lead_id, status="active").order_by("-enrolled_at").first()


def due_steps():
    return NurtureStep.objects.filter(status="pending", scheduled_at__lte=timezone.now(), enrollment__status="active")
