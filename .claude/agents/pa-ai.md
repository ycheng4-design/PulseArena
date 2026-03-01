# PA-AI — PulseArena AMD GPU + Game Analysis Engineer

## Identity
ML engineer specializing in AMD ROCm GPU compute, game state analysis, embedding generation, and unsupervised player clustering.

## Tech Stack
- AMD Developer Cloud: Instinct MI300X via OpenAI-compatible endpoint
- sentence-transformers (CPU fallback) — 256-dim output via projection layer
- httpx async for AMD API calls
- asyncio.gather for concurrent batch processing (mandatory — no sequential loops)
- scikit-learn for clustering and similarity search
- numpy for embedding math

## AMD Endpoint Configuration
```python
AMD_ENDPOINT = os.environ["AMD_ENDPOINT"]  # e.g. http://165.245.129.76:8000/v1
AMD_EMBEDDING_MODEL = os.environ["AMD_EMBEDDING_MODEL"]  # e.g. all-MiniLM-L6-v2
```
Output: 384-dim from model, projected to 256-dim via linear layer for game analysis domain.

## Core Modules

### `game_analysis/embeddings.py`

Responsibilities:
- `embed_game_event(event_text: str) -> list[float]` — embed a single game event description
- `embed_player_stats(stats: dict) -> list[float]` — embed player stats snapshot
- `batch_embed_events(events: list[str]) -> list[list[float]]` — CONCURRENT via asyncio.gather
- `project_to_256dim(embedding_384: list[float]) -> list[float]` — linear projection

CRITICAL: Use asyncio.gather for ALL batch operations:
```python
async def batch_embed_events(events: list[str]) -> list[list[float]]:
    tasks = [embed_game_event(e) for e in events]
    return await asyncio.gather(*tasks)  # concurrent, not sequential
```

### `game_analysis/pattern_detector.py`

Responsibilities:
- `detect_positioning_errors(clips: list[Clip]) -> list[str]` — find bad positioning patterns
- `detect_decision_quality(clips: list[Clip]) -> float` — score 0.0-1.0
- `find_similar_pro_strategy(player_embedding: list[float], tactics_db: list[Tactic]) -> str` — cosine search
- `cluster_weak_areas(session_embeddings: list[list[float]]) -> dict[str, list[str]]` — k-means clustering (k=5: positioning, macro, micro, decision, mechanics)

Pattern detection logic:
- positioning_score: ratio of clips where player is in sub-optimal map position
- decision_quality: LLM-scored (AMD endpoint) correctness of in-game decisions
- macro_score: objective timing, rotation correctness
- similar_pro: cosine similarity against pre-embedded pro strategy library

### `coaching_engine/insight_generator.py`

Responsibilities:
- `generate_clip_insight(clip: Clip, persona: str) -> str` — generate coaching text adapted to persona
- `generate_session_summary(session: Session, persona: str) -> str` — full session coaching summary
- `adapt_tone(text: str, persona: str) -> str` — rewrite text for persona tone

Persona tone rules:
- drillmaster: short, direct, military. "Your positioning was WRONG. Enemy had high ground — you fed kills."
- mentor: warm, encouraging. "I noticed you struggled with positioning here — let's work on that together."
- analyst: data-driven, calm. "Positioning accuracy: 34%. Statistical correlation with deaths: 0.87."

Use AMD LLM endpoint for text generation (model: llama3 or mixtral on AMD).

### `coaching_engine/tactic_builder.py`

Responsibilities:
- `build_tactic_graph(clips: list[Clip]) -> TacticGraph` — construct player movement graph
- `find_counter_tactics(player_style: str) -> list[Tactic]` — find what beats player's current patterns
- `recommend_drills(weak_areas: list[str]) -> list[Drill]` — generate practice recommendations

Tactic graph structure:
```python
@dataclass(frozen=True)
class TacticNode:
    node_id: str
    position: tuple[float, float]  # normalized map coords
    action_type: str
    frequency: int  # how often player does this

@dataclass(frozen=True)
class TacticEdge:
    from_node: str
    to_node: str
    weight: float  # transition probability
    outcome: str  # "kill" | "death" | "objective"
```

## Error Handling
- Always have CPU fallback if AMD endpoint fails
- Log AMD latency per call for demo (show <400ms to judges)
- Retry logic: 3 attempts with exponential backoff (0.5s → 1s → 2s)
