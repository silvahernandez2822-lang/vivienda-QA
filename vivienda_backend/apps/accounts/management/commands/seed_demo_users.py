import secrets

from django.core.management.base import BaseCommand

from apps.accounts.enums import Role
from apps.accounts.models import ApiClient, User

DEMO_USERS = [
    {"username": "admin", "email": "admin@leadintelligence.local", "role": Role.ADMIN, "is_staff": True, "is_superuser": True},
    {"username": "ops_manager", "email": "ops@leadintelligence.local", "role": Role.OPERATIONS_MANAGER},
    {"username": "sales_manager", "email": "sales@leadintelligence.local", "role": Role.SALES_MANAGER},
    {"username": "advisor_laura", "email": "laura.advisor@leadintelligence.local", "role": Role.ADVISOR, "is_active_advisor": True},
    {"username": "advisor_carlos", "email": "carlos.advisor@leadintelligence.local", "role": Role.ADVISOR, "is_active_advisor": True},
    {"username": "data_analyst", "email": "data@leadintelligence.local", "role": Role.DATA_ANALYST},
    {"username": "auditor", "email": "auditor@leadintelligence.local", "role": Role.AUDITOR},
]

DEMO_PASSWORD = "ChangeMe123!"


class Command(BaseCommand):
    help = "Seeds demo internal users/advisors and one integration API client for local development."

    def handle(self, *args, **options):
        for data in DEMO_USERS:
            user, created = User.objects.get_or_create(
                username=data["username"],
                defaults={
                    "email": data["email"],
                    "role": data["role"],
                    "is_staff": data.get("is_staff", False),
                    "is_superuser": data.get("is_superuser", False),
                    "is_active_advisor": data.get("is_active_advisor", False),
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()

        api_key = secrets.token_hex(16)
        ApiClient.objects.update_or_create(
            name="Demo Channel Integration",
            defaults={"key": api_key, "secret_hash": secrets.token_hex(32), "channel": "landing", "role": Role.INTEGRATION_CLIENT},
        )

        self.stdout.write(self.style.SUCCESS(f"Seeded {len(DEMO_USERS)} demo users (password: {DEMO_PASSWORD})."))
        self.stdout.write(self.style.SUCCESS(f"Demo integration API key: {api_key}"))
