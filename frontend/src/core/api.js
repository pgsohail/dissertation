// Base URL for all JSON calls; override in .env with VITE_API_BASE if Flask runs elsewhere.
const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:5000/api"

const DEFAULT_TIMEOUT_MS = 20000

export async function apiFetch(path, { token, method, body, timeoutMs = DEFAULT_TIMEOUT_MS } = {}) {
  const controller = new AbortController()
  const timer = window.setTimeout(() => controller.abort(), timeoutMs)
  let res
  try {
    res = await fetch(`${API_BASE}${path}`, {
      method: method || (body ? "POST" : "GET"),
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
      signal: controller.signal,
    })
  } catch (e) {
    if (e?.name === "AbortError") {
      const err = new Error(`Request timed out after ${timeoutMs / 1000}s (is the API running on ${API_BASE}? )`)
      err.status = 0
      throw err
    }
    throw e
  } finally {
    window.clearTimeout(timer)
  }
  const text = await res.text()
  let data
  try {
    data = text ? JSON.parse(text) : null
  } catch {
    data = { raw: text }
  }
  if (!res.ok) {
    const msg = data?.error || `HTTP ${res.status}`
    const err = new Error(msg)
    err.status = res.status
    throw err
  }
  return data
}

