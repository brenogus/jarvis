"""
Cliente HTTP de baixo nível para a API do Ollama.

Responsabilidade única: fazer as chamadas HTTP e retornar dados brutos.
Não contém lógica de negócio, não conhece entidades de domínio.
"""
from __future__ import annotations

import json
import logging
from typing import AsyncGenerator

import httpx

from .settings import OllamaSettings

logger = logging.getLogger("jarvis.infra.ollama.client")


class OllamaHttpClient:
    def __init__(self, settings: OllamaSettings) -> None:
        self._settings = settings
        self._base     = settings.OLLAMA_URL

    # ── helpers ────────────────────────────────────────────────────────────

    def _client(self, timeout: int) -> httpx.AsyncClient:
        return httpx.AsyncClient(timeout=timeout)

    # ── API calls ──────────────────────────────────────────────────────────

    async def get_tags(self) -> dict:
        async with self._client(self._settings.OLLAMA_HEALTH_TIMEOUT) as c:
            r = await c.get(f"{self._base}/api/tags")
            r.raise_for_status()
            return r.json()

    async def post_chat(self, payload: dict) -> dict:
        async with self._client(self._settings.OLLAMA_CHAT_TIMEOUT) as c:
            r = await c.post(f"{self._base}/api/chat", json=payload)
            r.raise_for_status()
            return r.json()

    async def stream_chat(self, payload: dict) -> AsyncGenerator[dict, None]:
        """Yields parsed JSON dicts para cada linha de streaming."""
        async with self._client(self._settings.OLLAMA_CHAT_TIMEOUT) as c:
            async with c.stream("POST", f"{self._base}/api/chat", json=payload) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    try:
                        yield json.loads(line)
                    except json.JSONDecodeError:
                        logger.warning("Linha inválida do Ollama: %r", line)
