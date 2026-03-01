"""
PulseArena — Tactic Graph Builder
Constructs player movement graphs from clip tactical annotations.
Uses frozen dataclasses for immutable tactic data structures.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal

import numpy as np


@dataclass(frozen=True)
class TacticNode:
    node_id: str
    position: tuple[float, float]   # normalized (0.0-1.0) map coordinates
    action_type: str
    frequency: int = 0


@dataclass(frozen=True)
class TacticEdge:
    from_node: str
    to_node: str
    weight: float                   # transition probability 0.0-1.0
    outcome: Literal["kill", "death", "objective", "neutral"]


@dataclass
class TacticGraph:
    nodes: list[TacticNode] = field(default_factory=list)
    edges: list[TacticEdge] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "nodes": [
                {
                    "node_id": n.node_id,
                    "position": list(n.position),
                    "action_type": n.action_type,
                    "frequency": n.frequency,
                }
                for n in self.nodes
            ],
            "edges": [
                {
                    "from_node": e.from_node,
                    "to_node": e.to_node,
                    "weight": e.weight,
                    "outcome": e.outcome,
                }
                for e in self.edges
            ],
        }


def build_tactic_graph(clips: list[dict]) -> TacticGraph:
    """
    Build a player movement graph from clip tactical annotations.
    Nodes = unique map positions (quantized to 0.1 grid).
    Edges = sequential transitions between positions.
    """
    node_registry: dict[str, TacticNode] = {}
    edge_counts: dict[tuple[str, str], dict] = {}

    prev_node_id: str | None = None

    for clip in sorted(clips, key=lambda c: c.get("start_ms", 0)):
        annotations = clip.get("tactical_annotation", [])
        if not annotations:
            continue

        pos = annotations[0]
        x = round(pos.get("x", 0.5), 1)
        y = round(pos.get("y", 0.5), 1)
        node_id = f"n_{x:.1f}_{y:.1f}"
        action = clip.get("event_type", "rotation")

        if node_id not in node_registry:
            node_registry[node_id] = TacticNode(
                node_id=node_id,
                position=(x, y),
                action_type=action,
                frequency=1,
            )
        else:
            existing = node_registry[node_id]
            # Dataclass is frozen — create updated version
            node_registry[node_id] = TacticNode(
                node_id=node_id,
                position=existing.position,
                action_type=existing.action_type,
                frequency=existing.frequency + 1,
            )

        if prev_node_id and prev_node_id != node_id:
            key = (prev_node_id, node_id)
            if key not in edge_counts:
                edge_counts[key] = {"count": 0, "outcomes": []}
            edge_counts[key]["count"] += 1
            outcome = _event_to_outcome(action)
            edge_counts[key]["outcomes"].append(outcome)

        prev_node_id = node_id

    # Build normalized edges
    edges: list[TacticEdge] = []
    if edge_counts:
        max_count = max(d["count"] for d in edge_counts.values())
        for (from_id, to_id), data in edge_counts.items():
            dominant_outcome = max(set(data["outcomes"]), key=data["outcomes"].count)
            edges.append(
                TacticEdge(
                    from_node=from_id,
                    to_node=to_id,
                    weight=round(data["count"] / max_count, 3),
                    outcome=dominant_outcome,
                )
            )

    return TacticGraph(
        nodes=list(node_registry.values()),
        edges=sorted(edges, key=lambda e: e.weight, reverse=True),
    )


def _event_to_outcome(
    event_type: str,
) -> Literal["kill", "death", "objective", "neutral"]:
    mapping = {
        "kill": "kill",
        "death": "death",
        "objective": "objective",
        "highlight": "kill",
    }
    return mapping.get(event_type, "neutral")  # type: ignore[return-value]


def recommend_drills(weak_areas: list[str]) -> list[dict]:
    """Map identified weak areas to specific practice drills."""
    drill_map: dict[str, dict] = {
        "positioning": {
            "name": "Map Control Drill",
            "description": "Practice taking and holding optimal angles before engaging.",
            "duration_min": 15,
            "difficulty": "medium",
        },
        "rotation": {
            "name": "Rotation Timing Drill",
            "description": "Work on reading the scoreboard and rotating 3-5 seconds earlier.",
            "duration_min": 10,
            "difficulty": "medium",
        },
        "death": {
            "name": "Peek Discipline Drill",
            "description": "Only peek when you have utility advantage or intel. Practice patience.",
            "duration_min": 20,
            "difficulty": "hard",
        },
        "objective": {
            "name": "Objective Priority Drill",
            "description": "Always contest the objective first, kills second. Run scenarios.",
            "duration_min": 15,
            "difficulty": "medium",
        },
        "bad_decision": {
            "name": "VOD Review Session",
            "description": "Review your worst 5 decisions in the session and identify the trigger.",
            "duration_min": 30,
            "difficulty": "easy",
        },
    }
    return [drill_map[area] for area in weak_areas if area in drill_map]
