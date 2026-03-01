import { useParams, Link } from 'react-router-dom'
import { useRef, useState } from 'react'
import { useClips } from '../hooks/useSession'
import type { Clip, EventType } from '../types'
import { EVENT_COLORS } from '../types'

export default function TacticalPage() {
  const { sessionId } = useParams<{ sessionId: string }>()
  const { clips, loading } = useClips(sessionId ?? null)
  const [selectedClip, setSelectedClip] = useState<Clip | null>(null)

  if (loading) {
    return (
      <div className="p-6 flex justify-center items-center min-h-64">
        <div className="w-8 h-8 border-2 border-pulse-purple border-t-transparent rounded-full animate-spin" />
      </div>
    )
  }

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-display font-bold">Tactical Replay</h1>
          <p className="text-gray-500 text-sm">
            3D battlefield · {clips.length} events · Z-axis = time progression
          </p>
        </div>
        <Link to={`/sessions/${sessionId}`} className="btn-secondary text-sm">
          ← Back to Analysis
        </Link>
      </div>

      {/* WebSpatial note */}
      <div className="card mb-4 flex items-center gap-3 py-3">
        <span className="text-pulse-cyan text-xl">🥽</span>
        <div>
          <p className="text-sm font-medium text-gray-300">WebSpatial Tactical Map</p>
          <p className="text-xs text-gray-500">
            On Apple Vision Pro: gaze at any marker for 2.5s to select. Browser: click to select.
            Z-depth of each marker = its timestamp in the match.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 3D Map Canvas */}
        <div className="lg:col-span-2">
          <TacticalMapCanvas clips={clips} onSelectClip={setSelectedClip} />
        </div>

        {/* Clip detail */}
        <div className="card">
          {selectedClip ? (
            <div>
              <div className="flex items-center gap-2 mb-3">
                <span
                  className="w-3 h-3 rounded-full flex-shrink-0"
                  style={{ backgroundColor: EVENT_COLORS[selectedClip.event_type as EventType] }}
                />
                <h3 className="font-display font-bold text-lg capitalize">
                  {selectedClip.event_type.replace('_', ' ')}
                </h3>
              </div>
              <p className="text-xs text-gray-500 mb-3">
                {formatMs(selectedClip.start_ms)} → {formatMs(selectedClip.end_ms)}
              </p>
              <p className="text-sm text-gray-200 leading-relaxed mb-4">
                {selectedClip.insight}
              </p>
              {selectedClip.coach_audio_url ? (
                <div>
                  <p className="text-xs text-gray-500 mb-1">Coach audio</p>
                  <audio src={selectedClip.coach_audio_url} controls className="w-full" />
                </div>
              ) : (
                <p className="text-xs text-gray-600">Coach audio generating...</p>
              )}
              <button
                onClick={() => setSelectedClip(null)}
                className="btn-secondary text-xs mt-4 w-full"
              >
                Deselect
              </button>
            </div>
          ) : (
            <div className="text-center text-gray-500 py-16">
              <p className="text-3xl mb-3">🎯</p>
              <p className="text-sm font-medium">Select an event</p>
              <p className="text-xs mt-1 text-gray-600">Click marker or gaze 2.5s on Vision Pro</p>
            </div>
          )}
        </div>
      </div>

      {/* Timeline scrubber */}
      <div className="card mt-5">
        <h3 className="font-display font-semibold mb-3 text-sm">Event Timeline</h3>
        <div className="flex gap-2 overflow-x-auto pb-2">
          {clips.map((clip) => (
            <button
              key={clip.clip_id}
              onClick={() => setSelectedClip(clip)}
              className="flex-shrink-0 px-3 py-2 rounded-lg text-xs font-semibold border transition-all hover:text-white"
              style={{
                borderColor:
                  selectedClip?.clip_id === clip.clip_id
                    ? EVENT_COLORS[clip.event_type as EventType]
                    : '#2D2D55',
                color:
                  selectedClip?.clip_id === clip.clip_id
                    ? '#fff'
                    : '#9CA3AF',
              }}
            >
              <span
                className="inline-block w-2 h-2 rounded-full mr-1.5"
                style={{ backgroundColor: EVENT_COLORS[clip.event_type as EventType] }}
              />
              {formatMs(clip.start_ms)}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}

// ─── Tactical Map Canvas ────────────────────────────────────────────────────

function TacticalMapCanvas({
  clips,
  onSelectClip,
}: {
  clips: Clip[]
  onSelectClip: (c: Clip) => void
}) {
  const totalDuration = Math.max(...clips.map((c) => c.end_ms), 1)

  return (
    <div
      className="relative bg-pulse-dark rounded-xl overflow-hidden border border-pulse-border"
      style={{ height: 460 }}
      // WebSpatial: enable-xr="auto" xr-background-material="glass" applied in XR build
    >
      {/* Map grid */}
      <svg className="absolute inset-0 w-full h-full opacity-10" aria-hidden>
        {[1, 2, 3, 4].map((i) => (
          <g key={i}>
            <line
              x1={`${i * 20}%`} y1="0"
              x2={`${i * 20}%`} y2="100%"
              stroke="#4B5563" strokeWidth="1"
            />
            <line
              x1="0" y1={`${i * 20}%`}
              x2="100%" y2={`${i * 20}%`}
              stroke="#4B5563" strokeWidth="1"
            />
          </g>
        ))}
      </svg>

      {/* Compass */}
      <div className="absolute top-3 right-3 text-xs text-gray-600 font-mono">
        <p>N ↑</p>
      </div>

      {/* Legend */}
      <div className="absolute bottom-3 left-3 flex flex-col gap-1">
        {Object.entries(EVENT_COLORS).map(([type, color]) => (
          <div key={type} className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full" style={{ backgroundColor: color }} />
            <span className="text-xs text-gray-500 capitalize">{type.replace('_', ' ')}</span>
          </div>
        ))}
      </div>

      {/* Event markers with gaze-dwell */}
      {clips.map((clip) => {
        const pos = clip.tactical_annotation[0]
        if (!pos) return null
        const zNorm = clip.start_ms / totalDuration
        const opacity = 0.4 + zNorm * 0.6
        const scale = 0.7 + zNorm * 0.4

        return (
          <GazeDwellMarker
            key={clip.clip_id}
            clip={clip}
            x={pos.x * 100}
            y={pos.y * 100}
            color={EVENT_COLORS[clip.event_type as EventType]}
            opacity={opacity}
            scale={scale}
            onSelect={onSelectClip}
          />
        )
      })}

      {clips.length === 0 && (
        <div className="absolute inset-0 flex items-center justify-center">
          <p className="text-gray-600 text-sm">No events to display yet</p>
        </div>
      )}
    </div>
  )
}

// ─── Gaze-Dwell Marker ──────────────────────────────────────────────────────
// On Apple Vision Pro: onPointerEnter fires when user gazes at element.
// After 2.5s dwell, the clip is selected — real hands-free gaze interaction.

function GazeDwellMarker({
  clip,
  x,
  y,
  color,
  opacity,
  scale,
  onSelect,
}: {
  clip: Clip
  x: number
  y: number
  color: string
  opacity: number
  scale: number
  onSelect: (c: Clip) => void
}) {
  const dwellRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const [dwelling, setDwelling] = useState(false)

  return (
    <div
      className="absolute cursor-pointer"
      style={{
        left: `${x}%`,
        top: `${y}%`,
        transform: `translate(-50%, -50%) scale(${scale})`,
        opacity,
        // WebSpatial: --xr-z-position: calc(timestamp_norm * 200px) applied in XR build
      }}
      onClick={() => onSelect(clip)}
      onPointerEnter={() => {
        setDwelling(true)
        // Gaze-dwell: 2500ms hover triggers selection on visionOS
        dwellRef.current = setTimeout(() => {
          onSelect(clip)
          setDwelling(false)
        }, 2500)
      }}
      onPointerLeave={() => {
        if (dwellRef.current) clearTimeout(dwellRef.current)
        setDwelling(false)
      }}
      role="button"
      aria-label={`${clip.event_type} at ${formatMs(clip.start_ms)}`}
    >
      <div
        className="w-4 h-4 rounded-full border-2 border-white/20 transition-all duration-200"
        style={{
          backgroundColor: color,
          boxShadow: dwelling ? `0 0 20px ${color}, 0 0 40px ${color}60` : `0 0 8px ${color}60`,
          transform: dwelling ? 'scale(2)' : 'scale(1)',
        }}
      />
      {dwelling && (
        <div
          className="absolute -bottom-5 left-1/2 -translate-x-1/2 text-xs text-white whitespace-nowrap"
          style={{ textShadow: '0 0 8px rgba(0,0,0,0.9)' }}
        >
          {formatMs(clip.start_ms)}
        </div>
      )}
    </div>
  )
}

function formatMs(ms: number): string {
  const s = Math.floor(ms / 1000)
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`
}
