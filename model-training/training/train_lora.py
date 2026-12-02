"""PEFT/LoRA training entry point for AI-FORGE Custom SDLC LLM (requires GPU + transformers + peft)."""

from __future__ import annotations

import importlib.util
import sys


def main() -> int:
    missing = [pkg for pkg in ("torch", "transformers", "peft", "trl") if importlib.util.find_spec(pkg) is None]
    if missing:
        print(
            f"Cannot run LoRA fine-tuning locally; missing packages: {', '.join(missing)}. "
            "Run on a GPU machine with Python 3.12 and ML dependencies installed."
        )
        return 1
    print("All ML training dependencies present. Load dataset from object storage before fitting.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
