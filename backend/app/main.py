from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import settings
from app.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Autonomous Software Development Team",
    description="Agentic AI system that generates complete website projects from natural language",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.get("/health")
async def health():
    from app.llm_mode import (
        api_calls_estimate,
        is_gemini_configured,
        is_groq_configured,
        is_provider_configured,
        llm_mode,
        llm_provider,
        provider_config_hint,
    )

    return {
        "status": "healthy",
        "llm_provider": llm_provider(),
        "llm_mode": llm_mode(),
        "api_calls_per_generation": api_calls_estimate(),
        "groq_configured": is_groq_configured(),
        "gemini_configured": is_gemini_configured(),
        "any_llm_configured": is_provider_configured(),
        "config_hint": provider_config_hint(),
    }
