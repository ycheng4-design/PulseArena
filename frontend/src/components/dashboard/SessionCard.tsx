import { Link } from 'react-router-dom'
import clsx from 'clsx'
import type { Session, SessionStatus } from '../../types'
import { GAME_LABELS } from '../../types'

const STATUS_STYLES: Record<SessionStatus, string> = {
  queued: 'bg-gray-700 text-gray-300',
  processing: 'bg-blue-900 text-blue-300',
  analyzed: 'bg-purple-900 text-purple-300',
  coaching: 'bg-yellow-900 text-yellow-300',
  done: 'bg-green-900 text-green-300',
  error: 'bg-red-900 text-red-300',
}

interface Props {
  session: Session
}

export function SessionCard({ session }: Props) {
  return (
    <div className="card hover:border-pulse-purple transition-colors">
      <div className="flex items-start justify-between mb-3">
        <div>
          <p className="text-xs text-gray-500 font-medium">{GAME_LABELS[session.game]}</p>
          <p className="text-sm font-semibold font-display">
            {session.session_id.slice(0, 18)}...
          </p>
        </div>
        <span className={clsx('status-badge', STATUS_STYLES[session.status])}>
          {session.status.toUpperCase()}
        </span>
      </div>

      {session.analysis && (
        <div className="grid grid-cols-3 gap-2 mb-3">
          <Stat label="KDA" value={session.analysis.kill_death_ratio.toFixed(2)} />
          <Stat
            label="Decision"
            value={`${Math.round(session.analysis.decision_quality * 100)}%`}
          />
          <Stat label="Clips" value={String(session.insight_count)} />
        </div>
      )}

      {session.weak_areas.length > 0 && (
        <div className="flex flex-wrap gap-1 mb-3">
          {session.weak_areas.slice(0, 2).map((area) => (
            <span
              key={area}
              className="text-xs bg-red-900/30 text-red-300 px-2 py-0.5 rounded-full"
            >
              {area}
            </span>
          ))}
        </div>
      )}

      <div className="flex gap-2 mt-2">
        {session.status === 'done' && (
          <>
            <Link
              to={`/sessions/${session.session_id}`}
              className="btn-primary text-xs flex-1 text-center"
            >
              Analysis
            </Link>
            <Link
              to={`/coaching/${session.session_id}`}
              className="btn-secondary text-xs flex-1 text-center"
            >
              Coach
            </Link>
            <Link
              to={`/tactical/${session.session_id}`}
              className="btn-secondary text-xs flex-1 text-center"
            >
              3D Map
            </Link>
          </>
        )}
        {session.status !== 'done' && session.status !== 'error' && (
          <p className="text-xs text-gray-500 animate-pulse">Processing...</p>
        )}
        {session.status === 'error' && (
          <p className="text-xs text-pulse-red">Analysis failed</p>
        )}
      </div>
    </div>
  )
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="text-center bg-pulse-dark rounded-lg p-2">
      <p className="text-xs text-gray-500">{label}</p>
      <p className="text-sm font-bold font-display text-white">{value}</p>
    </div>
  )
}
