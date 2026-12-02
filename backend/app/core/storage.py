"""Atomic local filesystem storage (replaces MinIO/S3 for local Windows 11 execution)."""

from __future__ import annotations

import hashlib
import os
import tempfile
from pathlib import Path


class LocalFileStorage:
    """Content-safe local storage with path-traversal protection and atomic file replacement."""

    def __init__(self, root_dir: str | Path = "./storage") -> None:
        self.root = Path(root_dir).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _safe_resolve(self, relative_key: str) -> Path:
        candidate = (self.root / relative_key).resolve()
        if candidate != self.root and self.root not in candidate.parents:
            raise ValueError(f"Unsafe storage key outside root: {relative_key}")
        return candidate

    def write_bytes_atomic(self, relative_key: str, data: bytes) -> dict[str, object]:
        """Write bytes to a temp file in the target directory then atomically os.replace."""
        target = self._safe_resolve(relative_key)
        target.parent.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha256(data).hexdigest()

        fd, tmp_name = tempfile.mkstemp(dir=str(target.parent), prefix=".tmp_", suffix=".part")
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp_name, target)
        except Exception:
            if os.path.exists(tmp_name):
                os.unlink(tmp_name)
            raise

        return {"storage_key": relative_key, "size_bytes": len(data), "sha256": digest}

    def read_bytes(self, relative_key: str) -> bytes:
        target = self._safe_resolve(relative_key)
        return target.read_bytes()

    def check_writable(self) -> dict[str, object]:
        """Verify local storage directory exists and is writable."""
        try:
            self.root.mkdir(parents=True, exist_ok=True)
            probe = self.root / ".healthcheck.tmp"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink()
            return {"status": "up", "root": str(self.root)}
        except Exception as exc:  # noqa: BLE001
            return {"status": "down", "error": type(exc).__name__}
