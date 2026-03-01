import { initializeApp } from 'firebase/app'
import {
  getFirestore,
  doc,
  collection,
  onSnapshot,
  getDoc,
  getDocs,
  query,
  where,
  orderBy,
  limit,
  type Unsubscribe,
} from 'firebase/firestore'
import type { Session, Clip, Player } from '../types'

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY,
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN,
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID,
  storageBucket: import.meta.env.VITE_FIREBASE_STORAGE_BUCKET,
  messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID,
  appId: import.meta.env.VITE_FIREBASE_APP_ID,
}

const app = initializeApp(firebaseConfig)
export const db = getFirestore(app)

export function subscribeToSession(
  sessionId: string,
  callback: (session: Session | null) => void
): Unsubscribe {
  return onSnapshot(doc(db, 'sessions', sessionId), (snap) => {
    callback(snap.exists() ? (snap.data() as Session) : null)
  })
}

export function subscribeToClips(
  sessionId: string,
  callback: (clips: Clip[]) => void
): Unsubscribe {
  return onSnapshot(collection(db, 'sessions', sessionId, 'clips'), (snap) =>
    callback(snap.docs.map((d) => d.data() as Clip))
  )
}

export async function getPlayer(uid: string): Promise<Player | null> {
  const snap = await getDoc(doc(db, 'players', uid))
  return snap.exists() ? (snap.data() as Player) : null
}

export async function getSession(sessionId: string): Promise<Session | null> {
  const snap = await getDoc(doc(db, 'sessions', sessionId))
  if (!snap.exists()) return null
  const raw = snap.data()
  return {
    ...(raw as Session),
    // Always read coach_agent_id from Firestore — never hardcode null/undefined
    coach_agent_id: (raw['coach_agent_id'] as string | null) ?? null,
  }
}

export async function getPlayerSessions(playerUid: string): Promise<Session[]> {
  const q = query(
    collection(db, 'sessions'),
    where('player_uid', '==', playerUid),
    orderBy('uploaded_at', 'desc'),
    limit(20)
  )
  const snap = await getDocs(q)
  return snap.docs.map((d) => d.data() as Session)
}
