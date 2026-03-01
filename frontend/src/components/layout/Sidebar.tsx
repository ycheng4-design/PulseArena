import { NavLink } from 'react-router-dom'
import clsx from 'clsx'

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: '⚡' },
  { to: '/upload', label: 'Upload Replay', icon: '↑' },
]

export function Sidebar() {
  return (
    <aside className="w-64 min-h-screen bg-pulse-card border-r border-pulse-border flex flex-col">
      <div className="px-6 py-8">
        <h1 className="text-2xl font-display font-bold text-white tracking-wide">
          PULSE<span className="text-pulse-purple">ARENA</span>
        </h1>
        <p className="text-xs text-gray-500 mt-1 font-medium">AI Esports Coach · H4H 2026</p>
      </div>
      <nav className="flex-1 px-3 space-y-1">
        {NAV_ITEMS.map(({ to, label, icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                isActive
                  ? 'bg-pulse-purple text-white'
                  : 'text-gray-400 hover:text-white hover:bg-pulse-border'
              )
            }
          >
            <span>{icon}</span>
            {label}
          </NavLink>
        ))}
      </nav>
      <div className="px-6 pb-6 text-xs text-gray-600 space-y-1">
        <p className="text-gray-500 font-medium">Tech stack</p>
        <p>AMD MI300X · 256-dim embeddings</p>
        <p>ElevenLabs · 3 coach personas</p>
        <p>WebSpatial · visionOS tactical map</p>
        <p>Firebase · real-time sync</p>
      </div>
    </aside>
  )
}
