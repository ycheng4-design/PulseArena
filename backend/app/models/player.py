from __future__ import annotations
from typing import Literal
from datetime import datetime
from pydantic import BaseModel, Field


class TacticalPosition(BaseModel):
    player_id: str
    x: float = Field(ge=0.0, le=1.0)
    y: float = Field(ge=0.0, le=1.0)
    timestamp_ms: int
    action: str


class SessionAnalysis(BaseModel):
    kill_death_ratio: float
    accuracy: float = Field(ge=0.0, le=1.0)
    decision_quality: float = Field(ge=0.0, le=1.0)
    positioning_score: float = Field(ge=0.0, le=1.0)
    macro_score: float = Field(ge=0.0, le=1.0)
    apm: int = Field(ge=0)
    similar_pro_player: str | None = None


class Player(BaseModel):
    uid: str
    username: str
    game: Literal["valorant", "league", "csgo", "apex"]
    rank: str
    elo: int = Field(ge=0)
    coach_persona: Literal["drillmaster", "mentor", "analyst"] = "mentor"
    coach_voice_id: str | None = None
    stats_embedding: list[float] | None = None  # 256-dim AMD embedding
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Session(BaseModel):
    session_id: str
    player_uid: str
    game: str
    status: Literal["queued", "processing", "analyzed", "coaching", "done"] = "queued"
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    analysis: SessionAnalysis | None = None
    weak_areas: list[str] = Field(default_factory=list)
    strong_areas: list[str] = Field(default_factory=list)
    coach_agent_id: str | None = None
    insight_count: int = 0


class Clip(BaseModel):
    clip_id: str
    session_id: str
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    event_type: Literal["death", "kill", "objective", "rotation", "bad_decision", "highlight"]
    embedding: list[float]  # 256-dim AMD embedding
    insight: str
    coach_audio_url: str | None = None
    tactical_annotation: list[TacticalPosition] = Field(default_factory=list)


class TacticNode(BaseModel):
    node_id: str
    position: tuple[float, float]
    action_type: str
    frequency: int = 0


class TacticEdge(BaseModel):
    from_node: str
    to_node: str
    weight: float = Field(ge=0.0, le=1.0)
    outcome: Literal["kill", "death", "objective", "neutral"]


class Tactic(BaseModel):
    tactic_id: str
    game: str
    name: str
    description: str
    win_conditions: list[str]
    counter_tactics: list[str]
    embedding: list[float]  # 256-dim
    node_graph: dict  # {"nodes": [...], "edges": [...]}


class CreatePlayerRequest(BaseModel):
    username: str = Field(min_length=2, max_length=32)
    game: Literal["valorant", "league", "csgo", "apex"]
    rank: str
    elo: int = Field(ge=0, default=1000)
    coach_persona: Literal["drillmaster", "mentor", "analyst"] = "mentor"


class UpdatePersonaRequest(BaseModel):
    coach_persona: Literal["drillmaster", "mentor", "analyst"]


class CoachAskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
