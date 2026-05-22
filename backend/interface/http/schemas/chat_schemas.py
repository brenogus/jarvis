"""
Schemas Pydantic da interface HTTP.

Responsabilidade: validar e serializar dados HTTP.
Não contêm lógica de negócio — apenas contratos de entrada/saída.
"""
from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


# ── Request schemas ─────────────────────────────────────────────────────────

class MessageSchema(BaseModel):
    role:    str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1)


class ChatRequestSchema(BaseModel):
    messages: list[MessageSchema] = Field(..., min_length=1)
    model:    str | None          = None
    stream:   bool                = True

    @field_validator("messages")
    @classmethod
    def last_must_be_user(cls, v: list[MessageSchema]) -> list[MessageSchema]:
        if v and v[-1].role != "user":
            raise ValueError("A última mensagem deve ser do usuário.")
        return v


# ── Response schemas ────────────────────────────────────────────────────────

class ChatResponseSchema(BaseModel):
    response: str


class ModelSchema(BaseModel):
    name: str


class ModelsResponseSchema(BaseModel):
    models: list[str]


class HealthResponseSchema(BaseModel):
    status:       str   # "ok" | "degraded"
    llm_provider: str   # "online" | "offline"


class ErrorResponseSchema(BaseModel):
    detail: str
