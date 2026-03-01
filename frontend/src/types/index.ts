export type Game = 'valorant' | 'league' | 'csgo' | 'apex'
export type Persona = 'drillmaster' | 'mentor' | 'analyst'
export type SessionStatus = 'queued' | 'processing' | 'analyzed' | 'coaching' | 'done' | 'error'
export type EventType = 'death' | 'kill' | 'objective' | 'rotation' | 'bad_decision' | 'highlight'

export interface Player {
  uid: string
  username: string
  game: Game
  rank: string
  elo: number
  coach_persona: Persona
  coach_voice_id: string | null
  created_at: string
}

export interface SessionAnalysis {
  kill_death_ratio: number
  accuracy: number
  decision_quality: number
  positioning_score: number
  macro_score: number
  apm: number
  similar_pro_player: string | null
}

export interface Session {
  session_id: string
  player_uid: string
  game: Game
  status: SessionStatus
  uploaded_at: string
  analysis: SessionAnalysis | null
  weak_areas: string[]
  strong_areas: string[]
  coach_agent_id: string | null
  insight_count: number
}

export interface TacticalPosition {
  player_id: string
  x: number
  y: number
  timestamp_ms: number
  action: string
}

export interface Clip {
  clip_id: string
  session_id: string
  start_ms: number
  end_ms: number
  event_type: EventType
  insight: string
  coach_audio_url: string | null
  tactical_annotation: TacticalPosition[]
}

export interface PersonaConfig {
  id: Persona
  name: string
  tagline: string
  description: string
  color: string
  accentClass: string
  borderClass: string
}

export const PERSONAS: PersonaConfig[] = [
  {
    id: 'drillmaster',
    name: 'CoachForge',
    tagline: 'No Excuses. Only Wins.',
    description: 'Direct, military-style feedback. Identifies mistakes fast and demands fixes.',
    color: '#EF4444',
    accentClass: 'text-pulse-red',
    borderClass: 'border-pulse-red',
  },
  {
    id: 'mentor',
    name: 'Nexus',
    tagline: 'Every Player Has Potential.',
    description: 'Warm, patient coaching that builds confidence alongside mechanics.',
    color: '#7C3AED',
    accentClass: 'text-pulse-purple',
    borderClass: 'border-pulse-purple',
  },
  {
    id: 'analyst',
    name: 'DataCore',
    tagline: "Data Doesn't Lie.",
    description: 'Cold, precise metrics-based analysis. Pro benchmarks. No emotion.',
    color: '#06B6D4',
    accentClass: 'text-pulse-cyan',
    borderClass: 'border-pulse-cyan',
  },
]

export const GAME_LABELS: Record<Game, string> = {
  valorant: 'VALORANT',
  league: 'League of Legends',
  csgo: 'CS2',
  apex: 'Apex Legends',
}

export const EVENT_COLORS: Record<EventType, string> = {
  death: '#EF4444',
  kill: '#F59E0B',
  objective: '#10B981',
  rotation: '#06B6D4',
  bad_decision: '#8B5CF6',
  highlight: '#F97316',
}
