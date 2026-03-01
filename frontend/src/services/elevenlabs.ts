// ElevenLabs Conversational AI widget integration for PulseArena
// Multi-persona AI coaches — NOT voice cloning

export type CoachPersona = 'drillmaster' | 'mentor' | 'analyst'

const PERSONA_AGENT_IDS: Record<CoachPersona, string> = {
  drillmaster: import.meta.env.VITE_ELEVENLABS_DRILLMASTER_AGENT_ID ?? '',
  mentor: import.meta.env.VITE_ELEVENLABS_MENTOR_AGENT_ID ?? '',
  analyst: import.meta.env.VITE_ELEVENLABS_ANALYST_AGENT_ID ?? '',
}

let widgetLoaded = false

function loadWidget(): Promise<void> {
  if (widgetLoaded) return Promise.resolve()
  return new Promise((resolve) => {
    const script = document.createElement('script')
    script.src = 'https://elevenlabs.io/convai-widget/index.js'
    script.async = true
    script.onload = () => {
      widgetLoaded = true
      resolve()
    }
    document.head.appendChild(script)
  })
}

let activeWidget: HTMLElement | null = null

export async function initCoachWidget(
  persona: CoachPersona,
  sessionContext: string
): Promise<void> {
  destroyCoachWidget()
  await loadWidget()
  const agentId = PERSONA_AGENT_IDS[persona]
  if (!agentId) {
    console.warn(`[PulseArena] No agent ID configured for persona: ${persona}`)
    return
  }
  const el = document.createElement('elevenlabs-convai')
  el.setAttribute('agent-id', agentId)
  el.setAttribute(
    'dynamic-variables',
    JSON.stringify({ session_context: sessionContext })
  )
  document.body.appendChild(el)
  activeWidget = el
}

export function destroyCoachWidget(): void {
  if (activeWidget) {
    activeWidget.remove()
    activeWidget = null
  }
}

export function getAgentId(persona: CoachPersona): string {
  return PERSONA_AGENT_IDS[persona]
}

export function isPersonaConfigured(persona: CoachPersona): boolean {
  return Boolean(PERSONA_AGENT_IDS[persona])
}

export type WidgetEvent =
  | 'elevenlabs-convai:call_started'
  | 'elevenlabs-convai:call_ended'
  | 'elevenlabs-convai:agent_speaking'
  | 'elevenlabs-convai:user_speaking'

export function onWidgetEvent(
  event: WidgetEvent,
  handler: (e: Event) => void
): () => void {
  window.addEventListener(event, handler)
  return () => window.removeEventListener(event, handler)
}
