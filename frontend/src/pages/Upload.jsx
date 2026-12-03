import { useState } from "react"
import { apiFetch } from "../lib/api"

const inputCls =
  "w-full px-3 py-2 rounded bg-slate-700 outline-none focus:ring-2 focus:ring-indigo-500 text-sm"

function errorText(body, status) {
  const d = body?.detail
  if (!d) return `Request failed (HTTP ${status})`
  return typeof d === "string" ? d : JSON.stringify(d)
}

export default function Upload({ onSaved }) {
  const [file, setFile] = useState(null)
  const [title, setTitle] = useState("")
  const [loading, setLoading] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState("")
  const [result, setResult] = useState(null)
  const [tasks, setTasks] = useState([])

  async function handleExtract() {
    if (!file) return
    setError("")
    setResult(null)
    setTasks([])
    setLoading(true)

    const form = new FormData()
    form.append("file", file)
    form.append("title", title)

    const res = await apiFetch("/transcripts/extract", { method: "POST", body: form })
    setLoading(false)

    if (!res.ok) {
      setError(errorText(res.body, res.status))
      return
    }

    setResult(res.body)
    setTasks(
      res.body.extraction.tasks.map((t) => ({
        title: t.title || "",
        description: t.description || "",
        owner: t.owner || "",
        deadline: t.deadline || "",
        priority: t.priority || "medium",
        note: t.clarification_note || "",
        flagged: t.needs_clarification,
      }))
    )
  }

  function updateTask(i, patch) {
    setTasks((prev) => prev.map((t, idx) => (idx === i ? { ...t, ...patch } : t)))
  }

  function removeTask(i) {
    setTasks((prev) => prev.filter((_, idx) => idx !== i))
  }

  async function handleConfirm() {
    setError("")
    setSaving(true)

    const payload = {
      title: result.title,
      transcript_text: result.transcript_text,
      summary: result.extraction.summary,
      tasks: tasks.map((t) => ({
        title: t.title.trim(),
        description: t.description.trim() || null,
        owner: t.owner.trim() || null,
        deadline: t.deadline || null,
        priority: t.priority,
        needs_clarification: !t.owner.trim(),
      })),
    }

    const res = await apiFetch("/meetings/confirm", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    })
    setSaving(false)

    if (!res.ok) {
      setError(errorText(res.body, res.status))
      return
    }

    setResult(null)
    setTasks([])
    setFile(null)
    setTitle("")
    onSaved()
  }

  const unassigned = tasks.filter((t) => !t.owner.trim()).length
  const canSave = tasks.length > 0 && tasks.every((t) => t.title.trim()) && !saving

  return (
    <div className="space-y-6">
      <div className="bg-slate-800 rounded-xl p-6 space-y-4">
        <h2 className="text-xl font-semibold">Upload a meeting transcript</h2>

        <input
          type="text"
          placeholder="Meeting title (optional)"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          className={inputCls}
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
      </div>

      {error && <p className="text-red-400 text-sm whitespace-pre-wrap">{error}</p>}

      {result && (
        <div className="space-y-4">
          <div className="bg-slate-800 rounded-xl p-6">
            <h3 className="text-lg font-semibold mb-2">Summary</h3>
            <p className="text-slate-300 text-sm">{result.extraction.summary}</p>
          </div>

          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold">Review action items ({tasks.length})</h3>
            {unassigned > 0 && (
              <span className="text-xs text-yellow-400">{unassigned} without an owner</span>
            )}
          </div>

          {tasks.map((t, i) => (
            <div
              key={i}
              className={`rounded-xl p-5 space-y-3 bg-slate-800 border ${
                t.flagged ? "border-yellow-500" : "border-transparent"
              }`}
            >
              <div className="flex gap-3">
                <input
                  value={t.title}
                  onChange={(e) => updateTask(i, { title: e.target.value })}
                  placeholder="Task title"
                  className={inputCls + " font-semibold"}
                />
                <button
                  onClick={() => removeTask(i)}
                  className="px-3 rounded bg-slate-700 hover:bg-red-600 text-sm"
                  title="Remove this task"
                >
                  Remove
                </button>
              </div>

              <input
                value={t.description}
                onChange={(e) => updateTask(i, { description: e.target.value })}
                placeholder="Description (optional)"
                className={inputCls}
              />

              <div className="grid grid-cols-3 gap-3">
                <input
                  value={t.owner}
                  onChange={(e) => updateTask(i, { owner: e.target.value })}
                  placeholder="Owner (unassigned)"
                  className={inputCls}
                />
                <input
                  type="date"
                  value={t.deadline}
                  onChange={(e) => updateTask(i, { deadline: e.target.value })}
                  className={inputCls}
                />
                <select
                  value={t.priority}
                  onChange={(e) => updateTask(i, { priority: e.target.value })}
                  className={inputCls}
                >
                  <option value="low">low</option>
                  <option value="medium">medium</option>
                  <option value="high">high</option>
                </select>
              </div>

              {t.flagged && t.note && (
                <p className="text-xs text-yellow-400">AI note: {t.note}</p>
              )}
            </div>
          ))}

          <button
            onClick={handleConfirm}
            disabled={!canSave}
            className="px-6 py-3 rounded bg-green-600 hover:bg-green-500 disabled:opacity-50 font-semibold"
          >
            {saving ? "Saving..." : `Confirm and save ${tasks.length} task(s)`}
          </button>
        </div>
      )}
    </div>
  )
}