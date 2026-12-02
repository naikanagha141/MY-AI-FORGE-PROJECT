"""SDLC dataset preprocessing: deduplication, PII scrubbing, normalization, and deterministic splits."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
SECRET_RE = re.compile(r"\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,})\b")


@dataclass(frozen=True, slots=True)
class SDLCExample:
    task_type: str
    instruction: str
    input_text: str
    output_text: str
    license_name: str


def scrub_sensitive_text(text: str) -> str:
    """Remove emails and common API token patterns before training."""
    text = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    return SECRET_RE.sub("[REDACTED_SECRET]", text)


def prepare_sdlc_dataset(
    examples: list[SDLCExample],
) -> dict[str, list[SDLCExample]]:
    """Deduplicate, scrub sensitive strings, and split into train/val/test."""
    seen_hashes: set[str] = set()
    cleaned: list[SDLCExample] = []

    for ex in examples:
        clean_in = scrub_sensitive_text(" ".join(ex.input_text.split()))
        clean_out = scrub_sensitive_text(" ".join(ex.output_text.split()))
        fingerprint = hashlib.sha256(f"{ex.task_type}:{clean_in}:{clean_out}".encode()).hexdigest()
        if fingerprint in seen_hashes:
            continue
        seen_hashes.add(fingerprint)
        cleaned.append(
            SDLCExample(
                task_type=ex.task_type,
                instruction=ex.instruction.strip(),
                input_text=clean_in,
                output_text=clean_out,
                license_name=ex.license_name,
            )
        )

    n = len(cleaned)
    train_end = int(n * 0.8)
    val_end = int(n * 0.9)
    return {
        "train": cleaned[:train_end],
        "validation": cleaned[train_end:val_end],
        "test": cleaned[val_end:],
    }
