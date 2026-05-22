"""
Entidade de domínio: AIModel.

Representa um modelo de IA disponível no sistema.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AIModel:
    name: str

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Nome do modelo não pode ser vazio.")

    def __str__(self) -> str:
        return self.name
