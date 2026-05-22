"""
Router: /chat
"""
from __future__ import annotations

import json
import logging

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from ....application.dtos.chat_dtos import ChatRequestDTO, MessageDTO
from ....application.use_cases.stream_chat import CompleteChatUseCase, StreamChatUseCase
from ....domain.exceptions.errors import EmptyMessageError, ModelUnavailableError
from ..schemas.chat_schemas import ChatRequestSchema, ChatResponseSchema
from ..dependencies import get_complete_chat_use_case, get_default_model, get_stream_chat_use_case

logger = logging.getLogger("jarvis.interface.http.chat")
router = APIRouter(prefix="/chat", tags=["chat"])


def _to_dto(schema: ChatRequestSchema, default_model: str) -> ChatRequestDTO:
    return ChatRequestDTO(
        messages=[MessageDTO(role=m.role, content=m.content) for m in schema.messages],
        model=schema.model or default_model,
        stream=schema.stream,
    )


async def _token_to_sse(token_gen):
    """Envolve tokens brutos no formato SSE."""
    async for token in token_gen:
        yield f"data: {json.dumps({'token': token})}\n\n"
    yield "data: [DONE]\n\n"


@router.post("")
async def chat(
    body:              ChatRequestSchema,
    default_model:     str                = Depends(get_default_model),
    stream_use_case:   StreamChatUseCase   = Depends(get_stream_chat_use_case),
    complete_use_case: CompleteChatUseCase = Depends(get_complete_chat_use_case),
):
    dto = _to_dto(body, default_model)

    try:
        if dto.stream:
            # ✅ execute() retorna o async generator — sem await aqui
            token_gen = await stream_use_case.execute(dto)
            return StreamingResponse(
                _token_to_sse(token_gen),
                media_type="text/event-stream",
                headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
            )

        content = await complete_use_case.execute(dto)
        return ChatResponseSchema(response=content)

    except EmptyMessageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except ModelUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:
        logger.exception("Erro inesperado no endpoint /chat")
        raise HTTPException(status_code=502, detail=f"Erro ao consultar o modelo: {exc}")
