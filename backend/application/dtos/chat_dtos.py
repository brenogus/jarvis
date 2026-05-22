"""
DTOs (Data Transfer Objects) da camada de aplicação.

Objetos simples que trafegam entre camadas sem lógica de negócio.
Desacoplam o formato interno (domínio) do formato externo (HTTP/JSON).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import AsyncGenerator


@dataclass(frozen=True)
class MessageDTO:
    role:    str
    content: str


@dataclass(frozen=True)
class ChatRequestDTO:
    messages: list[MessageDTO]
    model:    str
    stream:   bool = True


@dataclass(frozen=True)
class ChatResponseDTO:
    content: str


@dataclass(frozen=True)
class ModelDTO:
    name: str


@dataclass(frozen=True)
class HealthDTO:
    status: str          # "ok" | "degraded"
    llm_provider: str    # "online" | "offline"
