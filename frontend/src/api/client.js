import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 10000,
  headers: {
    'Accept': 'application/json',
  },
})

export const getOverview = async () => {
  const r = await api.get('/api/overview')
  return r.data
}

export const getSkillsHeatmap = async ({ weeks = 8, top_n = 40 } = {}) => {
  const r = await api.get('/api/skills/heatmap', { params: { weeks, top_n } })
  return r.data
}

export const getRoleProfile = async (roleCategory) => {
  const r = await api.get(`/api/roles/${encodeURIComponent(roleCategory)}`)
  return r.data
}

export const getSkillCompare = async (skillA, skillB, weeks = 12) => {
  const r = await api.get('/api/skills/compare', { params: { skill_a: skillA, skill_b: skillB, weeks } })
  return r.data
}

export const getEmerging = async () => {
  const r = await api.get('/api/signals/emerging')
  return r.data
}

export const getMetaRoles = async () => {
  const r = await api.get('/api/meta/roles')
  return r.data
}

export const getMetaSkills = async () => {
  const r = await api.get('/api/meta/skills')
  return r.data
}

export const getLastUpdated = async () => {
  const r = await api.get('/api/meta/last-updated')
  return r.data
}

export default api
