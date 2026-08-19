/**
 * MeetMind API client
 *
 * All network calls go through this module.
 * The Vite dev proxy forwards /api → http://localhost:8000/api
 * so no base URL is needed here — works in both dev and prod.
 */

const API_BASE = '/api/meetings'

// ─── Error handling ────────────────────────────────────────────────────────

class APIError extends Error {
  constructor(message, statusCode) {
    super(message)
    this.name = 'APIError'
    this.statusCode = statusCode
  }
}

async function handleResponse(response) {
  if (response.ok) {
    // 204 No Content — nothing to parse
    if (response.status === 204) return null
    return response.json()
  }

  let detail = `HTTP ${response.status}`
  try {
    const body = await response.json()
    detail = body.detail || body.message || detail
  } catch {
    // Ignore JSON parse error on error body
  }
  throw new APIError(detail, response.status)
}

// ─── Meeting API ───────────────────────────────────────────────────────────

/**
 * Upload an audio file and process it through the full pipeline.
 *
 * @param {File} file - The audio File object from the input/drop event.
 * @param {(stage: string) => void} onStageUpdate - Called as processing stages complete.
 * @returns {Promise<object>} The processed meeting object.
 */
export async function uploadMeeting(file, onStageUpdate) {
  onStageUpdate?.('uploading')

  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(API_BASE + '/', {
    method: 'POST',
    body: formData,
  })

  onStageUpdate?.('processing')
  return handleResponse(response)
}

/**
 * Fetch the list of all meetings (newest first).
 *
 * @param {{ limit?: number, offset?: number }} options
 * @returns {Promise<Array>}
 */
export async function fetchMeetings({ limit = 50, offset = 0 } = {}) {
  const url = `${API_BASE}/?limit=${limit}&offset=${offset}`
  const response = await fetch(url)
  return handleResponse(response)
}

/**
 * Fetch a single meeting by ID.
 *
 * @param {number|string} id
 * @returns {Promise<object>}
 */
export async function fetchMeeting(id) {
  const response = await fetch(`${API_BASE}/${id}`)
  return handleResponse(response)
}

/**
 * Delete a meeting by ID.
 *
 * @param {number|string} id
 * @returns {Promise<null>}
 */
export async function deleteMeeting(id) {
  const response = await fetch(`${API_BASE}/${id}`, { method: 'DELETE' })
  return handleResponse(response)
}

export { APIError }
