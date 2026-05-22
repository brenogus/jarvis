"""
Entidade de domínio: Conversation.

Representa o contexto completo de uma conversa, incluindo
o system prompt e o histórico de mensagens trocadas.
Contém as regras de negócio para gerenciar o histórico.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from .message import Message, Role


@dataclass
class Conversation:
    system_prompt: str
    id:            UUID          = field(default_factory=uuid4)
    _messages:     list[Message] = field(default_factory=list, repr=False)
    created_at:    datetime      = field(default_factory=lambda: datetime.now(timezone.utc))

    # ── Acesso ao histórico ─────────────────────────────────────────────────

    @property
    def messages(self) -> tuple[Message, ...]:
        return tuple(self._messages)

    @property
    def is_empty(self) -> bool:
        return len(self._messages) == 0

    # ── Regras de negócio ───────────────────────────────────────────────────

    def add_message(self, message: Message) -> None:
        """Adiciona uma mensagem ao histórico com validação."""
        if message.is_empty():
            raise ValueError("Mensagem não pode ser vazia.")
        if message.role == Role.SYSTEM:
            raise ValueError("Mensagens de sistema não pertencem ao histórico.")
        self._messages.append(message)

    def build_payload(self) -> list[dict]:
        """
        Monta a lista de dicts no formato esperado pela API do Ollama,
        com o system prompt sempre na primeira posição.
        """
        payload: list[dict] = [{"role": Role.SYSTEM.value, "content": self.system_prompt}]
        payload += [{"role": m.role.value, "content": m.content} for m in self._messages]
        return payload

    def clear(self) -> None:
        self._messages.clear()
