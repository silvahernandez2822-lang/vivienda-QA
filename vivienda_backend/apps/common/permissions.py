from rest_framework.permissions import BasePermission

SAFE_ROLES = {
    "admin",
    "operations_manager",
    "sales_manager",
    "advisor",
    "marketing_analyst",
    "data_analyst",
    "integration_client",
    "auditor",
}


def user_has_role(user, *roles):
    if not getattr(user, "is_authenticated", False):
        return False
    if getattr(user, "is_superuser", False):
        return True
    return getattr(user, "role", None) in roles


class HasRole(BasePermission):
    """Factory-style permission: `HasRole.for_roles("admin", "sales_manager")`."""

    allowed_roles: tuple = ()

    def has_permission(self, request, view):
        return user_has_role(request.user, *self.allowed_roles)

    @classmethod
    def for_roles(cls, *roles):
        return type("HasRoleFor" + "".join(r.title() for r in roles), (cls,), {"allowed_roles": roles})


class IsBusinessAdmin(HasRole):
    allowed_roles = ("admin", "operations_manager")


class IsIntegrationClient(BasePermission):
    def has_permission(self, request, view):
        return user_has_role(request.user, "integration_client", "admin")
