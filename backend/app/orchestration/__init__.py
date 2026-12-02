"""LangGraph orchestrator and provider-independent model router contracts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True, slots=True)
class ModelGenerationRequest:
    """Provider-independent generation request."""

    task_type: str
    system_prompt: str
    user_prompt: str
    model_key: str | None = None
    temperature: float = 0.2
    timeout_seconds: float = 30.0


@dataclass(frozen=True, slots=True)
class ModelGenerationResponse:
    """Provider-independent generation response with provenance metadata."""

    provider: str
    model_name: str
    content: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    latency_ms: float | None = None


class ModelProvider(Protocol):
    """Protocol implemented by OpenAI, Ollama, and Custom SDLC LLM adapters in Phase 4+."""

    async def is_available(self) -> bool: ...

    async def generate(self, request: ModelGenerationRequest) -> ModelGenerationResponse: ...


def normalize_provider_metadata(meta: dict[str, Any]) -> dict[str, str]:
    """Strip any accidental secret keys before persisting model run provenance."""
    blocked = {"api_key", "authorization", "token", "secret"}
    return {
        str(k): str(v)
        for k, v in meta.items()
        if str(k).lower() not in blocked
    }
