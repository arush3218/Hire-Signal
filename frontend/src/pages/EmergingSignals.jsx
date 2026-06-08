import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { getEmerging } from '../api/client'

export default function EmergingSignals() {
  const { data, isLoading } = useQuery(['emerging'], getEmerging)
  const [filter, setFilter] = useState('rising')

  if (isLoading) return <div>Loading signals...</div>

  const items = (data && data.signals) || []
  const filtered = items.filter(s => filter === 'all' ? true : (filter === 'rising' ? s.direction === 'up' : s.direction === 'down'))

  return (
    <div>
      <div className="bg-white p-4 rounded shadow mb-4 flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold">Emerging Signals</h2>
          <div className="text-sm text-gray-500">Rising and falling skills & roles</div>
        </div>
        <div className="flex items-center gap-2">
          <select value={filter} onChange={e=>setFilter(e.target.value)} className="border px-3 py-2 rounded">
            <option value="rising">Rising</option>
            <option value="falling">Falling</option>
            <option value="all">All</option>
          </select>
        </div>
      </div>

      <div className="bg-white p-4 rounded shadow">
        <ul className="divide-y">
          {filtered.map((s, i) => (
            <li key={i} className="py-3 flex justify-between items-center">
              <div>
                <div className="font-medium">{s.label}</div>
                <div className="text-xs text-gray-500">{s.context}</div>
              </div>
              <div className={`px-3 py-1 rounded-full text-sm ${s.direction === 'up' ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                {s.direction === 'up' ? `▲ ${s.pct_change.toFixed(1)}%` : `▼ ${Math.abs(s.pct_change).toFixed(1)}%`}
              </div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}
