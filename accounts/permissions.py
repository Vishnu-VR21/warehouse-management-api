
from rest_framework.permissions import BasePermission


def is_admin(user):
    return (
        user.is_authenticated
        and (
            user.role == "admin"
            or user.is_superuser
        )
    )


class IsAdminRole(BasePermission):

    def has_permission(self, request, view):
        return is_admin(request.user)


class IsAuditorOrAdmin(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and (
                request.user.role == "auditor"
                or is_admin(request.user)
            )
        )


class IsTechnicianOrAdmin(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and (
                request.user.role == "technician"
                or is_admin(request.user)
            )
        )
