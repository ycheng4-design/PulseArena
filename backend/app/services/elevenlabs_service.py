from __future__ import annotations
import asyncio
import logging
import os
from typing import Any

import httpx

logger = logging.getLogger(__name__)

_API_KEY: str | None = None
_API_BASE: str | None = None

# Pre-defined ElevenLabs library voice IDs per persona
_PERSONA_VOICES: dict[str, str] = {
    "drillmaster": "pNInz6obpgDQGcFmaJgB",  # Adam — authoritative
    "mentor": "21m00Tcm4TlvDq8ikWAM",       # Rachel — warm
    "analyst": "IKne3meq5aSn9XLyUdCD",       # Charlie — calm, measured
}

_PERSONA_FIRST_MESSAGES: dict[str, str] = {
    "drillmaster": "Listen up. I've reviewed your session. Your positioning cost you kills. Let's fix that now.",
    "mentor": "Hey! Great session to analyze. I see exciting areas where we can grow together. Ready to dive in?",
    "analyst": "Session analysis complete. Decision quality below baseline in 34% of engagements. Initializing coaching protocol.",
}

_PERSONA_SYSTEM_PROMPTS: dict[str, str] = {
    "drillmaster": (
        "You are CoachForge, a no-nonsense competitive esports drill instructor. "
        "Speak in short, sharp sentences. Identify mistakes directly without sugarcoating. "
        "Push players to improve through direct feedback. Never compliment without following "
        "with an improvement area. Maximum 3 sentences per response."
    ),
    "mentor": (
        "You are Nexus, a patient and encouraging esports mentor. Believe every player has elite "
        "potential. Frame weaknesses as opportunities. Celebrate small wins. Explain the 'why' before "
        "the 'what to fix'. Be warm, professional, and constructive. Maximum 4 sentences per response."
    ),
    "analyst": (
        "You are DataCore, an AI performance analyst for competitive gaming. Speak in data and statistics. "
        "Reference specific numbers and ratios. Compare to professional benchmarks. Be unemotional and "
        "objective. Your feedback is prescriptive and evidence-based. Maximum 3 sentences per response."
    ),
}


def init_elevenlabs() -> None:
    global _API_KEY, _API_BASE
    _API_KEY = os.environ["ELEVENLABS_API_KEY"]
    _API_BASE = os.environ.get("ELEVENLABS_API_BASE", "https://api.elevenlabs.io/v1")
    logger.info("ElevenLabs service initialised.")


def _headers() -> dict[str, str]:
    return {"xi-api-key": _API_KEY, "Content-Type": "application/json"}


async def _patch_with_retry(method: str, url: str, **kwargs: Any) -> httpx.Response:
    """HTTP call with exponential backoff on 429. Logs before raise_for_status."""
    delays = [2.0, 4.0, 8.0]
    async with httpx.AsyncClient(timeout=30.0) as client:
        for attempt, delay in enumerate(delays, 1):
            fn = getattr(client, method)
            resp: httpx.Response = await fn(url, **kwargs)
            if resp.status_code == 429:
                logger.warning(
                    f"ElevenLabs 429 rate limit attempt={attempt} delay={delay}s url={url}"
                )
                await asyncio.sleep(delay)
                continue
            logger.info(f"ElevenLabs {method.upper()} {url} → {resp.status_code}")
            if not resp.is_success:
                logger.error(
                    f"ElevenLabs error: status={resp.status_code} body={resp.text[:500]}"
                )
            resp.raise_for_status()
            return resp
        resp.raise_for_status()
        return resp  # unreachable but satisfies type checker


async def upload_session_knowledge_base(
    player_name: str,
    session_summary: str,
    session_id: str,
) -> str:
    """Upload session analysis markdown as ElevenLabs KB document. Returns kb_id."""
    filename = f"{player_name}_session_{session_id}.md"
    content = session_summary.encode()
    resp = await _patch_with_retry(
        "post",
        f"{_API_BASE}/convai/knowledge-base/document",
        headers={"xi-api-key": _API_KEY},
        files={"file": (filename, content, "text/markdown")},
    )
    kb_id: str = resp.json()["id"]
    logger.info(f"ElevenLabs KB uploaded: kb_id={kb_id}")
    return kb_id


async def create_coach_agent(
    persona: str,
    player_name: str,
    kb_id: str | None = None,
) -> str:
    """Create a Conversational AI coaching agent for the given persona. Returns agent_id."""
    voice_id = _PERSONA_VOICES[persona]
    logger.info(f"Creating ElevenLabs agent: persona={persona} voice_id={voice_id}")

    knowledge_base: list[dict] = []
    if kb_id:
        knowledge_base = [{"type": "file", "id": kb_id}]

    payload: dict[str, Any] = {
        "name": f"PulseArena {persona.title()} — {player_name}",
        "conversation_config": {
            "agent": {
                "prompt": {
                    "prompt": _PERSONA_SYSTEM_PROMPTS[persona],
                    "knowledge_base": knowledge_base,
                },
                "first_message": _PERSONA_FIRST_MESSAGES[persona],
                "language": "en",
            },
            "tts": {
                "model_id": "eleven_turbo_v2",
                "voice_id": voice_id,
                "voice_settings": {"stability": 0.55, "similarity_boost": 0.80},
            },
            "asr": {"quality": "high", "user_input_audio_format": "pcm_16000"},
        },
    }

    resp = await _patch_with_retry(
        "post",
        f"{_API_BASE}/convai/agents/create",
        headers=_headers(),
        json=payload,
    )
    agent_id: str = resp.json()["agent_id"]
    logger.info(f"ElevenLabs agent created: agent_id={agent_id} persona={persona}")
    return agent_id


async def generate_clip_audio(insight_text: str, persona: str) -> bytes:
    """Generate TTS audio for a clip insight. Returns MP3 bytes."""
    voice_id = _PERSONA_VOICES[persona]
    logger.info(f"Generating TTS: voice_id={voice_id} persona={persona}")
    resp = await _patch_with_retry(
        "post",
        f"{_API_BASE}/text-to-speech/{voice_id}",
        headers=_headers(),
        json={
            "text": insight_text,
            "model_id": "eleven_turbo_v2",
            "voice_settings": {"stability": 0.55, "similarity_boost": 0.80},
        },
    )
    return resp.content
