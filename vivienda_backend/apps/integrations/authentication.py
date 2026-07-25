import hashlib
import hmac

from django.utils import timezone
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

API_KEY_HEADER = "X-Api-Key"
SIGNATURE_HEADER = "X-Signature"


class ApiKeyAuthentication(BaseAuthentication):
    """Authenticates external channels/integrations via `X-Api-Key`.

    A synthetic "user" backed by `ApiClient` is returned so DRF permission
    classes (role checks) keep working uniformly for humans and machines.
    """

    def authenticate(self, request):
        from apps.accounts.models import ApiClient

        api_key = request.headers.get(API_KEY_HEADER)
        if not api_key:
            return None

        client = ApiClient.objects.filter(key=api_key, is_active=True).first()
        if not client:
            raise AuthenticationFailed("Invalid API key.")

        client.last_used_at = timezone.now()
        client.save(update_fields=["last_used_at"])

        return (_ApiClientPrincipal(client), None)


class _ApiClientPrincipal:
    """Duck-typed stand-in for a Django user, backed by an ApiClient."""

    def __init__(self, client):
        self.client = client
        self.id = client.id
        self.role = client.role
        self.is_authenticated = True
        self.is_superuser = False
        self.is_staff = False

    def __str__(self):
        return f"ApiClient({self.client.name})"


def verify_hmac_signature(secret: str, body: bytes, signature: str) -> bool:
    if not secret or not signature:
        return False
    expected = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)
