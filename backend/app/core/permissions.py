"""Core RBAC permission primitives."""

from __future__ import annotations

from enum import StrEnum


class PermissionAction(StrEnum):
    """Eight core RBAC permission primitives defined in Phase 1 Functional Spec."""

    VIEW = "view"
    CREATE = "create"
    EDIT = "edit"
    SUBMIT_REVIEW = "submit_review"
    APPROVE = "approve"
    REJECT = "reject"
    EXECUTE_SENSITIVE = "execute_sensitive"
    MANAGE_ACCESS = "manage_access"
