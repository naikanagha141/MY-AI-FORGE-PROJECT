"""Unit tests for native Windows concurrency & storage replacements (no Docker/Redis)."""

from __future__ import annotations

import asyncio
import tempfile
import unittest

from app.core.event_bus import OrgEventBus
from app.core.storage import LocalFileStorage


class TestNativeInfra(unittest.TestCase):
    def test_local_storage_atomic_write_and_traversal_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalFileStorage(tmpdir)
            meta = storage.write_bytes_atomic("proj1/doc.txt", b"hello-aiforge")
            self.assertEqual(meta["size_bytes"], 13)
            self.assertEqual(storage.read_bytes("proj1/doc.txt"), b"hello-aiforge")
            self.assertEqual(storage.check_writable()["status"], "up")

            with self.assertRaises(ValueError):
                storage.write_bytes_atomic("../../escape.txt", b"bad")

    def test_in_process_event_bus_delivers_sse_messages(self) -> None:
        async def _run() -> str:
            bus = OrgEventBus(max_queue_size=4)
            async with bus.subscribe("org-123") as queue:
                delivered = await bus.publish("org-123", "approval.decided", {"id": "a1"})
                self.assertEqual(delivered, 1)
                return await queue.get()

        msg = asyncio.run(_run())
        self.assertIn("approval.decided", msg)
        self.assertIn("a1", msg)


if __name__ == "__main__":
    unittest.main()
