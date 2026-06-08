import React from 'react'
import { NavLink, Outlet } from 'react-router-dom'

const Sidebar = () => {
  const links = [
    ['Overview', '/overview'],
    ['Skills', '/skills'],
    ['Roles', '/roles'],
    ['Compare', '/compare'],
    ['Signals', '/signals'],
  ]
  return (
    <aside className="w-64 h-screen fixed top-0 left-0 bg-[#0f172a] text-white p-4">
      <div className="text-2xl font-bold mb-6" style={{color: '#6366f1'}}>HireSignal</div>
      <nav className="flex flex-col gap-2">
        {links.map(([label, to]) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `px-3 py-2 rounded-md hover:bg-gray-800 ${isActive ? 'bg-[#111827] border-l-4 border-[#6366f1]' : ''}`
            }
          >
            {label}
          </NavLink>
        ))}
      </nav>
    </aside>
  )
}

export default function App() {
  const isDemo = localStorage.getItem('demoMode') === 'true'
  
  const toggleDemo = () => {
    localStorage.setItem('demoMode', !isDemo)
    window.location.reload()
  }

  return (
    <div className="min-h-screen bg-white text-slate-900">
      <Sidebar />
      <main className="ml-64 p-6 relative">
        <div className="absolute top-6 right-6 z-50">
          <button 
            onClick={toggleDemo}
            className={`px-4 py-2 rounded-full text-sm font-semibold transition-all flex items-center gap-2 ${
              isDemo 
                ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-200' 
                : 'bg-white text-gray-600 hover:bg-gray-50 shadow-sm border border-gray-200'
            }`}
          >
            {isDemo && <span className="animate-pulse">✨</span>}
            {isDemo ? 'Demo Mode Active' : 'Enable Demo Mode'}
          </button>
        </div>
        <div className="max-w-screen-xl mx-auto pt-6">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
