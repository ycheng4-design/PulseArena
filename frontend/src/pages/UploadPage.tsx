import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import type { Game } from '../types'
import { GAME_LABELS } from '../types'

const GAMES = Object.keys(GAME_LABELS) as Game[]

function generateDemoEvents(game: Game) {
  const types = ['kill', 'death', 'bad_decision', 'objective', 'kill', 'death', 'rotation', 'highlight']
  return types.map((type, i) => ({
    event_type: type,
    timestamp_ms: i * 45_000 + Math.round(Math.random() * 10_000),
    x: Math.random(),
    y: Math.random(),
    game,
  }))
}

export default function UploadPage() {
  const [game, setGame] = useState<Game>('valorant')
  const [phase, setPhase] = useState<'idle' | 'uploading' | 'queued'>('idle')
  const [sessionId, setSessionId] = useState<string | null>(null)
  const navigate = useNavigate()

  async function handleUpload() {
    setPhase('uploading')
    // Demo: simulate pipeline handoff (real path calls POST /api/sessions/upload)
    const events = generateDemoEvents(game)
    await new Promise((r) => setTimeout(r, 1800))
    const id = `session_demo_${Date.now().toString(36)}`
    setSessionId(id)
    setPhase('queued')
  }

  return (
    <div className="p-6 max-w-2xl mx-auto">
      <h1 className="text-3xl font-display font-bold mb-2">Upload Replay</h1>
      <p className="text-gray-400 mb-8">
        AMD MI300X will embed every game event into 256-dim vectors and score your decisions.
      </p>

      <div className="card space-y-6">
        {/* Game selector */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-3">
            Select Game
          </label>
          <div className="grid grid-cols-2 gap-3">
            {GAMES.map((g) => (
              <button
                key={g}
                onClick={() => setGame(g)}
                className={`p-3 rounded-xl border-2 text-sm font-semibold transition-all ${
                  game === g
                    ? 'border-pulse-purple bg-purple-900/20 text-white'
                    : 'border-pulse-border text-gray-400 hover:text-white hover:border-gray-500'
                }`}
              >
                {GAME_LABELS[g]}
              </button>
            ))}
          </div>
        </div>

        {/* Drop zone */}
        <div className="border-2 border-dashed border-pulse-border rounded-xl p-10 text-center hover:border-pulse-purple transition-colors cursor-pointer">
          <p className="text-4xl mb-3">🎮</p>
          <p className="text-gray-300 font-medium">Drop your replay file here</p>
          <p className="text-gray-500 text-sm mt-1">.json · .rofl · .dem · up to 50 MB</p>
          <p className="text-pulse-purple text-xs mt-4 font-semibold">
            Demo mode: AMD analysis runs on auto-generated events
          </p>
        </div>

        {/* AMD pipeline info */}
        <div className="bg-pulse-dark rounded-xl p-4 space-y-2 text-xs text-gray-400">
          <p className="font-semibold text-gray-300">What happens next:</p>
          <p>1. Events sent to AMD MI300X → 256-dim embeddings (asyncio.gather concurrent)</p>
          <p>2. Decision quality scored by AMD LLaMA 3.1 8B</p>
          <p>3. ElevenLabs KB built from coaching insights → persona agent created</p>
          <p>4. Top 3 clip TTS audio generated concurrently</p>
        </div>

        {/* CTA */}
        {phase === 'idle' && (
          <button onClick={handleUpload} className="btn-primary w-full py-3 text-base">
            Analyze with AMD AI →
          </button>
        )}

        {phase === 'uploading' && (
          <div className="text-center py-4">
            <div className="w-6 h-6 border-2 border-pulse-purple border-t-transparent rounded-full animate-spin mx-auto mb-2" />
            <p className="text-gray-300 text-sm">Sending to AMD MI300X...</p>
          </div>
        )}

        {phase === 'queued' && (
          <div className="bg-green-900/20 border border-green-700 rounded-xl p-4 text-center">
            <p className="text-green-400 font-semibold font-display text-lg">Analysis Queued</p>
            <p className="text-gray-400 text-sm mt-1">{sessionId}</p>
            <div className="flex gap-3 mt-3 justify-center">
              <button
                onClick={() => navigate(`/sessions/${sessionId}`)}
                className="btn-primary text-sm"
              >
                View Live Analysis →
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
