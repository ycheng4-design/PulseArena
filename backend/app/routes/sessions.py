from __future__ import annotations
import asyncio
import json
import logging
import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Form, HTTPException, status

from ..middleware.auth import require_auth
from ..services import amd_service, firebase_service
from ..services.elevenlabs_service import (
    create_coach_agent,
    generate_clip_audio,
    upload_session_knowledge_base,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/sessions", tags=["sessions"])


@router.post("/upload", status_code=status.HTTP_202_ACCEPTED)
async def upload_session(
    background_tasks: BackgroundTasks,
    game: Annotated[str, Form()],
    replay_data: Annotated[str, Form()],
    uid: str = Depends(require_auth),
) -> dict:
    player = firebase_service.get_player(uid)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found. Register first.")

    try:
        events: list[dict] = json.loads(replay_data)
    except json.JSONDecodeError:
        raise HTTPException(status_code=422, detail="replay_data must be valid JSON array")

    if not events:
        raise HTTPException(status_code=422, detail="replay_data must contain at least one event")

    session_id = f"session_{uuid.uuid4().hex[:12]}"
    firebase_service.create_session(session_id, {
        "session_id": session_id,
        "player_uid": uid,
        "game": game,
    })

    background_tasks.add_task(
        _run_analysis_pipeline,
        session_id=session_id,
        player_uid=uid,
        game=game,
        events=events,
        persona=player.get("coach_persona", "mentor"),
        player_name=player.get("username", "Player"),
    )

    logger.info(f"Session queued: session_id={session_id} player_uid={uid} game={game}")
    return {"session_id": session_id, "status": "queued"}


async def _run_analysis_pipeline(
    session_id: str,
    player_uid: str,
    game: str,
    events: list[dict],
    persona: str,
    player_name: str,
) -> None:
    try:
        firebase_service.update_session(session_id, {"status": "processing"})
        logger.info(f"[Pipeline] Started: session_id={session_id} events={len(events)}")

        # Step 1 — Batch embed all game events concurrently on AMD GPU
        event_texts = [
            f"{e.get('event_type', 'unknown')} at position "
            f"({e.get('x', 0):.2f},{e.get('y', 0):.2f}) "
            f"at {e.get('timestamp_ms', 0)}ms in {game}"
            for e in events
        ]
        embeddings = await amd_service.batch_embed_events(event_texts)
        logger.info(f"[Pipeline] Embedded {len(embeddings)} events: session_id={session_id}")

        # Step 2 — Score events and generate insight text per clip
        clips: list[dict] = []
        weak_area_counts: dict[str, int] = {}
        strong_area_counts: dict[str, int] = {}
        total_decision_score = 0.0

        for i, (event, emb) in enumerate(zip(events, embeddings)):
            clip_id = f"clip_{i:03d}"
            event_type = event.get("event_type", "rotation")
            desc = f"{event_type} at {event.get('timestamp_ms', 0)}ms"

            decision_score = await amd_service.score_decision_quality(desc, game)
            insight = await amd_service.generate_clip_insight(desc, persona, game)
            total_decision_score += decision_score

            if decision_score < 0.4:
                weak_area_counts[event_type] = weak_area_counts.get(event_type, 0) + 1
            elif decision_score > 0.7:
                strong_area_counts[event_type] = strong_area_counts.get(event_type, 0) + 1

            clip_data = {
                "clip_id": clip_id,
                "session_id": session_id,
                "start_ms": event.get("timestamp_ms", i * 5000),
                "end_ms": event.get("timestamp_ms", i * 5000) + 5000,
                "event_type": event_type,
                "embedding": emb,
                "insight": insight,
                "coach_audio_url": None,
                "tactical_annotation": [{
                    "player_id": player_uid,
                    "x": event.get("x", 0.5),
                    "y": event.get("y", 0.5),
                    "timestamp_ms": event.get("timestamp_ms", 0),
                    "action": event_type,
                }],
            }
            firebase_service.create_clip(session_id, clip_id, clip_data)
            clips.append(clip_data)

        avg_decision = total_decision_score / max(len(events), 1)
        weak_areas = sorted(weak_area_counts, key=weak_area_counts.get, reverse=True)[:3]  # type: ignore[arg-type]
        strong_areas = sorted(strong_area_counts, key=strong_area_counts.get, reverse=True)[:3]  # type: ignore[arg-type]
        kills = sum(1 for e in events if e.get("event_type") == "kill")
        deaths = sum(1 for e in events if e.get("event_type") == "death")

        analysis = {
            "kill_death_ratio": round(kills / max(deaths, 1), 2),
            "accuracy": round(min(kills / max(len(events), 1), 1.0), 3),
            "decision_quality": round(avg_decision, 3),
            "positioning_score": round(avg_decision * 0.9, 3),
            "macro_score": round(min(avg_decision * 1.1, 1.0), 3),
            "apm": len(events) * 2,
            "similar_pro_player": None,
        }

        firebase_service.update_session(session_id, {
            "status": "analyzed",
            "analysis": analysis,
            "weak_areas": weak_areas,
            "strong_areas": strong_areas,
            "insight_count": len(clips),
        })
        logger.info(f"[Pipeline] Analysis done: session_id={session_id}")

        # Step 3 — Upload KB + create ElevenLabs coaching agent
        firebase_service.update_session(session_id, {"status": "coaching"})
        summary = _build_session_summary(player_name, game, analysis, weak_areas, clips)
        kb_id = await upload_session_knowledge_base(player_name, summary, session_id)
        agent_id = await create_coach_agent(persona, player_name, kb_id=kb_id)
        firebase_service.update_session(session_id, {
            "coach_agent_id": agent_id,
            "status": "done",
        })
        logger.info(f"[Pipeline] Agent created: session_id={session_id} agent_id={agent_id}")

        # Step 4 — Generate TTS audio for top 3 clips concurrently
        top_clips = clips[:3]
        audio_tasks = [generate_clip_audio(c["insight"], persona) for c in top_clips]
        audio_results = await asyncio.gather(*audio_tasks, return_exceptions=True)

        for clip_data, audio in zip(top_clips, audio_results):
            if isinstance(audio, bytes):
                url = firebase_service.upload_audio_to_storage(
                    session_id, clip_data["clip_id"], audio
                )
                firebase_service.update_clip(
                    session_id, clip_data["clip_id"], {"coach_audio_url": url}
                )

        logger.info(f"[Pipeline] Complete: session_id={session_id}")

    except Exception as exc:
        logger.error(
            f"[Pipeline] Failed: session_id={session_id} error={exc}", exc_info=True
        )
        firebase_service.update_session(session_id, {"status": "error"})


def _build_session_summary(
    player_name: str,
    game: str,
    analysis: dict,
    weak_areas: list[str],
    clips: list[dict],
) -> str:
    lines = [
        f"# {player_name} — {game.title()} Session Analysis",
        "",
        "## Performance Metrics",
        f"- Kill/Death Ratio: {analysis['kill_death_ratio']:.2f}",
        f"- Accuracy: {analysis['accuracy']:.1%}",
        f"- Decision Quality: {analysis['decision_quality']:.1%}",
        f"- Positioning Score: {analysis['positioning_score']:.1%}",
        f"- Macro Score: {analysis['macro_score']:.1%}",
        f"- Actions Per Minute: {analysis['apm']}",
        "",
        "## Weak Areas to Coach On",
        *[f"- {area}" for area in weak_areas],
        "",
        "## Key Game Moments",
        *[
            f"- {c['event_type'].title()} at {c['start_ms']}ms: {c['insight']}"
            for c in clips[:10]
        ],
    ]
    return "\n".join(lines)


@router.get("/{session_id}")
async def get_session(session_id: str) -> dict:
    session = firebase_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.get("/player/{uid}")
async def list_player_sessions(uid: str) -> list[dict]:
    sessions = firebase_service.get_player_sessions(uid)
    for s in sessions:
        s.pop("analysis", None)  # omit heavy object in list view
    return sessions
