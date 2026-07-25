from rest_framework.permissions import BasePermission

from apps.common.permissions import user_has_role


class CanCaptureLeads(BasePermission):
    """Channels/integrations and internal staff can capture leads."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)


class CanManageLeads(BasePermission):
    def has_permission(self, request, view):
        return user_has_role(
            request.user, "admin", "operations_manager", "sales_manager", "advisor", "auditor", "data_analyst"
        )
