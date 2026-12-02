"""Integration/API tests for FastAPI health and readiness probes."""

from __future__ import annotations

import importlib.util
import unittest

HAS_SQLALCHEMY = importlib.util.find_spec("sqlalchemy") is not None
HAS_REDIS = importlib.util.find_spec("redis") is not None
HAS_HTTPX = importlib.util.find_spec("httpx") is not None


@unittest.skipUnless(
    HAS_SQLALCHEMY and HAS_REDIS and HAS_HTTPX,
    "Requires sqlalchemy, redis, and httpx installed in the Python 3.12 virtualenv",
)
class TestHealthEndpoints(unittest.TestCase):
    def test_live_and_degraded_ready_probes(self) -> None:
        from unittest.mock import AsyncMock, patch

        from fastapi.testclient import TestClient

        from app.main import app

        with TestClient(app) as client:
            live_resp = client.get("/api/v1/health/live")
            self.assertEqual(live_resp.status_code, 200)
            self.assertEqual(live_resp.json()["status"], "alive")

            with (
                patch("app.core.database.db_manager.ping", new=AsyncMock(return_value={"status": "up", "select_1": 1})),
                patch("app.core.redis.redis_manager.ping", new=AsyncMock(return_value={"status": "up", "pong": True})),
            ):
                ready_resp = client.get("/api/v1/health/ready")
                self.assertEqual(ready_resp.status_code, 200)
                self.assertEqual(ready_resp.json()["status"], "ready")

            with (
                patch("app.core.database.db_manager.ping", new=AsyncMock(return_value={"status": "down", "error": "OperationalError"})),
                patch("app.core.redis.redis_manager.ping", new=AsyncMock(return_value={"status": "up", "pong": True})),
            ):
                degraded_resp = client.get("/api/v1/health/ready")
                self.assertEqual(degraded_resp.status_code, 503)
                self.assertEqual(degraded_resp.json()["status"], "degraded")


if __name__ == "__main__":
    unittest.main()
