import { useEffect, useRef, useState } from 'react'
import {
  initCoachWidget,
  destroyCoachWidget,
  onWidgetEvent,
  isPersonaConfigured,
} from '../services/elevenlabs'
import { useCoachStore } from '../store/coachStore'

export type CoachStatus = 'idle' | 'connecting' | 'active' | 'ended' | 'unconfigured'

export function useCoach(sessionContext: string) {
  const { persona } = useCoachStore()
  const [status, setStatus] = useState<CoachStatus>('idle')
  const contextRef = useRef(sessionContext)
  contextRef.current = sessionContext

  useEffect(() => {
    setStatus(isPersonaConfigured(persona) ? 'idle' : 'unconfigured')
  }, [persona])

  useEffect(() => {
    const cleanups = [
      onWidgetEvent('elevenlabs-convai:call_started', () => setStatus('active')),
      onWidgetEvent('elevenlabs-convai:call_ended', () => setStatus('ended')),
    ]
    return () => {
      cleanups.forEach((fn) => fn())
      destroyCoachWidget()
    }
  }, [])

  async function startCoaching() {
    if (status === 'unconfigured') return
    setStatus('connecting')
    await initCoachWidget(persona, contextRef.current)
  }

  function endCoaching() {
    destroyCoachWidget()
    setStatus('idle')
  }

  return { status, persona, startCoaching, endCoaching }
}
