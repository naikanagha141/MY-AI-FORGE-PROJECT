"""Role-Based Access Control (RBAC) policy matrix and baseline protection."""

from __future__ import annotations

from app.core.permissions import PermissionAction

ROLE_PERMISSIONS: dict[str, set[PermissionAction]] = {
    "org_admin": set(PermissionAction),
    "project_manager": {
        PermissionAction.VIEW,
        PermissionAction.CREATE,
        PermissionAction.EDIT,
        PermissionAction.SUBMIT_REVIEW,
        PermissionAction.APPROVE,
        PermissionAction.REJECT,
        PermissionAction.EXECUTE_SENSITIVE,
        PermissionAction.MANAGE_ACCESS,
    },
    "business_analyst": {
        PermissionAction.VIEW,
        PermissionAction.CREATE,
        PermissionAction.EDIT,
        PermissionAction.SUBMIT_REVIEW,
        PermissionAction.REJECT,
    },
    "requirements_engineer": {
        PermissionAction.VIEW,
        PermissionAction.CREATE,
        PermissionAction.EDIT,
        PermissionAction.SUBMIT_REVIEW,
        PermissionAction.REJECT,
    },
    "software_architect": {
        PermissionAction.VIEW,
        PermissionAction.CREATE,
        PermissionAction.EDIT,
        PermissionAction.SUBMIT_REVIEW,
        PermissionAction.APPROVE,
        PermissionAction.REJECT,
    },
    "ui_ux_designer": {
        PermissionAction.VIEW,
        PermissionAction.CREATE,
        PermissionAction.EDIT,
        PermissionAction.SUBMIT_REVIEW,
        PermissionAction.REJECT,
    },
    "frontend_developer": {
        PermissionAction.VIEW,
        PermissionAction.CREATE,
        PermissionAction.EDIT,
        PermissionAction.SUBMIT_REVIEW,
        PermissionAction.REJECT,
    },
    "backend_developer": {
        PermissionAction.VIEW,
        PermissionAction.CREATE,
        PermissionAction.EDIT,
        PermissionAction.SUBMIT_REVIEW,
        PermissionAction.REJECT,
    },
    "fullstack_developer": {
        PermissionAction.VIEW,
        PermissionAction.CREATE,
        PermissionAction.EDIT,
        PermissionAction.SUBMIT_REVIEW,
        PermissionAction.REJECT,
    },
    "qa_engineer": {
        PermissionAction.VIEW,
        PermissionAction.CREATE,
        PermissionAction.EDIT,
        PermissionAction.SUBMIT_REVIEW,
        PermissionAction.APPROVE,
        PermissionAction.REJECT,
    },
    "security_engineer": {
        PermissionAction.VIEW,
        PermissionAction.CREATE,
        PermissionAction.EDIT,
        PermissionAction.SUBMIT_REVIEW,
        PermissionAction.APPROVE,
        PermissionAction.REJECT,
        PermissionAction.EXECUTE_SENSITIVE,
    },
    "devops_engineer": {
        PermissionAction.VIEW,
        PermissionAction.CREATE,
        PermissionAction.EDIT,
        PermissionAction.SUBMIT_REVIEW,
        PermissionAction.APPROVE,
        PermissionAction.REJECT,
        PermissionAction.EXECUTE_SENSITIVE,
    },
    "data_analyst": {
        PermissionAction.VIEW,
        PermissionAction.CREATE,
        PermissionAction.EDIT,
        PermissionAction.SUBMIT_REVIEW,
    },
    "ml_engineer": {
        PermissionAction.VIEW,
        PermissionAction.CREATE,
        PermissionAction.EDIT,
        PermissionAction.SUBMIT_REVIEW,
        PermissionAction.APPROVE,
        PermissionAction.REJECT,
        PermissionAction.EXECUTE_SENSITIVE,
    },
}


class AuthorizationError(PermissionError):
    """Raised when a user lacks permission or tries to directly mutate an approved baseline."""


def check_permission(
    *,
    role_key: str,
    action: PermissionAction,
    artifact_status: str | None = None,
) -> None:
    """Enforce RBAC and protect APPROVED baselines from direct silent editing."""
    allowed = ROLE_PERMISSIONS.get(role_key, set())
    if action not in allowed:
        raise AuthorizationError(
            f"Role '{role_key}' is not permitted to perform '{action.value}'."
        )
    if action == PermissionAction.EDIT and artifact_status == "APPROVED":
        raise AuthorizationError(
            "Approved baseline artifacts cannot be edited directly; submit a revision proposal."
        )
