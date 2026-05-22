"""
Repositório de conversas em memória.

Implementa IConversationRepository sem nenhuma dependência de banco de dados.
Troca por SQLite/Postgres futuramente sem alterar nenhuma outra camada.
"""
from __future__ import annotations

import logging

from ...domain.ports.interfaces import IConversationRepository

logger = logging.getLogger("jarvis.infra.persistence.memory")


class InMemoryConversationRepository(IConversationRepository):
    def __init__(self) -> None:
        self._store: dict[str, list[dict]] = {}

    async def save(self, conversation_id: str, history: list[dict]) -> None:
        self._store[conversation_id] = history
        logger.debug("Conversa %s salva (%d msgs)", conversation_id, len(history))

    async def load(self, conversation_id: str) -> list[dict] | None:
        return self._store.get(conversation_id)

    async def delete(self, conversation_id: str) -> None:
        self._store.pop(conversation_id, None)
        logger.debug("Conversa %s removida", conversation_id)
