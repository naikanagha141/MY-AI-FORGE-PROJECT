"""Unit tests for configuration, optimistic concurrency control, and provenance hygiene."""

from __future__ import annotations

import unittest

from app.core.concurrency import ConflictError, assert_expected_version
from app.core.config import Settings
from app.orchestration import normalize_provider_metadata


class TestFoundationCore(unittest.TestCase):
    def test_settings_defaults_load_cleanly(self) -> None:
        settings = Settings()
        self.assertEqual(settings.app_name, "AI-FORGE")
        self.assertEqual(settings.api_v1_prefix, "/api/v1")
        self.assertIn("http://localhost:3000", settings.cors_origins)

    def test_assert_expected_version_passes_when_matching(self) -> None:
        assert_expected_version(
            resource_type="Artifact",
            resource_id="art-1",
            expected_version=3,
            actual_version=3,
        )

    def test_assert_expected_version_raises_conflict_on_stale_write(self) -> None:
        with self.assertRaises(ConflictError) as ctx:
            assert_expected_version(
                resource_type="Artifact",
                resource_id="art-1",
                expected_version=2,
                actual_version=3,
            )
        detail = ctx.exception.to_detail()
        self.assertEqual(detail["code"], "VERSION_CONFLICT")
        self.assertEqual(detail["expected_version"], 2)
        self.assertEqual(detail["actual_version"], 3)

    def test_normalize_provider_metadata_strips_secrets(self) -> None:
        cleaned = normalize_provider_metadata(
            {
                "provider": "openai",
                "model": "gpt-4o-mini",
                "api_key": "sk-secret",
                "Authorization": "Bearer abc",
            }
        )
        self.assertEqual(cleaned, {"provider": "openai", "model": "gpt-4o-mini"})


if __name__ == "__main__":
    unittest.main()
