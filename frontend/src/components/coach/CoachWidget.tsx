import { motion } from 'framer-motion'
import clsx from 'clsx'
import { useCoach } from '../../hooks/useCoach'
import type { CoachStatus } from '../../hooks/useCoach'
import { PERSONAS } from '../../types'

interface Props {
  sessionContext: string
}

const STATUS_LABELS: Record<CoachStatus, string> = {
  idle: 'Tap to start coaching',
  connecting: 'Connecting to coach...',
  active: 'Session active — speak now',
  ended: 'Session ended',
  unconfigured: 'Coach not configured',
}

export function CoachWidget({ sessionContext }: Props) {
  const { status, persona, startCoaching, endCoaching } = useCoach(sessionContext)
  const personaConfig = PERSONAS.find((p) => p.id === persona)!
  const isActive = status === 'active'
  const isConnecting = status === 'connecting'
  const isUnconfigured = status === 'unconfigured'

  return (
    <div className="card flex flex-col items-center gap-5 py-8">
      <div className="text-center">
        <h3
          className={clsx('font-display font-bold text-2xl', personaConfig.accentClass)}
        >
          {personaConfig.name}
        </h3>
        <p className="text-xs text-gray-400 mt-1">{personaConfig.tagline}</p>
      </div>

      <motion.button
        onClick={isActive ? endCoaching : startCoaching}
        disabled={isConnecting || isUnconfigured}
        whileHover={!isConnecting && !isUnconfigured ? { scale: 1.06 } : {}}
        whileTap={!isConnecting && !isUnconfigured ? { scale: 0.94 } : {}}
        className={clsx(
          'relative w-24 h-24 rounded-full flex items-center justify-center transition-all',
          isUnconfigured && 'cursor-not-allowed opacity-50',
          isConnecting && 'cursor-wait'
        )}
        style={{
          background: isActive ? '#EF4444' : personaConfig.color,
          boxShadow: isActive
            ? '0 0 40px rgba(239,68,68,0.7)'
            : `0 0 28px ${personaConfig.color}70`,
        }}
        aria-label={isActive ? 'End coaching session' : 'Start coaching session'}
      >
        {isConnecting ? (
          <div className="w-6 h-6 border-2 border-white border-t-transparent rounded-full animate-spin" />
        ) : (
          <span className="text-3xl" role="img" aria-hidden>
            {isActive ? '■' : '🎤'}
          </span>
        )}
        {isActive && (
          <span
            className="absolute inset-0 rounded-full animate-ping opacity-30"
            style={{ background: '#EF4444' }}
          />
        )}
      </motion.button>

      <div className="text-center space-y-1">
        <p className="text-sm text-gray-300">{STATUS_LABELS[status]}</p>
        {isUnconfigured && (
          <p className="text-xs text-gray-600">
            Set VITE_ELEVENLABS_{persona.toUpperCase()}_AGENT_ID in .env
          </p>
        )}
      </div>
    </div>
  )
}
