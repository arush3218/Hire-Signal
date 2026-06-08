import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { getSkillCompare, getMetaSkills } from '../api/client'
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts'

export default function SkillCompare() {
  const [a, setA] = useState('python')
  const [b, setB] = useState('javascript')
  const { data: metaSkills } = useQuery(['metaSkills'], getMetaSkills)

  const { data, isLoading, refetch } = useQuery(['skillCompare', a, b], () => getSkillCompare(a, b, 12), { enabled: !!a && !!b })

  const onSwap = () => { const t = a; setA(b); setB(t); refetch() }

  const series = (data && data.weeks) ? data.weeks : []

  return (
    <div>
      <div className="bg-white p-4 rounded shadow mb-4 flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold">Skill Compare</h2>
          <div className="text-sm text-gray-500">Compare two skills' posting trends</div>
        </div>
        <div className="flex items-center gap-2">
          <select value={a} onChange={e=>setA(e.target.value)} className="border px-3 py-2 rounded">
            {(metaSkills||[]).map(s=> <option key={s} value={s}>{s}</option>)}
          </select>
          <button onClick={onSwap} className="px-3 py-2 bg-gray-100 rounded">Swap</button>
          <select value={b} onChange={e=>setB(e.target.value)} className="border px-3 py-2 rounded">
            {(metaSkills||[]).map(s=> <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
      </div>

      <div className="bg-white p-4 rounded shadow">
        {isLoading ? <div>Loading comparison...</div> : (
          <div style={{ width: '100%', height: 360 }}>
            <ResponsiveContainer>
              <LineChart data={series}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="week" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="a_count" name={a} stroke="#6366f1" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="b_count" name={b} stroke="#10b981" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>
    </div>
  )
}
