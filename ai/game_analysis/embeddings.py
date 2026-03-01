"""
PulseArena — Game Event Embedding Module
AMD MI300X (OpenAI-compatible endpoint) → 384-dim → projected to 256-dim.
All batch operations use asyncio.gather — zero sequential loops in hot path.
"""
from __future__ import annotations
import asyncio
import logging
import os
import time
from functools import lru_cache
from typing import NamedTuple

import httpx
import numpy as np

logger = logging.getLogger(__name__)

_AMD_ENDPOINT: str = os.environ.get("AMD_ENDPOINT", "http://165.245.129.76:8000/v1")
_AMD_MODEL: str = os.environ.get("AMD_EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# Stable 384→256 orthonormal projection (seed=42 for reproducibility)
_rng = np.random.default_rng(seed=42)
_raw_proj = _rng.standard_normal((384, 256)).astype(np.float32)
_Q, _ = np.linalg.qr(_raw_proj)
PROJECTION_MATRIX: np.ndarray = _Q.T  # shape (256, 384)

EMBEDDING_DIM = 256


class EmbeddingResult(NamedTuple):
    embedding: list[float]
    latency_ms: int
    source: str  # "amd" | "cpu_fallback"


def project_to_256(vec_384: list[float]) -> list[float]:
    """Project 384-dim embedding to 256-dim normalized vector."""
    v = np.array(vec_384, dtype=np.float32)
    out = PROJECTION_MATRIX @ v
    norm = np.linalg.norm(out)
    if norm > 0:
        out /= norm
    return out.tolist()


async def embed_single(text: str) -> EmbeddingResult:
    """Embed one text string via AMD endpoint, with CPU fallback."""
    t0 = time.monotonic()
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"{_AMD_ENDPOINT}/embeddings",
                json={"model": _AMD_MODEL, "input": text},
                headers={"Content-Type": "application/json"},
            )
            resp.raise_for_status()
            vec_384: list[float] = resp.json()["data"][0]["embedding"]
            latency_ms = int((time.monotonic() - t0) * 1000)
            logger.info(f"AMD embed OK: latency={latency_ms}ms len={len(text)}")
            return EmbeddingResult(
                embedding=project_to_256(vec_384),
                latency_ms=latency_ms,
                source="amd",
            )
    except Exception as exc:
        logger.warning(f"AMD embed failed ({exc!r}), falling back to CPU")
        return await _embed_cpu(text, t0)


async def _embed_cpu(text: str, t0: float) -> EmbeddingResult:
    model = _get_cpu_model()
    loop = asyncio.get_running_loop()
    vec_384: list[float] = await loop.run_in_executor(
        None, lambda: model.encode(text).tolist()
    )
    latency_ms = int((time.monotonic() - t0) * 1000)
    return EmbeddingResult(
        embedding=project_to_256(vec_384),
        latency_ms=latency_ms,
        source="cpu_fallback",
    )


@lru_cache(maxsize=1)
def _get_cpu_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("all-MiniLM-L6-v2")


async def batch_embed(texts: list[str]) -> list[EmbeddingResult]:
    """
    Embed all texts concurrently — asyncio.gather, never a sequential for-loop.
    This is the critical path for the AMD prize demonstration.
    """
    tasks = [embed_single(t) for t in texts]
    results: tuple[EmbeddingResult, ...] = await asyncio.gather(*tasks)
    return list(results)


def format_game_event(
    event_type: str,
    x: float,
    y: float,
    timestamp_ms: int,
    game: str,
) -> str:
    """Convert a raw game event dict into a text representation for embedding."""
    return (
        f"{event_type} at map position ({x:.3f},{y:.3f}) "
        f"at {timestamp_ms}ms into {game} match"
    )


def cosine_similarity(a: list[float], b: list[float]) -> float:
    va = np.array(a, dtype=np.float32)
    vb = np.array(b, dtype=np.float32)
    denom = float(np.linalg.norm(va) * np.linalg.norm(vb))
    return float(np.dot(va, vb) / denom) if denom > 0 else 0.0


def cluster_embeddings(
    embeddings: list[list[float]],
    n_clusters: int = 5,
) -> list[int]:
    """
    Cluster game event embeddings into n performance categories:
    0=positioning, 1=macro, 2=micro, 3=decision, 4=mechanics
    Returns label list of same length as embeddings.
    """
    from sklearn.cluster import KMeans

    if len(embeddings) < n_clusters:
        return list(range(len(embeddings)))

    X = np.array(embeddings, dtype=np.float32)
    km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    return km.fit_predict(X).tolist()
