from __future__ import annotations
import asyncio
import logging
import os
import time
from functools import lru_cache

import httpx
import numpy as np

logger = logging.getLogger(__name__)

_AMD_ENDPOINT: str | None = None
_AMD_MODEL: str | None = None
_PROJECTION_MATRIX: np.ndarray | None = None  # shape (256, 384): 384→256 projection

_INSIGHT_SYSTEM_PROMPTS: dict[str, str] = {
    "drillmaster": (
        "You are a no-nonsense esports drill sergeant. Respond in 2-3 sharp sentences. "
        "Identify the exact mistake and the exact fix. Use imperative voice. Be direct."
    ),
    "mentor": (
        "You are a warm esports mentor. Respond in 3-4 sentences. Frame mistakes as learning "
        "opportunities. Be encouraging and specific. Explain the why behind each fix."
    ),
    "analyst": (
        "You are a data-driven esports analyst. Respond in 2-3 sentences. Use numbers and "
        "percentages. Reference pro benchmarks. Be precise and unemotional."
    ),
}


def init_amd() -> None:
    global _AMD_ENDPOINT, _AMD_MODEL, _PROJECTION_MATRIX
    _AMD_ENDPOINT = os.environ["AMD_ENDPOINT"]
    _AMD_MODEL = os.environ["AMD_EMBEDDING_MODEL"]
    # Deterministic orthonormal projection 384→256 (seeded for reproducibility)
    rng = np.random.default_rng(seed=42)
    raw = rng.standard_normal((384, 256)).astype(np.float32)
    q, _ = np.linalg.qr(raw)
    _PROJECTION_MATRIX = q.T  # shape: (256, 384)
    logger.info(f"AMD service init: endpoint={_AMD_ENDPOINT} model={_AMD_MODEL}")


def _project_to_256(embedding_384: list[float]) -> list[float]:
    vec = np.array(embedding_384, dtype=np.float32)
    projected = _PROJECTION_MATRIX @ vec  # shape: (256,)
    norm = np.linalg.norm(projected)
    if norm > 0:
        projected /= norm
    return projected.tolist()


async def _embed_one(text: str) -> list[float]:
    """Call AMD endpoint (OpenAI-compatible) to get 384-dim embedding, project to 256-dim."""
    t_start = time.monotonic()
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"{_AMD_ENDPOINT}/embeddings",
                json={"model": _AMD_MODEL, "input": text},
                headers={"Content-Type": "application/json"},
            )
            resp.raise_for_status()
            embedding_384: list[float] = resp.json()["data"][0]["embedding"]
            latency_ms = int((time.monotonic() - t_start) * 1000)
            logger.info(f"AMD embed latency={latency_ms}ms text_len={len(text)}")
            return _project_to_256(embedding_384)
    except Exception as exc:
        logger.warning(f"AMD endpoint failed ({exc}), using CPU fallback")
        return await _embed_one_cpu(text)


async def _embed_one_cpu(text: str) -> list[float]:
    """CPU fallback using sentence-transformers (same API surface)."""
    model = _get_cpu_model()
    loop = asyncio.get_running_loop()
    raw = await loop.run_in_executor(None, lambda: model.encode(text).tolist())
    return _project_to_256(raw)


@lru_cache(maxsize=1)
def _get_cpu_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("all-MiniLM-L6-v2")


async def embed_game_event(event_text: str) -> list[float]:
    return await _embed_one(event_text)


async def embed_player_stats(stats: dict) -> list[float]:
    text = (
        f"Game: {stats.get('game', 'unknown')}. "
        f"Rank: {stats.get('rank', 'unknown')}. "
        f"KDA: {stats.get('kda', 0):.2f}. "
        f"Accuracy: {stats.get('accuracy', 0):.1%}. "
        f"Playstyle: {stats.get('playstyle', 'balanced')}."
    )
    return await _embed_one(text)


async def batch_embed_events(events: list[str]) -> list[list[float]]:
    """Concurrent batch embedding — asyncio.gather, never sequential loop."""
    tasks = [_embed_one(e) for e in events]
    results = await asyncio.gather(*tasks)
    return list(results)


async def score_decision_quality(clip_description: str, game_context: str) -> float:
    """Use AMD LLM endpoint to score decision quality 0.0–1.0."""
    prompt = (
        f"Game context: {game_context}\n"
        f"Player decision: {clip_description}\n"
        "Rate this decision from 0.0 (terrible) to 1.0 (optimal). "
        "Respond with only a decimal number."
    )
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                f"{_AMD_ENDPOINT}/chat/completions",
                json={
                    "model": "meta-llama/Llama-3.1-8B-Instruct",
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 10,
                    "temperature": 0.1,
                },
                headers={"Content-Type": "application/json"},
            )
            resp.raise_for_status()
            text = resp.json()["choices"][0]["message"]["content"].strip()
            return max(0.0, min(1.0, float(text)))
    except Exception:
        return 0.5  # neutral fallback


async def generate_clip_insight(clip_description: str, persona: str, game: str) -> str:
    """Generate coaching insight text via AMD LLM, tone adapted to coach persona."""
    system = _INSIGHT_SYSTEM_PROMPTS.get(persona, _INSIGHT_SYSTEM_PROMPTS["mentor"])
    prompt = f"Game: {game}. Clip: {clip_description}. Provide coaching feedback."
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(
                f"{_AMD_ENDPOINT}/chat/completions",
                json={
                    "model": "meta-llama/Llama-3.1-8B-Instruct",
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": prompt},
                    ],
                    "max_tokens": 120,
                    "temperature": 0.7,
                },
                headers={"Content-Type": "application/json"},
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as exc:
        logger.warning(f"AMD LLM insight failed: {exc}")
        return f"Focus on improving your {game} positioning and decision timing in this scenario."


def cosine_similarity(a: list[float], b: list[float]) -> float:
    va, vb = np.array(a, dtype=np.float32), np.array(b, dtype=np.float32)
    denom = float(np.linalg.norm(va) * np.linalg.norm(vb))
    return float(np.dot(va, vb) / denom) if denom > 0 else 0.0


def find_similar_tactic(
    player_embedding: list[float],
    tactics: list[dict],
    top_k: int = 3,
) -> list[dict]:
    scored = [
        (t, cosine_similarity(player_embedding, t["embedding"]))
        for t in tactics
        if t.get("embedding")
    ]
    scored.sort(key=lambda x: x[1], reverse=True)
    return [t for t, _ in scored[:top_k]]
