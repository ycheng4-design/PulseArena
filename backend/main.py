from __future__ import annotations
import logging
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.services.firebase_service import init_firebase
from app.services.amd_service import init_amd
from app.services.elevenlabs_service import init_elevenlabs
from app.routes.players import router as players_router
from app.routes.sessions import router as sessions_router
from app.routes.coaching import router as coaching_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("PulseArena backend starting up...")
    init_firebase()
    init_amd()
    init_elevenlabs()
    logger.info("All services initialised. PulseArena ready.")
    yield
    logger.info("PulseArena backend shutting down.")


app = FastAPI(
    title="PulseArena API",
    description="AI-powered esports coaching backend — H4H 2026",
    version="1.0.0",
    lifespan=lifespan,
)

origins = os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(players_router)
app.include_router(sessions_router)
app.include_router(coaching_router)


@app.get("/health")
async def health() -> dict:
    return {"service": "pulsearena-backend", "status": "ok", "version": "1.0.0"}
