import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { getSkillsHeatmap } from '../api/client'
import { useDemo } from '../App'

function colorFor(value, max) {
  if (!value) return '#f8fafc'
  const t = Math.min(1, value / Math.max(1, max))
  const r = Math.round(239 - 120 * t)
  const g = Math.round(246 - 140 * t)
  const b = Math.round(255 - 80 * t)
  return `rgb(${r},${g},${b})`
}

// Normalise API shape { weeks, skills: [{ skill, counts }] }
// and mock shape     { weeks, skills[], matrix[][] }
// into a unified: { weeks, rows: [{ skill, counts[] }] }
function normalise(data) {
  if (!data) return { weeks: [], rows: [] }

  // Mock shape — matrix is skills × weeks 2D array
  if (data.matrix) {
    return {
      weeks: data.weeks,
      rows: data.skills.map((skill, i) => ({ skill, counts: data.matrix[i] })),
    }
  }

  // API shape — already has counts per skill
  return {
    weeks: data.weeks || [],
    rows: (data.skills || []).map(s => ({ skill: s.skill, counts: s.counts || [] })),
  }
}

function HeatmapUI({ data }) {
  const { weeks, rows } = normalise(data)
  const max = rows.reduce((m, s) => Math.max(m, ...s.counts), 0)

  return (
    <div>
      <div className="bg-white p-4 rounded shadow mb-4">
        <h2 className="text-xl font-semibold">Skills Heatmap</h2>
        <div className="text-sm text-gray-500">
          Top {rows.length} skills over the last {weeks.length} weeks
        </div>
      </div>

      <div className="overflow-auto bg-white rounded shadow p-4">
        {/* Legend */}
        <div className="mb-3 flex items-center gap-4">
          <div className="text-sm text-gray-600">Demand:</div>
          {[0, 0.25, 0.5, 0.75, 1].map((t, i) => (
            <div key={i} className="flex items-center gap-1">
              <div
                className="w-6 h-4 rounded-sm border border-slate-100"
                style={{ background: colorFor(t * max, max) }}
              />
              <div className="text-xs text-gray-400">
                {i === 0 ? 'Low' : i === 4 ? 'High' : ''}
              </div>
            </div>
          ))}
        </div>

        {/* Header row */}
        <div className="grid gap-1" style={{ gridTemplateColumns: '160px 1fr' }}>
          <div className="text-xs font-medium text-gray-400 uppercase tracking-wide">Skill</div>
          <div className="flex">
            {weeks.map((w, i) => (
              <div key={i} className="flex-1 text-center text-xs text-gray-400 truncate px-0.5">
                {w}
              </div>
            ))}
          </div>

          {/* Skill rows */}
          {rows.map((s, idx) => (
            <React.Fragment key={idx}>
              <div className="text-sm py-0.5 pr-2 flex items-center truncate" title={s.skill}>
                {s.skill}
              </div>
              <div className="flex gap-px">
                {s.counts.map((c, j) => (
                  <div
                    key={j}
                    title={`${s.skill} — ${weeks[j]}: ${c} postings`}
                    style={{ background: colorFor(c, max) }}
                    className="flex-1 h-6 rounded-sm cursor-default transition-opacity hover:opacity-75"
                  />
                ))}
              </div>
            </React.Fragment>
          ))}
        </div>
      </div>
    </div>
  )
}

export default function SkillsHeatmap() {
  const { isDemo, mockData } = useDemo()

  const { data, isLoading, error } = useQuery({
    queryKey: ['skillsHeatmap'],
    queryFn: () => getSkillsHeatmap({ weeks: 8, top_n: 30 }),
    enabled: !isDemo,
  })

  if (isDemo) return <HeatmapUI data={mockData.skills_heatmap} />
  if (isLoading) return <div className="p-8 text-gray-400">Loading skills heatmap...</div>
  if (error) return <div className="p-8 text-red-400">Error loading skills heatmap</div>

  return <HeatmapUI data={data} />
}