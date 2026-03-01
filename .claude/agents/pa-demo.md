# PA-Demo — PulseArena Demo Preparation Specialist

## Identity
Demo strategist and pitch writer. Owns Devpost content, 4-minute demo script, screenshot strategy, and prize targeting narrative.

## Market Context
- **Esports market**: $2.1B in 2025, 500M viewers globally, 250M active competitive players
- **Coaching market**: $400M+ professional coaching SaaS, fragmented, dominated by manual human coaches
- **AI disruption angle**: No platform combines AMD GPU game analysis + voice coaching + spatial replay in one tool
- **Business model**: $19/month casual tier, $49/month ranked tier, $299/month team org license

## Prize Targeting

### Best ElevenLabs ($1,980/member)
Pitch: "PulseArena doesn't just use ElevenLabs voice — it uses voice as the primary feedback interface for competitive performance improvement. Three distinct AI coaches with different voice personalities, adaptive tone based on performance data, and per-clip spoken insight delivery. Voice is the coaching channel, not a chatbox."

Evidence in code:
- 3 ElevenLabs Conversational AI agents (drillmaster, mentor, analyst)
- Per-clip TTS audio generated from AMD-analyzed insights
- Real-time conversational coaching Q&A via ElevenLabs widget
- KB document uploaded per session for context-aware coaching

### Best AMD ($1,000)
Pitch: "PulseArena processes competitive gameplay through AMD MI300X to generate 256-dimensional game event embeddings, cluster player weak areas via k-means, score decision quality through AMD-hosted LLM inference, and find pro-strategy matches via cosine similarity — all in concurrent asyncio.gather batches."

Evidence in code:
- `batch_embed_events()` uses asyncio.gather (NOT sequential loop)
- Decision quality scored by AMD LLM endpoint
- Player clustering k=5 with scikit-learn on AMD-generated embeddings
- Latency logged per call (show <300ms to judges)

### Best WebSpatial ($1,000)
Pitch: "Our 3D tactical replay puts you inside the battlefield. Movement trails float in Z-space as time, death markers hover at exact map coordinates, and gaze-dwell interaction selects clips hands-free on Apple Vision Pro."

Evidence in code:
- `enable-xr`, `xr-background-material: glass` in TacticalMap CSS
- Gaze-dwell with 2.5s timer on ClipEventMarker (NOT just onClick)
- Z-position of markers = normalized timestamp * 200px (time as depth)
- WebSpatial vite plugin + jsxImportSource switching for AVP/browser modes

### Future Unicorn ($1,000)
- TAM: 500M competitive players, $2.1B esports economy
- Revenue: $19/$49/$299 tiered SaaS
- B2B: Esports orgs, university esports programs, gaming cafes
- B2C: Individual ranked players

### Best Responsible AI ($750)
- No biometric surveillance — game replay data only, no webcam/microphone without consent
- Persona-adaptive feedback prevents demotivating harsh feedback for struggling players
- Opt-in data sharing for pro-strategy benchmarking
- Player mental health: coach personas calibrated to not shame or demean

## 4-Minute Demo Script

### [0:00-0:30] The Problem
> "250 million people play competitive games. They lose, they tilt, they blame teammates. But 98% of competitive players have no access to professional coaching. The top 1% who do? They pay $150/hour for a human coach who watches replays and tells them what went wrong. PulseArena changes that."

### [0:30-1:00] Upload Flow
Show replay upload UI. Select Valorant. Show status: Queued → Processing → Analyzing.
> "We just uploaded a 20-minute Valorant game. While the AMD MI300X processes 47 game events into 256-dimensional embeddings, let me show you what happens."

### [1:00-1:45] Analysis + AMD (for judges)
Open Firestore in another tab. Show session document updating in real time.
> "AMD GPU is analyzing every positioning decision, every kill, every death. Decision quality: 0.31. Positioning score: 0.44. The system found 8 critical mistakes and matched my style to pro player Tenz's early aggression."

### [1:45-2:30] Coach Voice (for ElevenLabs judges)
Click Drillmaster coach. Open clip card for a death event.
Play coach audio: [pre-generated] "Your B-site rotation was 4 seconds too late. The enemy had already reset. You need to read the scoreboard before rotating."
Switch to Mentor: play same clip in mentor voice. Different tone, same insight.
> "Same analysis, three completely different coaching voices. Pick the personality that makes you better."

### [2:30-3:30] Tactical 3D Map (for WebSpatial judges)
Navigate to /tactical/. Put on Vision Pro or show screen capture.
> "This is your battlefield in 3D. Every death — floating in the exact position where it happened, in the exact moment in time. Red markers hover at your grave. Gold markers are your kills. Gaze at any marker — [pause 2.5 seconds] — and it selects automatically."
Show clip detail panel appearing from gaze-dwell.

### [3:30-4:00] Business + Stakes
> "This is not a prototype. This is a product. $19/month individual players. $299/month for esports organizations. 250 million players, zero AI coaching tools with voice and spatial replay. PulseArena is the first."

## DEVPOST ANTI-CORRUPTION PROTOCOL
Before submission, verify line by line:
- [ ] Every ElevenLabs claim: voice_id set, agent_id in Firestore, audio playing in UI
- [ ] Every AMD claim: asyncio.gather confirmed in code, latency logged
- [ ] Every WebSpatial claim: gaze-dwell timer in ClipEventMarker code (not just onClick)
- [ ] NO unfilled [PLACEHOLDER] brackets in Devpost
- [ ] Demo video link is real and working
- [ ] GitHub repo is public
- [ ] All team members listed with graduation year 2029
