import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { getMetaRoles, getMetaSkills, getRoleProfile } from '../api/client'
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts'

export default function RoleDeepDive() {
  const { data: metaRoles, isLoading: rolesLoading } = useQuery(['metaRoles'], getMetaRoles)
  const { data: metaSkills } = useQuery(['metaSkills'], getMetaSkills)

  const defaultRole = (metaRoles && metaRoles[0]) || null
  const [role, setRole] = useState(defaultRole)

  const { data: roleProfile, isLoading: profileLoading } = useQuery(['roleProfile', role], () => getRoleProfile(role), { enabled: !!role })

  const weekly = (roleProfile && roleProfile.weekly_counts) || []
  const topSkills = (roleProfile && roleProfile.top_skills) || []

  return (
    <div>
      <div className="bg-white p-4 rounded shadow mb-4 flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold">Role Deep Dive</h2>
          <div className="text-sm text-gray-500">Explore role trends and common skills</div>
        </div>

        <div className="flex items-center gap-3">
          <select
            value={role || ''}
            onChange={(e) => setRole(e.target.value)}
            className="border px-3 py-2 rounded"
          >
            <option value="" disabled>Select role</option>
            {(metaRoles || []).map((r) => (
              <option key={r} value={r}>{r}</option>
            ))}
          </select>

          <select className="border px-3 py-2 rounded">
            <option>Compare skill...</option>
            {(metaSkills || []).slice(0, 20).map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-6">
        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-2">Posting Trend (recent weeks)</h3>
          {profileLoading ? (
            <div>Loading trend...</div>
          ) : weekly.length ? (
            <div style={{ width: '100%', height: 300 }}>
              <ResponsiveContainer>
                <LineChart data={weekly}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="week" />
                  <YAxis />
                  <Tooltip />
                  <Line type="monotone" dataKey="count" stroke="#6366f1" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="text-sm text-gray-500">No trend data for this role yet.</div>
          )}
        </div>

        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-2">Top Skills for Role</h3>
          {topSkills.length ? (
            <ul className="list-disc pl-5 text-sm">
              {topSkills.map((s, i) => (
                <li key={i}>{s.skill} — {s.count}</li>
              ))}
            </ul>
          ) : (
            <div className="text-sm text-gray-500">No skill data available.</div>
          )}
        </div>
      </div>
    </div>
  )
}
