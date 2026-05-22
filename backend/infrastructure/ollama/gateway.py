"""
Adaptador Ollama — implementa ILanguageModelGateway.

Esta é a ponte entre o domínio (port) e o Ollama (infraestrutura).
Traduz entidades de domínio ↔ formato da API do Ollama.
"""
from __future__ import annotations

import logging
from typing import AsyncGenerator

from ...domain.entities.ai_model import AIModel
from ...domain.ports.interfaces import ILanguageModelGateway
from .client import OllamaHttpClient

logger = logging.getLogger("jarvis.infra.ollama.gateway")


class OllamaGateway(ILanguageModelGateway):
    def __init__(self, client: OllamaHttpClient) -> None:
        self._client = client

    async def is_available(self) -> bool:
        try:
            await self._client.get_tags()
            return True
        except Exception as exc:
            logger.debug("Ollama indisponível: %s", exc)
            return False

    async def list_models(self) -> list[AIModel]:
        data = await self._client.get_tags()
        return [AIModel(name=m["name"]) for m in data.get("models", [])]

    async def stream_chat(
        self,
        messages: list[dict],
        model: str,
    ) -> AsyncGenerator[str, None]:
        # ✅ async generator direto — sem função interna, sem return
        payload = {"model": model, "messages": messages, "stream": True}
        async for chunk in self._client.stream_chat(payload):
            token = chunk.get("message", {}).get("content", "")
            if token:
                yield token
            if chunk.get("done"):
                return

    async def complete_chat(self, messages: list[dict], model: str) -> str:
        payload = {"model": model, "messages": messages, "stream": False}
        data = await self._client.post_chat(payload)
        return data.get("message", {}).get("content", "")
