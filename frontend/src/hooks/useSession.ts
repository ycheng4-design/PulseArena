import { useEffect, useState } from 'react'
import { subscribeToSession, subscribeToClips } from '../services/firebase'
import type { Session, Clip } from '../types'

export function useSession(sessionId: string | null) {
  const [session, setSession] = useState<Session | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!sessionId) {
      setLoading(false)
      return
    }
    setLoading(true)
    const unsub = subscribeToSession(sessionId, (s) => {
      setSession(s)
      setLoading(false)
    })
    return unsub
  }, [sessionId])

  return { session, loading }
}

export function useClips(sessionId: string | null) {
  const [clips, setClips] = useState<Clip[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!sessionId) {
      setLoading(false)
      return
    }
    const unsub = subscribeToClips(sessionId, (c) => {
      setClips([...c].sort((a, b) => a.start_ms - b.start_ms))
      setLoading(false)
    })
    return unsub
  }, [sessionId])

  return { clips, loading }
}
