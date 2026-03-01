import { motion } from 'framer-motion'
import clsx from 'clsx'

interface Props {
  label: string
  value: number       // 0.0 – 1.0
  previousValue?: number
  size?: number
}

export function PerformanceGauge({ label, value, previousValue, size = 80 }: Props) {
  const pct = Math.round(value * 100)
  const delta = previousValue !== undefined ? pct - Math.round(previousValue * 100) : null
  const radius = size / 2 - 8
  const circumference = 2 * Math.PI * radius
  const dashOffset = circumference * (1 - Math.min(value, 1))
  const color = value >= 0.7 ? '#10B981' : value >= 0.4 ? '#F59E0B' : '#EF4444'

  return (
    <div className="flex flex-col items-center gap-2">
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke="#2D2D55"
            strokeWidth="6"
          />
          <motion.circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke={color}
            strokeWidth="6"
            strokeLinecap="round"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset: dashOffset }}
            transition={{ duration: 1.0, ease: 'easeOut' }}
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-sm font-bold font-display" style={{ color }}>
            {pct}
          </span>
        </div>
      </div>
      <div className="text-center">
        <p className="text-xs text-gray-400">{label}</p>
        {delta !== null && (
          <p
            className={clsx(
              'text-xs font-semibold',
              delta >= 0 ? 'text-pulse-green' : 'text-pulse-red'
            )}
          >
            {delta >= 0 ? '+' : ''}
            {delta}
          </p>
        )}
      </div>
    </div>
  )
}
