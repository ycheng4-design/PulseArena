import { Link } from 'react-router-dom'
import { PersonaSelector } from '../components/dashboard/PersonaSelector'
import { SessionCard } from '../components/dashboard/SessionCard'
import type { Session } from '../types'

// Demo sessions — replaced with Firestore real-time in production
const DEMO_SESSIONS: Session[] = [
  {
    session_id: 'session_demo_valorant_a1b2c3',
    player_uid: 'demo',
    game: 'valorant',
    status: 'done',
    uploaded_at: new Date().toISOString(),
    analysis: {
      kill_death_ratio: 1.4,
      accuracy: 0.28,
      decision_quality: 0.34,
      positioning_score: 0.44,
      macro_score: 0.58,
      apm: 94,
      similar_pro_player: 'TenZ',
    },
    weak_areas: ['positioning', 'rotation'],
    strong_areas: ['aim', 'clutch'],
    coach_agent_id: null,
    insight_count: 12,
  },
  {
    session_id: 'session_demo_csgo_x9y8z7',
    player_uid: 'demo',
    game: 'csgo',
    status: 'analyzed',
    uploaded_at: new Date(Date.now() - 3_600_000).toISOString(),
    analysis: {
      kill_death_ratio: 0.8,
      accuracy: 0.21,
      decision_quality: 0.42,
      positioning_score: 0.38,
      macro_score: 0.61,
      apm: 78,
      similar_pro_player: null,
    },
    weak_areas: ['economy', 'death'],
    strong_areas: ['objective'],
    coach_agent_id: null,
    insight_count: 8,
  },
]

export default function DashboardPage() {
  return (
    <div className="p-6 max-w-6xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-display font-bold tracking-wide">
          Performance Hub
        </h1>
        <p className="text-gray-400 mt-1">
          Upload replays · AMD AI analysis · ElevenLabs coaching · 3D tactical replay
        </p>
      </div>

      {/* Stats bar */}
      <div className="grid grid-cols-4 gap-4 mb-8">
        {[
          { label: 'Sessions Analyzed', value: '12' },
          { label: 'Avg Decision Score', value: '41%' },
          { label: 'Coach Streak', value: '3 days' },
          { label: 'Rank Delta', value: '+82 ELO' },
        ].map(({ label, value }) => (
          <div key={label} className="card text-center">
            <p className="text-2xl font-display font-bold text-pulse-purple">{value}</p>
            <p className="text-xs text-gray-500 mt-1">{label}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Sessions list */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="font-display font-bold text-xl">Recent Sessions</h2>
            <Link to="/upload" className="btn-primary text-sm">
              + Upload Replay
            </Link>
          </div>
          {DEMO_SESSIONS.map((s) => (
            <SessionCard key={s.session_id} session={s} />
          ))}
        </div>

        {/* Coach persona selector */}
        <div>
          <PersonaSelector />
        </div>
      </div>
    </div>
  )
}
