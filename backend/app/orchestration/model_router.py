"""Provider-independent Model Router across OpenAI GPT, Ollama, and Custom SDLC LLM."""

from __future__ import annotations

import os
import time
from typing import Any

import httpx

from app.core.config import get_settings
from app.orchestration import ModelGenerationRequest, ModelGenerationResponse


class ProviderUnavailableError(RuntimeError):
    """Raised when a configured LLM provider is missing credentials or unreachable."""


class OpenAIProvider:
    name = "openai"

    def __init__(self, model_name: str | None = None) -> None:
        settings = get_settings()
        self.model_name = model_name or settings.openai_default_model

    async def is_available(self) -> bool:
        return bool(os.getenv("OPENAI_API_KEY"))

    async def generate(self, request: ModelGenerationRequest) -> ModelGenerationResponse:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ProviderUnavailableError("OPENAI_API_KEY is not configured on backend.")
        start = time.perf_counter()
        async with httpx.AsyncClient(timeout=request.timeout_seconds) as client:
            resp = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={
                    "model": request.model_key or self.model_name,
                    "temperature": request.temperature,
                    "messages": [
                        {"role": "system", "content": request.system_prompt},
                        {"role": "user", "content": request.user_prompt},
                    ],
                },
            )
            resp.raise_for_status()
            data = resp.json()
        latency = (time.perf_counter() - start) * 1000.0
        usage = data.get("usage", {})
        return ModelGenerationResponse(
            provider=self.name,
            model_name=str(data.get("model", self.model_name)),
            content=str(data["choices"][0]["message"]["content"]),
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
            latency_ms=round(latency, 2),
        )


class OllamaProvider:
    name = "ollama"

    def __init__(self, model_name: str | None = None) -> None:
        settings = get_settings()
        self.base_url = settings.ollama_base_url.rstrip("/")
        self.model_name = model_name or settings.ollama_default_model

    async def is_available(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                resp = await client.get(f"{self.base_url}/api/tags")
                return resp.status_code == 200
        except Exception:  # noqa: BLE001
            return False

    async def generate(self, request: ModelGenerationRequest) -> ModelGenerationResponse:
        target_model = request.model_key or self.model_name
        start = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=request.timeout_seconds) as client:
                resp = await client.post(
                    f"{self.base_url}/api/chat",
                    json={
                        "model": target_model,
                        "stream": False,
                        "options": {"temperature": request.temperature},
                        "messages": [
                            {"role": "system", "content": request.system_prompt},
                            {"role": "user", "content": request.user_prompt},
                        ],
                    },
                )
                resp.raise_for_status()
                data = resp.json()
        except Exception as exc:
            raise ProviderUnavailableError(f"Ollama inference unavailable: {exc}") from exc
        latency = (time.perf_counter() - start) * 1000.0
        return ModelGenerationResponse(
            provider=self.name,
            model_name=str(data.get("model", target_model)),
            content=str(data.get("message", {}).get("content", "")),
            prompt_tokens=data.get("prompt_eval_count"),
            completion_tokens=data.get("eval_count"),
            latency_ms=round(latency, 2),
        )


class CustomSDLCLLMProvider:
    name = "custom_sdlc"

    def __init__(self) -> None:
        self.endpoint = os.getenv("CUSTOM_LLM_ENDPOINT", "http://localhost:8001").rstrip("/")

    async def is_available(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                resp = await client.get(f"{self.endpoint}/health")
                return resp.status_code == 200
        except Exception:  # noqa: BLE001
            return False

    async def generate(self, request: ModelGenerationRequest) -> ModelGenerationResponse:
        start = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=request.timeout_seconds) as client:
                resp = await client.post(
                    f"{self.endpoint}/v1/generate",
                    json={
                        "task_type": request.task_type,
                        "system_prompt": request.system_prompt,
                        "user_prompt": request.user_prompt,
                        "temperature": request.temperature,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
        except Exception as exc:
            raise ProviderUnavailableError(f"Custom SDLC LLM unavailable: {exc}") from exc
        latency = (time.perf_counter() - start) * 1000.0
        return ModelGenerationResponse(
            provider=self.name,
            model_name=str(data.get("model_name", "ai-forge-sdlc-lora")),
            content=str(data.get("content", "")),
            latency_ms=round(latency, 2),
        )


class ModelRouter:
    """Routes agent generation requests across configured providers with fallback & provenance."""

    def __init__(self, providers: dict[str, Any] | None = None) -> None:
        self._providers = providers or {
            "openai": OpenAIProvider(),
            "ollama": OllamaProvider(),
            "custom_sdlc": CustomSDLCLLMProvider(),
        }

    async def list_availability(self) -> dict[str, bool]:
        return {name: await p.is_available() for name, p in self._providers.items()}

    async def generate(
        self,
        request: ModelGenerationRequest,
        *,
        preferred_provider: str = "auto",
    ) -> ModelGenerationResponse:
        order = (
            [preferred_provider]
            if preferred_provider != "auto" and preferred_provider in self._providers
            else ["custom_sdlc", "ollama", "openai"]
        )
        errors: list[str] = []
        for provider_name in order:
            provider = self._providers[provider_name]
            try:
                if await provider.is_available():
                    return await provider.generate(request)
                errors.append(f"{provider_name}: unavailable")
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{provider_name}: {exc}")
        raise ProviderUnavailableError(
            "No configured LLM provider succeeded (" + "; ".join(errors) + ")."
        )
