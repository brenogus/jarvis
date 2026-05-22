"""
Ports (interfaces) do domínio — Dependency Inversion Principle.

Define os contratos que as camadas externas (infraestrutura) devem
implementar. O domínio não sabe COMO as coisas são feitas, só O QUÊ
precisa ser feito.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import AsyncGenerator

from ..entities.ai_model import AIModel


class ILanguageModelGateway(ABC):
    """
    Port para o gateway de modelo de linguagem.
    Qualquer provedor (Ollama, OpenAI, Anthropic…) deve implementar
    esta interface — a aplicação nunca conhece o provedor concreto.
    """

    @abstractmethod
    async def is_available(self) -> bool:
        """Verifica se o provedor está acessível."""

    @abstractmethod
    async def list_models(self) -> list[AIModel]:
        """Retorna os modelos instalados/disponíveis."""

    @abstractmethod
    async def stream_chat(
        self,
        messages: list[dict],
        model: str,
    ) -> AsyncGenerator[str, None]:
        """
        Gera tokens de resposta via streaming.
        Yields: strings de token puras (sem envelope SSE).
        """

    @abstractmethod
    async def complete_chat(
        self,
        messages: list[dict],
        model: str,
    ) -> str:
        """Retorna a resposta completa sem streaming."""


class IConversationRepository(ABC):
    """
    Port para persistência de conversas.
    Implementação atual: em memória. Futuro: SQLite, Postgres…
    """

    @abstractmethod
    async def save(self, conversation_id: str, history: list[dict]) -> None:
        """Persiste o histórico de uma conversa."""

    @abstractmethod
    async def load(self, conversation_id: str) -> list[dict] | None:
        """Carrega o histórico de uma conversa. Retorna None se não existir."""

    @abstractmethod
    async def delete(self, conversation_id: str) -> None:
        """Remove uma conversa do repositório."""
