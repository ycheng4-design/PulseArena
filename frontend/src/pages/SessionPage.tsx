import { useParams, Link } from 'react-router-dom'
import { useSession, useClips } from '../hooks/useSession'
import { PerformanceGauge } from '../components/dashboard/PerformanceGauge'
import { EVENT_COLORS } from '../types'
import type { EventType } from '../types'

const STATUS_STEPS = ['queued', 'processing', 'analyzed', 'coaching', 'done'] as const

export default function SessionPage() {
  const { sessionId } = useParams<{ sessionId: string }>()
  const { session, loading } = useSession(sessionId ?? null)
  const { clips } = useClips(sessionId ?? null)

  if (loading) return <Loader />
  if (!session) return <NotFound />

  const currentStep = STATUS_STEPS.indexOf(
    session.status as (typeof STATUS_STEPS)[number]
  )

  return (
    <div className="p-6 max-w-5xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-display font-bold">Session Analysis</h1>
          <p className="text-gray-500 text-sm mt-0.5">
            {session.game.toUpperCase()} · {sessionId}
          </p>
        </div>
        {session.status === 'done' && (
          <div className="flex gap-2">
            <Link to={`/coaching/${sessionId}`} className="btn-primary text-sm">
              Coach Me →
            </Link>
            <Link to={`/tactical/${sessionId}`} className="btn-secondary text-sm">
              3D Map
            </Link>
          </div>
        )}
      </div>

      {/* Pipeline progress */}
      <div className="card mb-6">
        <p className="text-xs text-gray-500 mb-3 font-medium">ANALYSIS PIPELINE</p>
        <div className="flex items-center justify-between">
          {STATUS_STEPS.map((step, i) => (
            <div key={step} className="flex flex-col items-center gap-1.5">
              <div
                className={`w-3 h-3 rounded-full transition-colors ${
                  i <= currentStep ? 'bg-pulse-purple' : 'bg-gray-700'
                }`}
              />
              <p className="text-xs text-gray-500 capitalize">{step}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Performance gauges */}
      {session.analysis && (
        <div className="card mb-6">
          <h2 className="font-display font-bold text-lg mb-5">Performance Breakdown</h2>
          <div className="flex justify-around flex-wrap gap-6">
            <PerformanceGauge label="Decision" value={session.analysis.decision_quality} />
            <PerformanceGauge label="Positioning" value={session.analysis.positioning_score} />
            <PerformanceGauge label="Macro" value={session.analysis.macro_score} />
            <PerformanceGauge label="Accuracy" value={session.analysis.accuracy} />
          </div>
          <div className="mt-5 grid grid-cols-3 gap-3">
            <Stat label="Kill/Death Ratio" value={session.analysis.kill_death_ratio.toFixed(2)} />
            <Stat label="Actions/Min" value={String(session.analysis.apm)} />
            <Stat
              label="Pro Match"
              value={session.analysis.similar_pro_player ?? 'Calculating...'}
            />
          </div>
        </div>
      )}

      {/* Weak / strong areas */}
      {(session.weak_areas.length > 0 || session.strong_areas.length > 0) && (
        <div className="grid grid-cols-2 gap-4 mb-6">
          <div className="card">
            <h3 className="font-display font-semibold text-pulse-red mb-2">Weak Areas</h3>
            <div className="flex flex-wrap gap-1.5">
              {session.weak_areas.map((a) => (
                <span key={a} className="text-xs bg-red-900/30 text-red-300 px-2 py-0.5 rounded-full">
                  {a}
                </span>
              ))}
            </div>
          </div>
          <div className="card">
            <h3 className="font-display font-semibold text-pulse-green mb-2">Strong Areas</h3>
            <div className="flex flex-wrap gap-1.5">
              {session.strong_areas.map((a) => (
                <span key={a} className="text-xs bg-green-900/30 text-green-300 px-2 py-0.5 rounded-full">
                  {a}
                </span>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Clips */}
      {clips.length > 0 && (
        <div className="card">
          <h2 className="font-display font-bold text-lg mb-4">
            Key Moments ({clips.length})
          </h2>
          <div className="space-y-3">
            {clips.map((clip) => (
              <div
                key={clip.clip_id}
                className="flex items-start gap-3 p-3 bg-pulse-dark rounded-xl"
              >
                <div
                  className="w-2 h-2 rounded-full mt-1.5 flex-shrink-0"
                  style={{ backgroundColor: EVENT_COLORS[clip.event_type as EventType] }}
                />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold text-gray-400 capitalize">
                      {clip.event_type.replace('_', ' ')}
                    </span>
                    <span className="text-xs text-gray-600 flex-shrink-0">
                      {formatMs(clip.start_ms)}
                    </span>
                  </div>
                  <p className="text-sm text-gray-200 mt-0.5 leading-snug">{clip.insight}</p>
                </div>
                {clip.coach_audio_url && (
                  <audio
                    src={clip.coach_audio_url}
                    controls
                    className="w-28 h-8 flex-shrink-0"
                  />
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function formatMs(ms: number): string {
  const s = Math.floor(ms / 1000)
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="text-center bg-pulse-card rounded-lg p-3 border border-pulse-border">
      <p className="text-xs text-gray-500">{label}</p>
      <p className="text-lg font-bold font-display">{value}</p>
    </div>
  )
}

function Loader() {
  return (
    <div className="p-6 flex justify-center items-center min-h-64">
      <div className="w-8 h-8 border-2 border-pulse-purple border-t-transparent rounded-full animate-spin" />
    </div>
  )
}

function NotFound() {
  return (
    <div className="p-6">
      <p className="text-gray-400">Session not found.</p>
    </div>
  )
}
