from __future__ import annotations
import logging
import os
from datetime import datetime, timezone
from typing import Any

import firebase_admin
from firebase_admin import credentials, firestore, storage

logger = logging.getLogger(__name__)

_db: Any = None
_bucket: Any = None


def init_firebase() -> None:
    global _db, _bucket
    sa_path = os.environ["FIREBASE_SERVICE_ACCOUNT_PATH"]
    bucket_name = os.environ["FIREBASE_STORAGE_BUCKET"]
    cred = credentials.Certificate(sa_path)
    firebase_admin.initialize_app(cred, {"storageBucket": bucket_name})
    _db = firestore.client()
    _bucket = storage.bucket()
    logger.info("Firebase Admin SDK initialised.")


def get_db() -> Any:
    return _db


def get_bucket() -> Any:
    return _bucket


# ─── Player CRUD ─────────────────────────────────────────────────────────────

def create_player(uid: str, data: dict) -> None:
    _db.collection("players").document(uid).set({
        **data,
        "created_at": datetime.now(timezone.utc),
        "stats_embedding": None,
        "coach_voice_id": None,
    })
    logger.info(f"Player created: uid={uid}")


def get_player(uid: str) -> dict | None:
    doc = _db.collection("players").document(uid).get()
    return doc.to_dict() if doc.exists else None


def update_player(uid: str, updates: dict) -> None:
    _db.collection("players").document(uid).update(updates)
    logger.info(f"Player updated: uid={uid} fields={list(updates.keys())}")


# ─── Session CRUD ─────────────────────────────────────────────────────────────

def create_session(session_id: str, data: dict) -> None:
    _db.collection("sessions").document(session_id).set({
        **data,
        "uploaded_at": datetime.now(timezone.utc),
        "status": "queued",
        "analysis": None,
        "weak_areas": [],
        "strong_areas": [],
        "coach_agent_id": None,
        "insight_count": 0,
    })
    logger.info(f"Session created: session_id={session_id}")


def get_session(session_id: str) -> dict | None:
    doc = _db.collection("sessions").document(session_id).get()
    return doc.to_dict() if doc.exists else None


def update_session(session_id: str, updates: dict) -> None:
    _db.collection("sessions").document(session_id).update(updates)
    logger.info(f"Session updated: session_id={session_id} fields={list(updates.keys())}")


def get_player_sessions(player_uid: str) -> list[dict]:
    docs = (
        _db.collection("sessions")
        .where("player_uid", "==", player_uid)
        .order_by("uploaded_at", direction=firestore.Query.DESCENDING)
        .limit(20)
        .stream()
    )
    return [d.to_dict() for d in docs]


# ─── Clip CRUD ────────────────────────────────────────────────────────────────

def create_clip(session_id: str, clip_id: str, data: dict) -> None:
    (
        _db.collection("sessions")
        .document(session_id)
        .collection("clips")
        .document(clip_id)
        .set(data)
    )


def update_clip(session_id: str, clip_id: str, updates: dict) -> None:
    (
        _db.collection("sessions")
        .document(session_id)
        .collection("clips")
        .document(clip_id)
        .update(updates)
    )


def get_clips(session_id: str) -> list[dict]:
    docs = (
        _db.collection("sessions")
        .document(session_id)
        .collection("clips")
        .order_by("start_ms")
        .stream()
    )
    return [d.to_dict() for d in docs]


# ─── Tactics library ──────────────────────────────────────────────────────────

def get_tactics_for_game(game: str) -> list[dict]:
    docs = _db.collection("tactics").where("game", "==", game).stream()
    return [d.to_dict() for d in docs]


# ─── Storage ──────────────────────────────────────────────────────────────────

def upload_audio_to_storage(session_id: str, clip_id: str, audio_bytes: bytes) -> str:
    """Upload coach TTS audio to Firebase Storage and return public URL."""
    path = f"sessions/{session_id}/audio/{clip_id}.mp3"
    blob = _bucket.blob(path)
    blob.upload_from_string(audio_bytes, content_type="audio/mpeg")
    blob.make_public()
    url = blob.public_url
    logger.info(f"Audio uploaded: path={path}")
    return url
