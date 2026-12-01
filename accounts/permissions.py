"""
Custom DRF permission classes for role-based access control.

These are used in view-level 'permission_classes' to enforce backend RBAC
in addition to the frontend's UI-level role guards.
"""
from rest_framework.permissions import BasePermission


class IsAdminOrAuditor(BasePermission):
    """Allow access to admin and auditor roles (dashboard endpoints)."""

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and getattr(request.user, 'role', None) in ('admin', 'auditor')
        )


class IsAdminOrTechnician(BasePermission):
    """Allow access to admin and technician roles (load/unload operations)."""

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and getattr(request.user, 'role', None) in ('admin', 'technician')
        )
