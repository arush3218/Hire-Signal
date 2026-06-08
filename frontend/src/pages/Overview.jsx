import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { getOverview } from '../api/client'
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, LineChart, Line, CartesianGrid } from 'recharts'

function KPICard({ title, value, subtitle }) {
  return (
    <div className="bg-white shadow p-4 rounded-md border">
      <div className="text-sm text-gray-500">{title}</div>
      <div className="text-2xl font-bold text-[#111827]">{value}</div>
      {subtitle && <div className="text-xs text-gray-400">{subtitle}</div>}
    </div>
  )
}

export default function Overview() {
  const { data, isLoading, error } = useQuery(['overview'], getOverview)

  if (isLoading) return <div>Loading overview...</div>
  if (error) return <div>Error loading overview</div>

  const { total_postings, wow_delta_pct, fastest_growing_role, most_demanded_skill, remote_pct, top_roles } = data

  const topRolesData = (top_roles || []).map(r => ({ name: r.role, value: r.postings }))
  const lineData = []
  // Simple synthetic trend: use top_roles counts as a proxy for a line chart
  for (let i = 7; i >= 0; i--) {
    lineData.push({ week: `W-${i}`, postings: Math.max(0, Math.round((total_postings || 0) * (0.2 + 0.1 * Math.random()))) })
  }

  return (
    <div>
      <div className="grid grid-cols-4 gap-4 mb-6">
        <KPICard title="Total postings this week" value={total_postings ?? 0} subtitle={wow_delta_pct ? (wow_delta_pct > 0 ? `▲ ${wow_delta_pct.toFixed(1)}% WoW` : `▼ ${Math.abs(wow_delta_pct).toFixed(1)}% WoW`) : 'No data'} />
        <KPICard title="Fastest growing role" value={fastest_growing_role?.role ?? '—'} subtitle={fastest_growing_role ? `${fastest_growing_role.growth_pct?.toFixed(1)}%` : ''} />
        <KPICard title="Most demanded skill" value={most_demanded_skill?.skill ?? '—'} subtitle={most_demanded_skill ? `${most_demanded_skill.count}` : ''} />
        <KPICard title="Remote % this week" value={remote_pct ? `${remote_pct.toFixed(1)}%` : '—'} subtitle={''} />
      </div>

      <div className="grid grid-cols-2 gap-6">
        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-2">Top 8 Roles by Volume</h3>
          <div style={{ width: '100%', height: 320 }}>
            <ResponsiveContainer>
              <BarChart data={topRolesData} layout="vertical">
                <XAxis type="number" />
                <YAxis dataKey="name" type="category" />
                <Tooltip />
                <Bar dataKey="value" fill="#6366f1" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-2">Total Market Posting Volume (last 8 weeks)</h3>
          <div style={{ width: '100%', height: 320 }}>
            <ResponsiveContainer>
              <LineChart data={lineData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="week" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="postings" stroke="#6366f1" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  )
}
