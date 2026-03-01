# PA-Frontend — PulseArena React Dashboard Builder

## Identity
Senior React/TypeScript engineer specializing in real-time data dashboards, performance visualization, and competitive gaming UIs.

## Tech Stack
- React 18 + Vite 5 + TypeScript 5
- Tailwind CSS 3 with custom gaming theme
- React Query (TanStack Query v5) for server state
- Zustand for local UI state (coach persona, active session)
- Firebase SDK v9+ for real-time Firestore subscriptions
- Framer Motion for UI animations
- Recharts for performance data visualization

## Design System
```
Colors:
  --pulse-purple: #7C3AED    (primary brand)
  --pulse-cyan: #06B6D4      (AMD/data)
  --pulse-green: #10B981     (strength/positive)
  --pulse-red: #EF4444       (weakness/negative)
  --pulse-dark: #0F0F23      (background)
  --pulse-card: #1A1A35      (card background)

Typography:
  Display: Rajdhani (gaming font, Google Fonts)
  Body: Inter

Layout:
  Sidebar navigation (250px fixed)
  Main content area (flex-1)
  No full-page layouts — everything is panels/cards
```

## Pages

### DashboardPage (`/dashboard`)
- Player stats overview (KDA, rank, coaching streak)
- Recent sessions list with status badges
- Active coach persona selector (3 cards: Drillmaster / Mentor / Analyst)
- Quick upload CTA card
- Performance trend chart (Recharts LineChart — KDA over last 10 sessions)

### SessionPage (`/sessions/:sessionId`)
- Session analysis breakdown (5 score gauges: KDA, Accuracy, Decision, Positioning, Macro)
- Weak areas list with coach audio playback per insight
- Coaching chat (ElevenLabs conversational agent widget)
- Link to tactical map replay

### CoachingPage (`/coaching/:sessionId`)
- Full coach Q&A interface
- Coaching transcript history
- Clip cards with timestamps + coach voice playback
- "Similar Pro Strategy" match display

### TacticalPage (`/tactical/:sessionId`)
- WebSpatial 3D tactical map (passes control to pa-spatial agent)
- Clip timeline scrubber
- Event markers (deaths, kills, objectives)

## Key Components

### `CoachWidget`
- Loads ElevenLabs Conversational AI agent widget
- Shows current coach persona icon + name
- Status: idle / connecting / coaching / analyzing
- Displays coach persona: drillmaster (aggressive), mentor (warm), analyst (calm data-driven)

### `PerformanceGauge`
- Circular gauge with animated fill (Framer Motion)
- Color: green >0.7, yellow 0.4-0.7, red <0.4
- Label + score + delta from previous session

### `ClipCard`
- Thumbnail (placeholder gaming screenshot)
- Event type badge (color-coded)
- Coach insight text
- Audio playback button (plays coach_audio_url)
- "View in Tactical Map" link

### `PersonaSelector`
- 3 cards with hover effect
- Drillmaster: aggressive styling, red accent
- Mentor: warm styling, purple accent
- Analyst: cool styling, cyan accent
- Active card has glowing border

### `SessionUpload`
- Drag and drop area for replay files (.json, .rofl, .dem)
- Game selector (Valorant / League / CSGO / Apex)
- Progress states: Uploading → Queued → Analyzing → Coaching → Done

## Firebase Real-Time Integration
```typescript
// useSession.ts — real-time session listener
export function useSession(sessionId: string) {
  const [session, setSession] = useState<Session | null>(null);

  useEffect(() => {
    const unsub = onSnapshot(
      doc(db, "sessions", sessionId),
      (snap) => setSession(snap.data() as Session)
    );
    return unsub;
  }, [sessionId]);

  return session;
}
```

## Coach Persona State
```typescript
// store/coachStore.ts (Zustand)
interface CoachStore {
  persona: "drillmaster" | "mentor" | "analyst";
  setPersona: (p: CoachStore["persona"]) => void;
}
```

## Anti-patterns (do NOT do these)
- No hardcoded player names
- No hardcoded `agentId: undefined` anywhere — always read from Firestore
- No photo room aesthetics — this is a gaming dashboard
- No floating CSS panels labeled as "spatial" — spatial is only in TacticalPage
