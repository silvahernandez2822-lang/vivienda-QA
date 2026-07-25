"""Assigns existing leads (that have no active assignment yet) to demo
advisors, so the frontend's Advisor Inbox (`GET /api/v1/advisor/inbox/`) has
visible data right after `seed_demo_users` + a few captured/evaluated leads.

Usage:
    python manage.py seed_demo_assignment
    python manage.py seed_demo_assignment --advisor advisor_laura --limit 10
"""
import itertools

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import User
from apps.assignments.enums import AssignmentStatus
from apps.assignments.models import Assignment
from apps.leads.models import Lead


class Command(BaseCommand):
    help = "Assigns unassigned leads to demo advisors so the Advisor Inbox is populated for local testing."

    def add_arguments(self, parser):
        parser.add_argument("--advisor", type=str, default=None, help="Username of a single advisor to assign everything to.")
        parser.add_argument("--limit", type=int, default=20, help="Max number of leads to assign.")

    def handle(self, *args, **options):
        if options["advisor"]:
            advisors = list(User.objects.filter(username=options["advisor"]))
        else:
            advisors = list(User.objects.filter(is_active_advisor=True))

        if not advisors:
            self.stdout.write(
                self.style.WARNING(
                    "No active advisors found. Run `python manage.py seed_demo_users` first."
                )
            )
            return

        assigned_lead_ids = Assignment.objects.filter(
            status__in=[AssignmentStatus.PENDING, AssignmentStatus.ACCEPTED]
        ).values_list("lead_id", flat=True)

        candidate_leads = (
            Lead.objects.filter(merged_into__isnull=True)
            .exclude(id__in=assigned_lead_ids)
            .order_by("-current_score", "-created_at")[: options["limit"]]
        )

        advisor_cycle = itertools.cycle(advisors)
        created = 0
        now = timezone.now()
        for lead in candidate_leads:
            advisor = next(advisor_cycle)
            Assignment.objects.create(
                lead=lead,
                advisor=advisor,
                status=AssignmentStatus.PENDING,
                assigned_at=now,
                assignment_reason="Demo seed for Advisor Inbox testing.",
                priority=1,
                sla_due_at=now + timezone.timedelta(hours=4),
            )
            created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {created} demo assignment(s) across {len(advisors)} advisor(s)."
            )
        )
        if created == 0:
            self.stdout.write(
                self.style.WARNING(
                    "No unassigned leads were found. Capture/evaluate a lead first, then re-run this command."
                )
            )
