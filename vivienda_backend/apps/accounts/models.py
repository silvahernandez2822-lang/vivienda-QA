import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.accounts.enums import Role


class User(AbstractUser):
    """Internal platform user: advisors, managers, analysts, admins.

    Authentication for internal users is JWT/OIDC based (see SIMPLE_JWT
    settings); external channels authenticate via API key/HMAC instead
    (see apps.integrations.authentication).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=32, choices=Role.choices, default=Role.ADVISOR)
    phone = models.CharField(max_length=32, blank=True)
    is_active_advisor = models.BooleanField(default=False)
    max_concurrent_leads = models.PositiveIntegerField(default=20)
    zones = models.JSONField(default=list, blank=True)
    project_focus = models.JSONField(default=list, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return self.get_full_name() or self.username


class ApiClient(models.Model):
    """API key credential issued to an external channel/integration.

    `key` is the public identifier sent in the `X-Api-Key` header;
    `secret_hash` is used to validate HMAC-signed webhook payloads.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120)
    key = models.CharField(max_length=64, unique=True, db_index=True)
    secret_hash = models.CharField(max_length=128)
    channel = models.CharField(max_length=32, blank=True)
    role = models.CharField(max_length=32, choices=Role.choices, default=Role.INTEGRATION_CLIENT)
    is_active = models.BooleanField(default=True)
    allowed_ips = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.name
