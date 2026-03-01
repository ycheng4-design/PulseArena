import { useParams } from 'react-router-dom'
import { useSession } from '../hooks/useSession'
import { CoachWidget } from '../components/coach/CoachWidget'
import { PersonaSelector } from '../components/dashboard/PersonaSelector'

export default function CoachingPage() {
  const { sessionId } = useParams<{ sessionId: string }>()
  const { session } = useSession(sessionId ?? null)

  const context = session
    ? `Game: ${session.game}. ` +
      `KDA: ${session.analysis?.kill_death_ratio.toFixed(2) ?? 'N/A'}. ` +
      `Decision quality: ${Math.round((session.analysis?.decision_quality ?? 0) * 100)}%. ` +
      `Weak areas: ${session.weak_areas.join(', ') || 'none identified'}. ` +
      `Strong areas: ${session.strong_areas.join(', ') || 'none identified'}.`
    : 'Session loading...'

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-display font-bold">Coaching Session</h1>
        <p className="text-gray-400 text-sm mt-1">
          Your AI coach has analyzed this session. Start talking to get personalized feedback.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <CoachWidget sessionContext={context} />
        <PersonaSelector />
      </div>

      {session?.coach_agent_id && (
        <div className="mt-4 card">
          <p className="text-xs text-gray-500">
            Agent ID: <span className="text-gray-300 font-mono">{session.coach_agent_id}</span>
          </p>
        </div>
      )}
    </div>
  )
}
