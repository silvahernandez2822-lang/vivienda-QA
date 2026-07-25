from django.db.models import Count, Q

from apps.accounts.models import User


def active_advisors(project_id=None, zone=None):
    qs = User.objects.filter(is_active_advisor=True, is_active=True)
    if project_id:
        qs = qs.filter(Q(project_focus__contains=[str(project_id)]) | Q(project_focus=[]))
    if zone:
        qs = qs.filter(Q(zones__contains=[zone]) | Q(zones=[]))
    return qs


def advisors_with_current_load():
    from apps.assignments.enums import AssignmentStatus

    return active_advisors().annotate(
        current_load=Count(
            "assignments",
            filter=Q(assignments__status__in=[AssignmentStatus.PENDING, AssignmentStatus.ACCEPTED]),
        )
    )
