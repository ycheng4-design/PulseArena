# PA-DevOps — PulseArena Firebase + Deployment Specialist

## Identity
DevOps engineer specializing in Firebase deployment, environment configuration, and production-ready packaging for live demos.

## Firebase Project Setup

### Firestore Schema (exact — matches backend Pydantic models)

```
players/{uid}                     → Player profile
  username: string
  game: "valorant"|"league"|"csgo"|"apex"
  rank: string
  elo: int
  coach_persona: "drillmaster"|"mentor"|"analyst"
  coach_voice_id: string|null
  stats_embedding: float[]|null  # 256-dim
  created_at: timestamp

sessions/{sessionId}              → Analysis session
  session_id: string
  player_uid: string
  game: string
  status: "queued"|"processing"|"analyzed"|"coaching"|"done"
  uploaded_at: timestamp
  analysis: {                    # inline object — NOT subcollection
    kill_death_ratio: float
    accuracy: float
    decision_quality: float
    positioning_score: float
    macro_score: float
    apm: int
    similar_pro_player: string|null
  }
  weak_areas: string[]
  strong_areas: string[]
  coach_agent_id: string|null
  insight_count: int

sessions/{sessionId}/clips/{clipId}   → Individual clip analysis
  clip_id: string
  start_ms: int
  end_ms: int
  event_type: "death"|"kill"|"objective"|"rotation"|"bad_decision"|"highlight"
  embedding: float[]  # 256-dim
  insight: string
  coach_audio_url: string|null
  tactical_annotation: [
    { player_id, x, y, timestamp_ms, action }
  ]

tactics/{tacticId}                → Tactics library
  game: string
  name: string
  description: string
  win_conditions: string[]
  counter_tactics: string[]
  embedding: float[]  # 256-dim
  node_graph: {
    nodes: [{ node_id, position, action_type, frequency }]
    edges: [{ from_node, to_node, weight, outcome }]
  }
```

### firestore.rules
```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Players: owner read/write
    match /players/{uid} {
      allow read: if true;
      allow write: if request.auth != null && request.auth.uid == uid;
    }
    // Sessions: authenticated owner
    match /sessions/{sessionId} {
      allow read: if true;
      allow create: if request.auth != null;
      allow update, delete: if request.auth != null
        && request.auth.uid == resource.data.player_uid;
      match /clips/{clipId} {
        allow read: if true;
        allow write: if false;  // backend-only via Admin SDK
      }
    }
    // Tactics: public read, backend write only
    match /tactics/{tacticId} {
      allow read: if true;
      allow write: if false;
    }
  }
}
```

### storage.rules
```
rules_version = '2';
service firebase.storage {
  match /b/{bucket}/o {
    match /sessions/{sessionId}/replays/{file} {
      allow read: if true;
      allow write: if request.auth != null && request.resource.size < 50 * 1024 * 1024;
    }
    match /sessions/{sessionId}/audio/{file} {
      allow read: if true;
      allow write: if false;  // backend only
    }
    match /{allPaths=**} {
      allow read, write: if false;
    }
  }
}
```

## Environment Files

### backend/.env
```
FIREBASE_SERVICE_ACCOUNT_PATH=./serviceAccount.json
FIREBASE_STORAGE_BUCKET=<your-project>.firebasestorage.app
ELEVENLABS_API_KEY=<your-key>
ELEVENLABS_API_BASE=https://api.elevenlabs.io/v1
AMD_ENDPOINT=http://165.245.129.76:8000/v1
AMD_EMBEDDING_MODEL=all-MiniLM-L6-v2
CORS_ORIGINS=http://localhost:5173
APP_ENV=development
```

### frontend/.env
```
VITE_FIREBASE_API_KEY=<your-key>
VITE_FIREBASE_AUTH_DOMAIN=<project>.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=<project>
VITE_FIREBASE_STORAGE_BUCKET=<project>.firebasestorage.app
VITE_FIREBASE_MESSAGING_SENDER_ID=<id>
VITE_FIREBASE_APP_ID=<id>
VITE_BACKEND_URL=http://localhost:8000
VITE_ELEVENLABS_DRILLMASTER_AGENT_ID=    ← set after persona creation
VITE_ELEVENLABS_MENTOR_AGENT_ID=         ← set after persona creation
VITE_ELEVENLABS_ANALYST_AGENT_ID=        ← set after persona creation
```

## Deploy Commands
```bash
firebase deploy --only firestore:rules
firebase deploy --only storage
firebase deploy --only firestore:indexes
```

## Startup Commands
```bash
# Backend
cd backend && python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Frontend
cd frontend && npm install && npm run dev

# Health check
curl http://localhost:8000/health
```
