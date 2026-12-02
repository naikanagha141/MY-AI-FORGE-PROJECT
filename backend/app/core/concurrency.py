"""Concurrency primitives: Optimistic Concurrency Control (OCC) and conflict errors."""

from __future__ import annotations

from typing import Any


class ConflictError(Exception):
    """Raised when an optimistic version check or unique constraint detects a stale/concurrent write."""

    def __init__(
        self,
        message: str = "Resource was modified concurrently by another operation.",
        *,
        resource_type: str | None = None,
        resource_id: str | None = None,
        expected_version: int | None = None,
        actual_version: int | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.resource_type = resource_type
        self.resource_id = resource_id
        self.expected_version = expected_version
        self.actual_version = actual_version

    def to_detail(self) -> dict[str, Any]:
        """Serialize conflict details for HTTP 409 responses."""
        return {
            "code": "VERSION_CONFLICT",
            "message": self.message,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "expected_version": self.expected_version,
            "actual_version": self.actual_version,
        }


def assert_expected_version(
    *,
    resource_type: str,
    resource_id: str,
    expected_version: int,
    actual_version: int,
) -> None:
    """Verify optimistic concurrency version before applying a domain transition."""
    if expected_version != actual_version:
        raise ConflictError(
            f"{resource_type} '{resource_id}' changed from version {expected_version} to {actual_version}.",
            resource_type=resource_type,
            resource_id=resource_id,
            expected_version=expected_version,
            actual_version=actual_version,
        )
