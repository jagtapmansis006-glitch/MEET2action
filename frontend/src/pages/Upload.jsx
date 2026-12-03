import { useState } from "react"
import { apiFetch } from "../lib/api"

const priorityStyle = {
  high: "bg-red-600",
  medium: "bg-yellow-600",
  low: "bg-slate-600",
}

export default function Upload() {
  const [file, setFile] = useState(null)
  const [title, setTitle] = useState("")
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const [result, setResult] = useState(null)

  async function handleExtract() {
    if (!file) return
    setError("")
    setResult(null)
    setLoading(true)

    const form = new FormData()
    form.append("file", file)
    form.append("title", title)

    const res = await apiFetch("/transcripts/extract", { method: "POST", body: form })
    setLoading(false)

    if (res.ok) {
      setResult(res.body)
    } else {
      setError(res.body?.detail || `Request failed (HTTP ${res.status})`)
    }
  }

  const tasks = result?.extraction?.tasks || []

  return (
    <div className="space-y-6">
      <div className="bg-slate-800 rounded-xl p-6 space-y-4">
        <h2 className="text-xl font-semibold">Upload a meeting transcript</h2>

        <input
          type="text"
          placeholder="Meeting title (optional)"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          className="w-full px-3 py-2 rounded bg-slate-700 outline-none focus:ring-2 focus:ring-indigo-500"
        />

        <input
          type="file"
          accept=".txt,.pdf"
          onChange={(e) => setFile(e.target.files[0] || null)}
          className="block w-full text-sm text-slate-300 file:mr-4 file:py-2 file:px-4 file:rounded file:border-0 file:bg-indigo-600 file:text-white hover:file:bg-indigo-500"
        />

        <button
          onClick={handleExtract}
          disabled={!file || loading}
          className="px-5 py-2 rounded bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 font-semibold"
        >
          {loading ? "Analyzing with AI..." : "Extract tasks"}
        </button>

        {error && <p className="text-red-400 text-sm whitespace-pre-wrap">{error}</p>}
      </div>

      {result && (
        <div className="space-y-4">
          <div className="bg-slate-800 rounded-xl p-6">
            <h3 className="text-lg font-semibold mb-2">Summary</h3>
            <p className="text-slate-300">{result.extraction.summary}</p>
          </div>

          <h3 className="text-lg font-semibold">Action items ({tasks.length})</h3>

          {tasks.map((t, i) => (
            <div
              key={i}
              className={`rounded-xl p-5 space-y-2 bg-slate-800 border ${
                t.needs_clarification ? "border-yellow-500" : "border-transparent"
              }`}
            >
              <div className="flex items-start justify-between gap-3">
                <p className="font-semibold">{t.title}</p>
                <span className={`text-xs px-2 py-1 rounded ${priorityStyle[t.priority] || "bg-slate-600"}`}>
                  {t.priority}
                </span>
              </div>
              {t.description && <p className="text-sm text-slate-400">{t.description}</p>}
              <div className="flex gap-4 text-sm flex-wrap">
                <span className={t.owner ? "text-green-400" : "text-yellow-400"}>
                  Owner: {t.owner || "Unassigned"}
                </span>
                <span className={t.deadline ? "text-green-400" : "text-yellow-400"}>
                  Deadline: {t.deadline || "None"}
                </span>
              </div>
              {t.needs_clarification && (
                <p className="text-xs text-yellow-400">Needs clarification: {t.clarification_note}</p>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}