"""
Entidade de domínio: Message.

Representa uma mensagem dentro de uma conversa.
Não depende de nenhum framework ou biblioteca externa.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4


class Role(str, Enum):
    USER      = "user"
    ASSISTANT = "assistant"
    SYSTEM    = "system"


@dataclass(frozen=True)
class Message:
    role:       Role
    content:    str
    id:         UUID     = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    # ── Regras de negócio puras ─────────────────────────────────────────────

    def is_empty(self) -> bool:
        return not self.content.strip()

    def with_content(self, content: str) -> "Message":
        """Retorna uma nova Message com conteúdo substituído (imutabilidade)."""
        return Message(role=self.role, content=content)

    # ── Factories ───────────────────────────────────────────────────────────

    @classmethod
    def user(cls, content: str) -> "Message":
        return cls(role=Role.USER, content=content)

    @classmethod
    def assistant(cls, content: str) -> "Message":
        return cls(role=Role.ASSISTANT, content=content)

    @classmethod
    def system(cls, content: str) -> "Message":
        return cls(role=Role.SYSTEM, content=content)
