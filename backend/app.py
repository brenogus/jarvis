"""
App factory — ponto de composição da aplicação.

Cria o FastAPI, registra middlewares, routers e monta o frontend estático.
É o único lugar que importa de todas as camadas simultaneamente.
"""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .interface.http.routers import health_router, models_router, chat_router
from .interface.middleware.logging_middleware import RequestLoggingMiddleware

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("jarvis")

_FRONTEND = Path(__file__).parent.parent / "frontend"


# ── Lifespan ─────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Jarvis iniciando…")
    yield
    logger.info("Jarvis encerrado.")


# ── Factory ───────────────────────────────────────────────────────────────────
def create_app() -> FastAPI:
    app = FastAPI(
        title="Jarvis",
        description="Assistente de IA local via Ollama — Clean Architecture",
        version="2.0.0",
        lifespan=lifespan,
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )

    # ── Middlewares ───────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestLoggingMiddleware)

    # ── API routers ───────────────────────────────────────────────────────────
    app.include_router(health_router.router)
    app.include_router(models_router.router)
    app.include_router(chat_router.router)

    # ── Frontend estático (servido pelo Uvicorn) ──────────────────────────────
    # Montado POR ÚLTIMO para não conflitar com rotas /api
    if _FRONTEND.exists():
        app.mount("/", StaticFiles(directory=str(_FRONTEND), html=True), name="frontend")
        logger.info("Frontend servido em: %s", _FRONTEND)
    else:
        logger.warning("Diretório frontend não encontrado: %s", _FRONTEND)

    return app


app = create_app()
