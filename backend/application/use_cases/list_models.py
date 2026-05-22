"""
Use Case: ListModels

Retorna os modelos de IA disponíveis no provedor configurado.
"""
from __future__ import annotations

from ..dtos.chat_dtos import ModelDTO
from ...domain.exceptions.errors import ModelUnavailableError
from ...domain.ports.interfaces import ILanguageModelGateway


class ListModelsUseCase:
    def __init__(self, llm_gateway: ILanguageModelGateway) -> None:
        self._llm = llm_gateway

    async def execute(self) -> list[ModelDTO]:
        if not await self._llm.is_available():
            raise ModelUnavailableError("Ollama")

        models = await self._llm.list_models()
        return [ModelDTO(name=m.name) for m in models]
