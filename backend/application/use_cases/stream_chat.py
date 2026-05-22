"""
Use Case: StreamChat / CompleteChat
"""
from __future__ import annotations

import logging
from typing import AsyncGenerator

from ..dtos.chat_dtos import ChatRequestDTO
from ...domain.entities.conversation import Conversation
from ...domain.entities.message import Message, Role
from ...domain.exceptions.errors import EmptyMessageError
from ...domain.ports.interfaces import IConversationRepository, ILanguageModelGateway

logger = logging.getLogger("jarvis.use_cases.stream_chat")


class StreamChatUseCase:
    def __init__(
        self,
        llm_gateway:       ILanguageModelGateway,
        conversation_repo: IConversationRepository,
        system_prompt:     str,
    ) -> None:
        self._llm    = llm_gateway
        self._repo   = conversation_repo
        self._system = system_prompt

    async def execute(self, request: ChatRequestDTO) -> AsyncGenerator[str, None]:
        last = request.messages[-1] if request.messages else None
        if not last or not last.content.strip():
            raise EmptyMessageError()

        conversation = Conversation(system_prompt=self._system)
        for dto in request.messages:
            conversation.add_message(Message(role=Role(dto.role), content=dto.content))

        payload = conversation.build_payload()
        logger.info("StreamChat — model=%s messages=%d", request.model, len(payload))

        # ✅ retorna o async generator diretamente, sem await
        return self._llm.stream_chat(payload, request.model)


class CompleteChatUseCase:
    def __init__(
        self,
        llm_gateway:       ILanguageModelGateway,
        conversation_repo: IConversationRepository,
        system_prompt:     str,
    ) -> None:
        self._llm    = llm_gateway
        self._repo   = conversation_repo
        self._system = system_prompt

    async def execute(self, request: ChatRequestDTO) -> str:
        last = request.messages[-1] if request.messages else None
        if not last or not last.content.strip():
            raise EmptyMessageError()

        conversation = Conversation(system_prompt=self._system)
        for dto in request.messages:
            conversation.add_message(Message(role=Role(dto.role), content=dto.content))

        payload = conversation.build_payload()
        return await self._llm.complete_chat(payload, request.model)
