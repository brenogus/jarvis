"""
Container de injeção de dependência.

Único lugar onde as camadas se conectam.
Use Cases recebem suas dependências aqui, sem saber de onde vêm.

Para trocar Ollama por outro provedor, basta criar um novo gateway
que implemente ILanguageModelGateway e atualizá-lo aqui.
"""
from __future__ import annotations

from functools import lru_cache

from ...application.use_cases.check_health import CheckHealthUseCase
from ...application.use_cases.list_models import ListModelsUseCase
from ...application.use_cases.stream_chat import CompleteChatUseCase, StreamChatUseCase
from ...infrastructure.ollama.client import OllamaHttpClient
from ...infrastructure.ollama.gateway import OllamaGateway
from ...infrastructure.ollama.settings import OllamaSettings
from ...infrastructure.persistence.memory_repository import InMemoryConversationRepository


# ── Singletons de infraestrutura ────────────────────────────────────────────

@lru_cache(maxsize=1)
def _get_settings() -> OllamaSettings:
    return OllamaSettings()


@lru_cache(maxsize=1)
def _get_ollama_client() -> OllamaHttpClient:
    return OllamaHttpClient(_get_settings())


@lru_cache(maxsize=1)
def _get_llm_gateway() -> OllamaGateway:
    return OllamaGateway(_get_ollama_client())


@lru_cache(maxsize=1)
def _get_conversation_repo() -> InMemoryConversationRepository:
    return InMemoryConversationRepository()


# ── Factories de use cases (chamadas a cada request via FastAPI Depends) ─────

def get_default_model() -> str:
    return _get_settings().OLLAMA_DEFAULT_MODEL


def get_check_health_use_case() -> CheckHealthUseCase:
    return CheckHealthUseCase(llm_gateway=_get_llm_gateway())


def get_list_models_use_case() -> ListModelsUseCase:
    return ListModelsUseCase(llm_gateway=_get_llm_gateway())


def get_stream_chat_use_case() -> StreamChatUseCase:
    settings = _get_settings()
    return StreamChatUseCase(
        llm_gateway=_get_llm_gateway(),
        conversation_repo=_get_conversation_repo(),
        system_prompt=settings.SYSTEM_PROMPT,
    )


def get_complete_chat_use_case() -> CompleteChatUseCase:
    settings = _get_settings()
    return CompleteChatUseCase(
        llm_gateway=_get_llm_gateway(),
        conversation_repo=_get_conversation_repo(),
        system_prompt=settings.SYSTEM_PROMPT,
    )
