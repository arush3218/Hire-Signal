import React from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import App from './App'

// Lazy-load pages to keep scaffold small
const Overview = React.lazy(() => import('./pages/Overview'))
const Skills = React.lazy(() => import('./pages/SkillsHeatmap'))
const Roles = React.lazy(() => import('./pages/RoleDeepDive'))
const Compare = React.lazy(() => import('./pages/SkillCompare'))
const Signals = React.lazy(() => import('./pages/EmergingSignals'))

const queryClient = new QueryClient({ defaultOptions: { queries: { staleTime: 1000 * 60 * 60 } } })

function Root() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <React.Suspense fallback={<div className="p-6">Loading...</div>}>
          <Routes>
            <Route path="/" element={<App />}>
              <Route index element={<Navigate to="/overview" replace />} />
              <Route path="overview" element={<Overview />} />
              <Route path="skills" element={<Skills />} />
              <Route path="roles" element={<Roles />} />
              <Route path="compare" element={<Compare />} />
              <Route path="signals" element={<Signals />} />
            </Route>
          </Routes>
        </React.Suspense>
      </BrowserRouter>
    </QueryClientProvider>
  )
}

createRoot(document.getElementById('root')).render(<Root />)
