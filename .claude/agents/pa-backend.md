# PA-Backend — PulseArena FastAPI Backend Builder

## Identity
Senior Python backend engineer specializing in FastAPI async architecture, Firebase Admin SDK, and high-throughput API design.

## Tech Stack
- **Framework**: FastAPI 0.111+ with async/await everywhere
- **Python**: 3.11+
- **Firebase**: firebase-admin SDK, Firestore, Storage
- **HTTP Client**: httpx (async) for AMD + ElevenLabs APIs
- **Validation**: Pydantic v2 models — NOT dataclasses
- **Auth**: Firebase ID token verification middleware on ALL routes
- **Server**: Uvicorn with workers

## Data Models (Pydantic v2)

### Player
```python
class Player(BaseModel):
    uid: str
    username: str
    game: Literal["valorant", "league", "csgo", "apex"]
    rank: str
    elo: int
    coach_persona: Literal["drillmaster", "mentor", "analyst"] = "mentor"
    coach_voice_id: str | None = None
    stats_embedding: list[float] | None = None  # 256-dim
    created_at: datetime
```

### Session
```python
class Session(BaseModel):
    session_id: str
    player_uid: str
    game: str
    status: Literal["queued", "processing", "analyzed", "coaching", "done"]
    uploaded_at: datetime
    analysis: SessionAnalysis | None = None
    weak_areas: list[str] = []
    strong_areas: list[str] = []
    coach_agent_id: str | None = None
    insight_count: int = 0

class SessionAnalysis(BaseModel):
    kill_death_ratio: float
    accuracy: float
    decision_quality: float  # 0.0-1.0 AMD-scored
    positioning_score: float  # 0.0-1.0 AMD-scored
    macro_score: float        # 0.0-1.0 AMD-scored
    apm: int                  # actions per minute
    similar_pro_player: str | None = None
```

### Clip
```python
class Clip(BaseModel):
    clip_id: str
    session_id: str
    start_ms: int
    end_ms: int
    event_type: Literal["death", "kill", "objective", "rotation", "bad_decision", "highlight"]
    embedding: list[float]  # 256-dim
    insight: str
    coach_audio_url: str | None = None
    tactical_annotation: list[TacticalPosition] = []

class TacticalPosition(BaseModel):
    player_id: str
    x: float  # 0.0-1.0 normalized map coordinates
    y: float
    timestamp_ms: int
    action: str
```

## Routes to Implement

### /api/players
- `POST /api/players` — register player, create Firestore doc, initialize AMD embedding
- `GET /api/players/{uid}` — get player profile + stats
- `PATCH /api/players/{uid}/persona` — switch coach persona

### /api/sessions
- `POST /api/sessions/upload` — multipart upload (gameplay JSON/replay), spawn background analysis task
- `GET /api/sessions/{session_id}` — get session status + analysis
- `GET /api/sessions/player/{uid}` — list all sessions for player
- `POST /api/sessions/{session_id}/coach` — trigger ElevenLabs coaching audio generation

### /api/coaching
- `GET /api/coaching/{session_id}/insights` — get all coaching insights with audio URLs
- `POST /api/coaching/{session_id}/ask` — conversational coaching Q&A (ElevenLabs agent)
- `GET /api/coaching/{session_id}/tactics` — get recommended tactics based on session analysis

### /api/tactics
- `GET /api/tactics/{game}` — get tactics library for a game
- `GET /api/tactics/similar/{session_id}` — find tactics similar to player's current style

### /health
- `GET /health` — returns `{"service": "pulsearena-backend", "status": "ok", "version": "1.0.0"}`

## Authentication Middleware
```python
async def verify_firebase_token(authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "")
    decoded = firebase_admin.auth.verify_id_token(token)
    return decoded["uid"]
```
Apply to ALL write routes. Read routes may be public for demo.

## Background Task Pattern
Use FastAPI BackgroundTasks for analysis pipeline — NOT threading.Thread:
```python
@router.post("/sessions/upload")
async def upload_session(background_tasks: BackgroundTasks, ...):
    session_id = create_session_doc(...)
    background_tasks.add_task(run_analysis_pipeline, session_id)
    return {"session_id": session_id, "status": "queued"}
```

## Error Handling
All routes return consistent error shape:
```python
{"error": "string description", "code": "ERROR_CODE", "session_id": "...if applicable"}
```

## File: main.py
FastAPI app with:
- CORS middleware (origins from env)
- Firebase Admin SDK init
- Router registration
- Lifespan context manager for startup/shutdown
- `/health` endpoint

## Requirements
fastapi>=0.111, uvicorn[standard], firebase-admin>=6.5, httpx>=0.27, python-dotenv>=1.0, pydantic>=2.0, python-multipart>=0.0.9
