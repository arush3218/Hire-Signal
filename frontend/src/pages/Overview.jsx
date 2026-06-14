import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { getOverview } from '../api/client'
import { useDemo } from '../App'
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip,
  LineChart, Line, CartesianGrid
} from 'recharts'

function KPICard({ title, value, subtitle, positive }) {
  return (
    <div className="bg-white shadow p-4 rounded-md border">
      <div className="text-sm text-gray-500">{title}</div>
      <div className="text-2xl font-bold text-[#111827]">{value}</div>
      {subtitle && (
        <div className={`text-xs mt-1 ${positive === true ? 'text-green-500' : positive === false ? 'text-red-400' : 'text-gray-400'}`}>
          {subtitle}
        </div>
      )}
    </div>
  )
}

function OverviewUI({ data }) {
  const topRolesData = (data.top_roles || []).map(r => ({
    name: r.role,
    value: r.count ?? r.postings ?? 0,
  }))

  const lineData = data.weekly_volume || []

  const wowPositive = data.wow_delta >= 0

  return (
    <div>
      <div className="grid grid-cols-4 gap-4 mb-6">
        <KPICard
          title="Total postings this week"
          value={(data.total_postings ?? 0).toLocaleString()}
          subtitle={data.wow_delta != null
            ? `${data.wow_delta >= 0 ? '▲' : '▼'} ${Math.abs(data.wow_delta).toFixed(1)}% WoW`
            : 'No data'}
          positive={wowPositive}
        />
        <KPICard
          title="Fastest growing role"
          value={data.fastest_growing_role ?? '—'}
          subtitle={data.fastest_growing_pct != null ? `▲ ${data.fastest_growing_pct.toFixed(1)}% WoW` : ''}
          positive={true}
        />
        <KPICard
          title="Most demanded skill"
          value={data.most_demanded_skill ?? '—'}
          subtitle={data.most_demanded_count != null ? `${data.most_demanded_count.toLocaleString()} postings` : ''}
        />
        <KPICard
          title="Remote % this week"
          value={data.remote_pct != null ? `${data.remote_pct.toFixed(1)}%` : '—'}
          subtitle={data.remote_wow_delta != null
            ? `${data.remote_wow_delta >= 0 ? '▲' : '▼'} ${Math.abs(data.remote_wow_delta).toFixed(1)}% WoW`
            : ''}
          positive={data.remote_wow_delta >= 0}
        />
      </div>

      <div className="grid grid-cols-2 gap-6">
        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-2">Top 8 Roles by Volume</h3>
          <div style={{ width: '100%', height: 320 }}>
            <ResponsiveContainer>
              <BarChart data={topRolesData} layout="vertical" margin={{ left: 20 }}>
                <XAxis type="number" tick={{ fontSize: 12 }} />
                <YAxis dataKey="name" type="category" width={140} tick={{ fontSize: 12 }} />
                <Tooltip formatter={(v) => v.toLocaleString()} />
                <Bar dataKey="value" fill="#6366f1" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-2">Total Market Posting Volume (last 8 weeks)</h3>
          <div style={{ width: '100%', height: 320 }}>
            <ResponsiveContainer>
              <LineChart data={lineData} margin={{ right: 16 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="week" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip formatter={(v) => v.toLocaleString()} />
                <Line
                  type="monotone"
                  dataKey="count"
                  stroke="#6366f1"
                  strokeWidth={2}
                  dot={false}
                  activeDot={{ r: 4 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  )
}

export default function Overview() {
  const { isDemo, mockData } = useDemo()

  const { data, isLoading, error } = useQuery({
    queryKey: ['overview'],
    queryFn: getOverview,
    enabled: !isDemo,
  })

  if (isDemo) return <OverviewUI data={mockData.overview} />
  if (isLoading) return <div className="p-8 text-gray-400">Loading overview...</div>
  if (error) return <div className="p-8 text-red-400">Error loading overview</div>

  return <OverviewUI data={data} />
}