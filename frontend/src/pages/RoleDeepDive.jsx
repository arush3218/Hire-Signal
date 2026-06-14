import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { getMetaRoles, getMetaSkills, getRoleProfile } from '../api/client'
import { useDemo } from '../App'
import {
  ResponsiveContainer, LineChart, Line, AreaChart, Area,
  BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, Tooltip, CartesianGrid, Legend
} from 'recharts'

const MOCK_ROLES = ['Data Analyst', 'Data Engineer', 'ML Engineer',
  'Analytics Engineer', 'Product Manager', 'Product Analyst',
  'UX Designer', 'DevOps Engineer']

const PIE_COLORS = ['#6366f1', '#10b981', '#f59e0b', '#ef4444']

function StatCard({ label, value, sub, color }) {
  return (
    <div className="bg-white border rounded-md p-4 shadow-sm">
      <div className="text-xs text-gray-400 uppercase tracking-wide mb-1">{label}</div>
      <div className={`text-2xl font-bold ${color ?? 'text-slate-800'}`}>{value}</div>
      {sub && <div className="text-xs text-gray-400 mt-0.5">{sub}</div>}
    </div>
  )
}

function RoleUI({ profile, role }) {
  const weekly        = profile.weekly_postings  || []
  const salaryTrend   = profile.salary_trend     || []
  const topSkills     = profile.top_skills       || []
  const topCompanies  = profile.top_companies    || []
  const seniority     = profile.seniority        || []
  const remoteBreakdown = profile.remote_breakdown || []

  return (
    <div className="space-y-6">
      {/* KPI row */}
      <div className="grid grid-cols-4 gap-4">
        <StatCard
          label="Postings this week"
          value={(profile.postings_this_week ?? 0).toLocaleString()}
          sub={profile.wow_delta != null
            ? `${profile.wow_delta >= 0 ? '▲' : '▼'} ${Math.abs(profile.wow_delta).toFixed(1)}% WoW`
            : null}
          color={profile.wow_delta >= 0 ? 'text-indigo-600' : 'text-red-500'}
        />
        <StatCard
          label="Avg Salary Range"
          value={profile.avg_salary_min
            ? `$${(profile.avg_salary_min / 1000).toFixed(0)}k – $${(profile.avg_salary_max / 1000).toFixed(0)}k`
            : '—'}
        />
        <StatCard
          label="Remote %"
          value={profile.remote_pct != null ? `${profile.remote_pct}%` : '—'}
        />
        <StatCard
          label="Entry Level %"
          value={profile.entry_pct != null ? `${profile.entry_pct}%` : '—'}
        />
      </div>

      {/* Posting trend + Salary band */}
      <div className="grid grid-cols-2 gap-6">
        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-3">Weekly Posting Volume</h3>
          <ResponsiveContainer width="100%" height={240}>
            <LineChart data={weekly}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="week" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip formatter={(v) => v.toLocaleString()} />
              <Line type="monotone" dataKey="count" stroke="#6366f1"
                strokeWidth={2} dot={false} activeDot={{ r: 4 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-3">Salary Band Trend</h3>
          <ResponsiveContainer width="100%" height={240}>
            <AreaChart data={salaryTrend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="week" tick={{ fontSize: 11 }} />
              <YAxis tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} tick={{ fontSize: 11 }} />
              <Tooltip formatter={(v) => `$${v.toLocaleString()}`} />
              <Area type="monotone" dataKey="max" stroke="#6366f1"
                fill="#eef2ff" strokeWidth={1.5} name="Max" />
              <Area type="monotone" dataKey="min" stroke="#818cf8"
                fill="#ffffff" strokeWidth={1.5} name="Min" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Seniority + Remote pies */}
      <div className="grid grid-cols-2 gap-6">
        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-3">Seniority Breakdown</h3>
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie data={seniority} dataKey="value" nameKey="name"
                cx="50%" cy="50%" outerRadius={80} label={({ name, value }) => `${name} ${value}%`}>
                {seniority.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
              </Pie>
              <Tooltip formatter={(v) => `${v}%`} />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-3">Remote / Hybrid / Onsite</h3>
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie data={remoteBreakdown} dataKey="value" nameKey="name"
                cx="50%" cy="50%" outerRadius={80} label={({ name, value }) => `${name} ${value}%`}>
                {remoteBreakdown.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
              </Pie>
              <Tooltip formatter={(v) => `${v}%`} />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Top skills + Top companies */}
      <div className="grid grid-cols-2 gap-6">
        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-3">Top Skills Required</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={topSkills} layout="vertical" margin={{ left: 8 }}>
              <XAxis type="number" tick={{ fontSize: 11 }} />
              <YAxis dataKey="skill" type="category" width={90} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="count" fill="#6366f1" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-3">Top Hiring Companies</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={topCompanies} layout="vertical" margin={{ left: 8 }}>
              <XAxis type="number" tick={{ fontSize: 11 }} />
              <YAxis dataKey="company" type="category" width={90} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="count" fill="#10b981" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}

export default function RoleDeepDive() {
  const { isDemo, mockData } = useDemo()

  const { data: metaRoles } = useQuery({
    queryKey: ['metaRoles'],
    queryFn: getMetaRoles,
    enabled: !isDemo,
  })

  const roles = isDemo ? MOCK_ROLES : (metaRoles || [])
  const [role, setRole] = useState(null)
  const selectedRole = role || roles[0] || null

  const { data: roleProfile, isLoading } = useQuery({
    queryKey: ['roleProfile', selectedRole],
    queryFn: () => getRoleProfile(selectedRole),
    enabled: !isDemo && !!selectedRole,
  })

  // For demo, fall back to 'Data Analyst' profile if selected role isn't in mock
  const demoProfile = isDemo
    ? (mockData.role[selectedRole] || mockData.role['Data Analyst'])
    : null

  return (
    <div>
      <div className="bg-white p-4 rounded shadow mb-6 flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold">Role Deep Dive</h2>
          <div className="text-sm text-gray-500">Full profile for any tracked role</div>
        </div>
        <select
          value={selectedRole || ''}
          onChange={(e) => setRole(e.target.value)}
          className="border px-3 py-2 rounded text-sm"
        >
          <option value="" disabled>Select role</option>
          {roles.map((r) => <option key={r} value={r}>{r}</option>)}
        </select>
      </div>

      {isDemo && demoProfile && <RoleUI profile={demoProfile} role={selectedRole} />}
      {!isDemo && isLoading && <div className="p-8 text-gray-400">Loading role profile...</div>}
      {!isDemo && roleProfile && <RoleUI profile={roleProfile} role={selectedRole} />}
      {!isDemo && !isLoading && !roleProfile && (
        <div className="p-8 text-gray-400">Select a role to see its profile.</div>
      )}
    </div>
  )
}