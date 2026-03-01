from __future__ import annotations
import logging

import numpy as np
from fastapi import APIRouter, HTTPException

from ..services import amd_service, firebase_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/coaching", tags=["coaching"])


@router.get("/{session_id}/insights")
async def get_insights(session_id: str) -> dict:
    session = firebase_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    clips = firebase_service.get_clips(session_id)
    return {
        "session_id": session_id,
        # Always read coach_agent_id from Firestore — never hardcode None
        "coach_agent_id": session.get("coach_agent_id"),
        "insight_count": len(clips),
        "clips": [
            {
                "clip_id": c["clip_id"],
                "event_type": c["event_type"],
                "insight": c["insight"],
                "coach_audio_url": c.get("coach_audio_url"),
                "start_ms": c["start_ms"],
                "end_ms": c["end_ms"],
                "tactical_annotation": c.get("tactical_annotation", []),
            }
            for c in clips
        ],
    }


@router.get("/{session_id}/tactics")
async def get_recommended_tactics(session_id: str) -> dict:
    session = firebase_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    game = session.get("game", "valorant")
    tactics_db = firebase_service.get_tactics_for_game(game)
    clips = firebase_service.get_clips(session_id)

    if not clips:
        return {"session_id": session_id, "tactics": [], "message": "No clips analyzed yet"}

    embeddings = [c["embedding"] for c in clips if c.get("embedding")]
    if not embeddings:
        return {"session_id": session_id, "tactics": []}

    # Compute player style vector as mean embedding across all clips
    player_vec: list[float] = np.mean(embeddings, axis=0).tolist()
    similar = amd_service.find_similar_tactic(player_vec, tactics_db, top_k=3)
    return {"session_id": session_id, "game": game, "tactics": similar}
