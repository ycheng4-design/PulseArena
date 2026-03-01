import { motion } from 'framer-motion'
import clsx from 'clsx'
import { PERSONAS } from '../../types'
import type { Persona } from '../../types'
import { useCoachStore } from '../../store/coachStore'

export function PersonaSelector() {
  const { persona, setPersona } = useCoachStore()

  return (
    <div className="card">
      <h3 className="font-display font-bold text-lg mb-4">Choose Your Coach</h3>
      <div className="grid grid-cols-1 gap-3">
        {PERSONAS.map((p) => (
          <motion.button
            key={p.id}
            onClick={() => setPersona(p.id as Persona)}
            whileHover={{ scale: 1.01 }}
            whileTap={{ scale: 0.99 }}
            className={clsx(
              'text-left p-4 rounded-xl border-2 transition-all',
              persona === p.id
                ? `${p.borderClass} bg-pulse-dark shadow-lg animate-pulse-glow`
                : 'border-pulse-border bg-pulse-card hover:border-gray-500'
            )}
          >
            <div className="flex items-center justify-between mb-1">
              <span
                className={clsx(
                  'font-display font-bold text-base',
                  persona === p.id ? p.accentClass : 'text-white'
                )}
              >
                {p.name}
              </span>
              {persona === p.id && (
                <span className={clsx('text-xs font-semibold px-2 py-0.5 rounded-full', p.accentClass)}>
                  ACTIVE
                </span>
              )}
            </div>
            <p className={clsx('text-xs font-semibold mb-1', p.accentClass)}>{p.tagline}</p>
            <p className="text-xs text-gray-400">{p.description}</p>
          </motion.button>
        ))}
      </div>
    </div>
  )
}
