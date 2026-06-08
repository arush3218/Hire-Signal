import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { getSkillsHeatmap } from '../api/client'

function colorFor(value, max) {
  if (!value) return '#f8fafc'
  const t = Math.min(1, value / Math.max(1, max))
  // color ramp from light blue to indigo
  const r = Math.round(239 - 120 * t)
  const g = Math.round(246 - 140 * t)
  const b = Math.round(255 - 80 * t)
  return `rgb(${r},${g},${b})`
}

export default function SkillsHeatmap() {
  const { data, isLoading, error } = useQuery(['skillsHeatmap'], () => getSkillsHeatmap({ weeks: 8, top_n: 30 }))

  if (isLoading) return <div>Loading skills heatmap...</div>
  if (error) return <div>Error loading skills heatmap</div>

  // Expected shape: { weeks: ["2026-05-11",...], skills: [{ skill: 'python', counts: [10,12,9,...] }, ...] }
  const weeks = (data && data.weeks) || []
  const skills = (data && data.skills) || []

  const max = skills.reduce((m, s) => Math.max(m, ...(s.counts || [])), 0)

  return (
    <div>
      <div className="bg-white p-4 rounded shadow mb-4">
        <h2 className="text-xl font-semibold">Skills Heatmap</h2>
        <div className="text-sm text-gray-500">Top {skills.length} skills over the last {weeks.length} weeks</div>
      </div>

      <div className="overflow-auto bg-white rounded shadow p-4">
        <div className="mb-3 flex items-center gap-4">
          <div className="text-sm text-gray-600">Legend:</div>
          <div className="flex items-center gap-1">
            <div className="w-6 h-4" style={{ background: colorFor(0, max), border: '1px solid #e6e6e6' }} />
            <div className="text-xs text-gray-500">low</div>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-6 h-4" style={{ background: colorFor(max * 0.5, max) }} />
            <div className="text-xs text-gray-500">medium</div>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-6 h-4" style={{ background: colorFor(max, max) }} />
            <div className="text-xs text-gray-500">high</div>
          </div>
        </div>

        <div className="grid grid-cols-[200px_1fr] gap-2">
          <div className="text-sm font-medium">Skill</div>
          <div className="text-sm font-medium flex">{weeks.map((w, i) => <div key={i} className="flex-1 text-center text-xs text-gray-500">{w}</div>)}</div>

          {skills.map((s, idx) => (
            <>
              <div key={`label-${idx}`} className="text-sm py-1">{s.skill}</div>
              <div key={`row-${idx}`} className="flex">
                {(s.counts || []).map((c, j) => (
                  <div
                    key={`cell-${idx}-${j}`}
                    title={`${s.skill} — ${weeks[j]}: ${c}`}
                    style={{ background: colorFor(c, max) }}
                    className="flex-1 h-6 border border-white"
                  />
                ))}
              </div>
            </>
          ))}
        </div>
      </div>
    </div>
  )
}
