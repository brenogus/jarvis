"""
Router: /models

Delega para ListModelsUseCase.
"""
from fastapi import APIRouter, Depends, HTTPException

from ....application.use_cases.list_models import ListModelsUseCase
from ....domain.exceptions.errors import ModelUnavailableError
from ..schemas.chat_schemas import ModelsResponseSchema
from ..dependencies import get_list_models_use_case

router = APIRouter(prefix="/models", tags=["models"])


@router.get("", response_model=ModelsResponseSchema)
async def list_models(
    use_case: ListModelsUseCase = Depends(get_list_models_use_case),
) -> ModelsResponseSchema:
    try:
        models = await use_case.execute()
        return ModelsResponseSchema(models=[m.name for m in models])
    except ModelUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
