import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Suspense, lazy } from 'react'
import { Sidebar } from './components/layout/Sidebar'

const DashboardPage = lazy(() => import('./pages/DashboardPage'))
const SessionPage = lazy(() => import('./pages/SessionPage'))
const CoachingPage = lazy(() => import('./pages/CoachingPage'))
const TacticalPage = lazy(() => import('./pages/TacticalPage'))
const UploadPage = lazy(() => import('./pages/UploadPage'))

function PageLoader() {
  return (
    <div className="flex-1 flex items-center justify-center min-h-screen">
      <div className="w-8 h-8 border-2 border-pulse-purple border-t-transparent rounded-full animate-spin" />
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <div className="flex min-h-screen bg-pulse-dark">
        <Sidebar />
        <main className="flex-1 overflow-auto">
          <Suspense fallback={<PageLoader />}>
            <Routes>
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/upload" element={<UploadPage />} />
              <Route path="/sessions/:sessionId" element={<SessionPage />} />
              <Route path="/coaching/:sessionId" element={<CoachingPage />} />
              <Route path="/tactical/:sessionId" element={<TacticalPage />} />
            </Routes>
          </Suspense>
        </main>
      </div>
    </BrowserRouter>
  )
}
