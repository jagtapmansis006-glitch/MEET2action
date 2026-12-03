import { supabase } from "./supabaseClient"

const API_URL = import.meta.env.VITE_API_URL

// Calls the FastAPI backend. Attaches the logged-in user token unless auth=false.
export async function apiFetch(path, { auth = true, ...options } = {}) {
  const headers = { ...(options.headers || {}) }

  if (auth) {
    const { data } = await supabase.auth.getSession()
    const token = data.session?.access_token
    if (token) headers.Authorization = `Bearer ${token}`
  }

  const res = await fetch(`${API_URL}${path}`, { ...options, headers })
  const body = await res.json().catch(() => null)
  return { ok: res.ok, status: res.status, body }
}