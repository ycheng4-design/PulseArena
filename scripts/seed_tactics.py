"""
PulseArena — Seed Tactics Library
Run once to populate Firestore with pro-strategy tactic documents.
Usage: python scripts/seed_tactics.py
"""
from __future__ import annotations
import asyncio
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
load_dotenv("backend/.env")

from backend.app.services.firebase_service import init_firebase, get_db
from backend.app.services.amd_service import init_amd, embed_player_stats


PRO_TACTICS = [
    {
        "tactic_id": "valorant_entry_force",
        "game": "valorant",
        "name": "Entry Force",
        "description": "Aggressive early entry with utility, created by pro-level IGL aggression.",
        "win_conditions": ["First blood within 30s", "Utility cleared before entry"],
        "counter_tactics": ["valorant_passive_hold", "valorant_retake"],
        "node_graph": {"nodes": [], "edges": []},
        "stats": {"game": "valorant", "rank": "Radiant", "kda": 2.8, "accuracy": 0.34, "playstyle": "aggressive"},
    },
    {
        "tactic_id": "valorant_passive_hold",
        "game": "valorant",
        "name": "Passive Hold",
        "description": "Information-first defense, playing off angles and winning retake fights.",
        "win_conditions": ["Full info before committing", "Economy advantage"],
        "counter_tactics": ["valorant_entry_force", "valorant_split"],
        "node_graph": {"nodes": [], "edges": []},
        "stats": {"game": "valorant", "rank": "Immortal", "kda": 2.1, "accuracy": 0.28, "playstyle": "defensive"},
    },
    {
        "tactic_id": "csgo_eco_aggression",
        "game": "csgo",
        "name": "Eco Aggression",
        "description": "Force-buy rounds with aggressive early positions to deny information.",
        "win_conditions": ["Win duels with pistols", "Deny map control"],
        "counter_tactics": ["csgo_passive_ct"],
        "node_graph": {"nodes": [], "edges": []},
        "stats": {"game": "csgo", "rank": "Global Elite", "kda": 1.9, "accuracy": 0.22, "playstyle": "aggressive"},
    },
]


async def seed() -> None:
    init_firebase()
    init_amd()
    db = get_db()

    for tactic in PRO_TACTICS:
        # Generate embedding from stats
        embedding = await embed_player_stats(tactic["stats"])
        doc = {k: v for k, v in tactic.items() if k != "stats"}
        doc["embedding"] = embedding

        db.collection("tactics").document(tactic["tactic_id"]).set(doc)
        print(f"Seeded tactic: {tactic['tactic_id']} (embedding_dim={len(embedding)})")

    print(f"Done. Seeded {len(PRO_TACTICS)} tactics.")


if __name__ == "__main__":
    asyncio.run(seed())
