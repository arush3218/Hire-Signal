import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { getSkillCompare, getMetaSkills } from '../api/client'
import { useDemo } from '../App'
import {
  ResponsiveContainer, LineChart, Line,
  BarChart, Bar, XAxis, YAxis, Tooltip,
  CartesianGrid, Legend
} from 'recharts'

const MOCK_SKILLS = ['Python', 'SQL', 'AWS', 'dbt', 'Spark', 'Airflow',
  'Tableau', 'Power BI', 'React', 'Docker', 'Snowflake',
  'BigQuery', 'Figma', 'LangChain', 'n8n', 'FastAPI',
  'Pandas', 'TypeScript', 'PostgreSQL', 'Kubernetes']

function VerdictCard({ a, b, mockData }) {
  const aData = mockData.compare[a]
  const bData = mockData.compare[b]
  if (!aData || !bData) return null

  const aLast = aData.weekly[aData.weekly.length - 1]?.count ?? 0
  const bLast = bData.weekly[bData.weekly.length - 1]?.count ?? 0
  const winner = aLast >= bLast ? a : b
  const diff = Math.abs(aLast - bLast)
  const pct = bLast > 0 ? ((diff / Math.min(aLast, bLast)) * 100).toFixed(0) : '—'

  return (
    <div className="bg-indigo-50 border border-indigo-100 rounded-md p-4 mb-6">
      <p className="text-sm text-indigo-700">
        <span className="font-semibold">{winner}</span> is mentioned{' '}
        <span className="font-semibold">{pct}% more</span> than{' '}
        {winner === a ? b : a} this week.{' '}
        {aData.avg_salary > bData.avg_salary
          ? <><span className="font-semibold">{a}</span> commands a higher salary premium at ${(aData.avg_salary / 1000).toFixed(0)}k vs ${(bData.avg_salary / 1000).toFixed(0)}k.</>
          : <><span className="font-semibold">{b}</span> commands a higher salary premium at ${(bData.avg_salary / 1000).toFixed(0)}k vs ${(aData.avg_salary / 1000).toFixed(0)}k.</>
        }
      </p>
    </div>
  )
}

function CompareUI({ a, b, lineData, salaryData, rolesA, rolesB, isDemo, mockData }) {
  return (
    <div className="space-y-6">
      {isDemo && <VerdictCard a={a} b={b} mockData={mockData} />}

      {/* Trend line */}
      <div className="bg-white p-4 rounded shadow">
        <h3 className="font-semibold mb-3">Weekly Posting Volume</h3>
        <ResponsiveContainer width="100%" height={320}>
          <LineChart data={lineData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
            <XAxis dataKey="week" tick={{ fontSize: 11 }} />
            <YAxis tick={{ fontSize: 11 }} />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="a_count" name={a}
              stroke="#6366f1" strokeWidth={2} dot={false} activeDot={{ r: 4 }} />
            <Line type="monotone" dataKey="b_count" name={b}
              stroke="#10b981" strokeWidth={2} dot={false} activeDot={{ r: 4 }} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="grid grid-cols-2 gap-6">
        {/* Salary comparison */}
        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-3">Avg Salary Comparison</h3>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={salaryData}>
              <XAxis dataKey="skill" tick={{ fontSize: 12 }} />
              <YAxis tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} tick={{ fontSize: 11 }} />
              <Tooltip formatter={(v) => `$${v.toLocaleString()}`} />
              <Bar dataKey="salary" fill="#6366f1" radius={[4, 4, 0, 0]}
                label={{ position: 'top', formatter: (v) => `$${(v / 1000).toFixed(0)}k`, fontSize: 11 }} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Top roles side by side */}
        <div className="bg-white p-4 rounded shadow">
          <h3 className="font-semibold mb-3">Top Roles This Skill Appears In</h3>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <div className="text-xs font-semibold text-indigo-600 mb-2">{a}</div>
              {rolesA.map((r, i) => (
                <div key={i} className="flex justify-between text-sm py-0.5 border-b border-slate-50">
                  <span className="text-gray-600 truncate pr-2">{r.role}</span>
                  <span className="text-gray-400 text-xs">{r.count}</span>
                </div>
              ))}
            </div>
            <div>
              <div className="text-xs font-semibold text-emerald-600 mb-2">{b}</div>
              {rolesB.map((r, i) => (
                <div key={i} className="flex justify-between text-sm py-0.5 border-b border-slate-50">
                  <span className="text-gray-600 truncate pr-2">{r.role}</span>
                  <span className="text-gray-400 text-xs">{r.count}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default function SkillCompare() {
  const { isDemo, mockData } = useDemo()

  const { data: metaSkills } = useQuery({
    queryKey: ['metaSkills'],
    queryFn: getMetaSkills,
    enabled: !isDemo,
  })

  const skills = isDemo ? MOCK_SKILLS : (metaSkills || [])

  // Demo defaults to Python vs dbt (the most interesting comparison in mock data)
  const [a, setA] = useState('Python')
  const [b, setB] = useState('dbt')

  const { data: apiData, isLoading } = useQuery({
    queryKey: ['skillCompare', a, b],
    queryFn: () => getSkillCompare(a, b, 12),
    enabled: !isDemo && !!a && !!b,
  })

  // Build merged line data
  let lineData = []
  let salaryData = []
  let rolesA = []
  let rolesB = []

  if (isDemo) {
    const aData = mockData.compare[a] || mockData.compare['Python']
    const bData = mockData.compare[b] || mockData.compare['dbt']

    lineData = aData.weekly.map((w, i) => ({
      week: w.week,
      a_count: w.count,
      b_count: bData.weekly[i]?.count ?? 0,
    }))
    salaryData = [
      { skill: a, salary: aData.avg_salary },
      { skill: b, salary: bData.avg_salary },
    ]
    rolesA = aData.top_roles
    rolesB = bData.top_roles
  } else if (apiData?.weeks) {
    lineData = apiData.weeks
    salaryData = [
      { skill: a, salary: apiData.a_avg_salary ?? 0 },
      { skill: b, salary: apiData.b_avg_salary ?? 0 },
    ]
    rolesA = apiData.a_top_roles ?? []
    rolesB = apiData.b_top_roles ?? []
  }

  return (
    <div>
      <div className="bg-white p-4 rounded shadow mb-6 flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold">Skill vs Skill</h2>
          <div className="text-sm text-gray-500">Compare two skills head to head</div>
        </div>
        <div className="flex items-center gap-2">
          <select
            value={a}
            onChange={(e) => setA(e.target.value)}
            className="border px-3 py-2 rounded text-sm"
          >
            {skills.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
          <button
            onClick={() => { setA(b); setB(a) }}
            className="px-3 py-1.5 bg-slate-100 hover:bg-slate-200 rounded text-sm transition-colors"
          >
            ⇄ Swap
          </button>
          <select
            value={b}
            onChange={(e) => setB(e.target.value)}
            className="border px-3 py-2 rounded text-sm"
          >
            {skills.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
      </div>

      {isDemo && (
        <CompareUI
          a={a} b={b}
          lineData={lineData} salaryData={salaryData}
          rolesA={rolesA} rolesB={rolesB}
          isDemo={isDemo} mockData={mockData}
        />
      )}
      {!isDemo && isLoading && <div className="p-8 text-gray-400">Loading comparison...</div>}
      {!isDemo && !isLoading && lineData.length > 0 && (
        <CompareUI
          a={a} b={b}
          lineData={lineData} salaryData={salaryData}
          rolesA={rolesA} rolesB={rolesB}
          isDemo={false} mockData={null}
        />
      )}
    </div>
  )
}