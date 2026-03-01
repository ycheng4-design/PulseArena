import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { Persona } from '../types'

interface CoachStore {
  persona: Persona
  setPersona: (p: Persona) => void
}

export const useCoachStore = create<CoachStore>()(
  persist(
    (set) => ({
      persona: 'mentor',
      setPersona: (persona) => set({ persona }),
    }),
    { name: 'pulsearena-coach-persona' }
  )
)
