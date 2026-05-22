"""
Router: /health

Delega para CheckHealthUseCase e serializa a resposta em HTTP.
Não contém lógica de negócio — apenas orquestra request → use case → response.
"""
from fastapi import APIRouter, Depends

from ....application.use_cases.check_health import CheckHealthUseCase
from ..schemas.chat_schemas import HealthResponseSchema
from ..dependencies import get_check_health_use_case

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponseSchema)
async def health(
    use_case: CheckHealthUseCase = Depends(get_check_health_use_case),
) -> HealthResponseSchema:
    result = await use_case.execute()
    return HealthResponseSchema(status=result.status, llm_provider=result.llm_provider)


# @router.get("/", include_in_schema=False)
# async def root():
  #  return {"status": "Jarvis online"}
