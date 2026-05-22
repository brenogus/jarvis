"""
Use Case: CheckHealth

Verifica a saúde do sistema consultando o gateway de LLM.
Não conhece FastAPI, HTTP status codes, nem Ollama.
"""
from __future__ import annotations

from ..dtos.chat_dtos import HealthDTO
from ...domain.ports.interfaces import ILanguageModelGateway


class CheckHealthUseCase:
    def __init__(self, llm_gateway: ILanguageModelGateway) -> None:
        self._llm = llm_gateway

    async def execute(self) -> HealthDTO:
        available = await self._llm.is_available()
        return HealthDTO(
            status="ok" if available else "degraded",
            llm_provider="online" if available else "offline",
        )
