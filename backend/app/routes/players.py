from __future__ import annotations
import logging

from fastapi import APIRouter, Depends, HTTPException, status

from ..middleware.auth import require_auth
from ..models.player import CreatePlayerRequest, UpdatePersonaRequest
from ..services import amd_service, firebase_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/players", tags=["players"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def register_player(
    body: CreatePlayerRequest,
    uid: str = Depends(require_auth),
) -> dict:
    if firebase_service.get_player(uid):
        raise HTTPException(status_code=409, detail="Player already registered")

    stats_embedding = await amd_service.embed_player_stats({
        "game": body.game,
        "rank": body.rank,
        "kda": 1.0,
        "accuracy": 0.5,
        "playstyle": "balanced",
    })

    data = body.model_dump()
    data["stats_embedding"] = stats_embedding
    firebase_service.create_player(uid, data)
    logger.info(f"Player registered: uid={uid} game={body.game}")
    return {"uid": uid, "status": "registered"}


@router.get("/{uid}")
async def get_player(uid: str) -> dict:
    player = firebase_service.get_player(uid)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    player.pop("stats_embedding", None)  # omit large embedding from response
    return player


@router.patch("/{uid}/persona")
async def update_persona(
    uid: str,
    body: UpdatePersonaRequest,
    caller_uid: str = Depends(require_auth),
) -> dict:
    if caller_uid != uid:
        raise HTTPException(status_code=403, detail="Cannot update another player's persona")
    firebase_service.update_player(uid, {"coach_persona": body.coach_persona})
    logger.info(f"Persona updated: uid={uid} persona={body.coach_persona}")
    return {"uid": uid, "coach_persona": body.coach_persona}
