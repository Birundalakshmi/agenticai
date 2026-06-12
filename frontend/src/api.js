const API_BASE = '/api'

async function apiFetch(url, options = {}) {
  try {
    return await fetch(url, options)
  } catch {
    throw new Error(
      'Cannot reach the backend API. Start it with: cd backend && uvicorn app.main:app --reload --port 8000'
    )
  }
}

export async function generateProject(request, parentId = null) {
  const res = await apiFetch(`${API_BASE}/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ request, parent_id: parentId }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || 'Failed to start generation')
  }
  return res.json()
}

export async function getProject(id) {
  const res = await fetch(`${API_BASE}/projects/${id}`)
  if (!res.ok) throw new Error('Project not found')
  return res.json()
}

export async function listProjects() {
  const res = await fetch(`${API_BASE}/projects`)
  if (!res.ok) throw new Error('Failed to fetch projects')
  return res.json()
}

export async function getProjectFiles(id) {
  const res = await fetch(`${API_BASE}/projects/${id}/files`)
  if (!res.ok) throw new Error('Files not found')
  return res.json()
}

export function getDownloadUrl(id) {
  return `${API_BASE}/projects/${id}/download`
}

export async function startPreview(id) {
  const res = await fetch(`${API_BASE}/projects/${id}/preview`, { method: 'POST' })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || 'Failed to start preview')
  }
  return res.json()
}

export function connectWebSocket(projectId, onMessage) {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const ws = new WebSocket(`${protocol}//${window.location.host}${API_BASE}/ws/${projectId}`)
  ws.onmessage = (event) => {
    try {
      onMessage(JSON.parse(event.data))
    } catch {
      /* ignore */
    }
  }
  return ws
}

export async function sendChatMessage(message, projectId = null) {
  const res = await apiFetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, project_id: projectId }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || 'Failed to send chat message')
  }
  return res.json()
}
