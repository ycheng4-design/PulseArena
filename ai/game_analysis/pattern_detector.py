"""
PulseArena — Game Pattern Detection
Analyzes clusters of embeddings to identify player weak/strong area patterns.
Uses AMD-generated 256-dim embeddings as input.
"""
from __future__ import annotations
import logging
from dataclasses import dataclass
from typing import NamedTuple

import numpy as np

from .embeddings import cosine_similarity

logger = logging.getLogger(__name__)

_CATEGORY_LABELS = {
    0: "positioning",
    1: "macro_decision",
    2: "micro_mechanics",
    3: "decision_timing",
    4: "objective_control",
}


@dataclass(frozen=True)
class PatternReport:
    weak_areas: list[str]
    strong_areas: list[str]
    decision_quality: float      # 0.0-1.0
    positioning_score: float     # 0.0-1.0
    macro_score: float           # 0.0-1.0
    similar_pro_player: str | None


class EventClip(NamedTuple):
    clip_id: str
    event_type: str
    embedding: list[float]      # 256-dim
    decision_score: float       # 0.0-1.0 from AMD LLM


def analyze_session_patterns(clips: list[EventClip]) -> PatternReport:
    """
    Aggregate clip-level scores into a session pattern report.
    Identifies weak/strong areas via per-event-type average scoring.
    """
    if not clips:
        return PatternReport(
            weak_areas=[],
            strong_areas=[],
            decision_quality=0.5,
            positioning_score=0.5,
            macro_score=0.5,
            similar_pro_player=None,
        )

    by_type: dict[str, list[float]] = {}
    for clip in clips:
        by_type.setdefault(clip.event_type, []).append(clip.decision_score)

    avg_by_type = {et: sum(scores) / len(scores) for et, scores in by_type.items()}

    weak_areas = [et for et, avg in avg_by_type.items() if avg < 0.4]
    strong_areas = [et for et, avg in avg_by_type.items() if avg > 0.7]

    overall_decision = float(np.mean([c.decision_score for c in clips]))

    death_clips = [c for c in clips if c.event_type == "death"]
    positioning_score = (
        float(np.mean([c.decision_score for c in death_clips]))
        if death_clips
        else overall_decision
    )

    obj_clips = [c for c in clips if c.event_type == "objective"]
    macro_score = (
        float(np.mean([c.decision_score for c in obj_clips]))
        if obj_clips
        else overall_decision
    )

    logger.info(
        f"Pattern analysis: weak={weak_areas} strong={strong_areas} "
        f"decision={overall_decision:.2f} positioning={positioning_score:.2f}"
    )

    return PatternReport(
        weak_areas=sorted(weak_areas),
        strong_areas=sorted(strong_areas),
        decision_quality=round(overall_decision, 3),
        positioning_score=round(min(positioning_score * 0.9, 1.0), 3),
        macro_score=round(min(macro_score * 1.1, 1.0), 3),
        similar_pro_player=None,  # populated by find_similar_pro
    )


def find_similar_pro(
    player_embedding: list[float],
    pro_database: list[dict],
) -> str | None:
    """
    Find the most similar pro player strategy by cosine similarity.
    pro_database: list of {"name": str, "embedding": list[float]}
    """
    if not pro_database:
        return None

    best_name = None
    best_score = -1.0

    for pro in pro_database:
        if not pro.get("embedding"):
            continue
        score = cosine_similarity(player_embedding, pro["embedding"])
        if score > best_score:
            best_score = score
            best_name = pro["name"]

    logger.info(f"Pro match: {best_name} (score={best_score:.3f})")
    return best_name if best_score > 0.6 else None


def detect_positioning_errors(clips: list[EventClip]) -> list[str]:
    """Return list of insight strings describing detected positioning issues."""
    issues: list[str] = []
    death_clips = [c for c in clips if c.event_type == "death"]
    bad_decision_clips = [c for c in clips if c.event_type == "bad_decision"]

    if len(death_clips) > len(clips) * 0.4:
        issues.append("High death rate — possible overextension or poor rotation timing")
    if bad_decision_clips:
        issues.append(f"{len(bad_decision_clips)} decision errors detected — review rotations")
    if not [c for c in clips if c.event_type == "objective"]:
        issues.append("No objective plays recorded — consider prioritizing objective control")

    return issues
