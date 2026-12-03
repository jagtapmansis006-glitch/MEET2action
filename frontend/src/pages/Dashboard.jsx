import { useEffect, useState } from "react"
import { apiFetch } from "../lib/api"

const priorityStyle = { high: "bg-red-600", medium: "bg-yellow-600", low: "bg-slate-600" }
const FILTERS = ["all", "todo", "in_progress", "done", "overdue"]

function today() {
  return new Date().toLocaleDateString("en-CA") // YYYY-MM-DD in local time
}

function isOverdue(t) {
  return t.deadline && t.status !== "done" && t.deadline < today()
}

export default function Dashboard() {
  const [tasks, setTasks] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [filter, setFilter] = useState("all")

  async function load() {
    setLoading(true)
    const res = await apiFetch("/tasks")
    setLoading(false)
    if (res.ok) {
      setTasks(res.body)
      setError("")
    } else {
      setError(res.body?.detail || `Could not load tasks (HTTP ${res.status})`)
    }
  }

  useEffect(() => {
    load()
  }, [])

  async function changeStatus(id, status) {
    const old = tasks
    setTasks((prev) => prev.map((t) => (t.id === id ? { ...t, status } : t)))
    const res = await apiFetch(`/tasks/${id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status }),
    })
    if (!res.ok) {
      setTasks(old)
      setError(res.body?.detail || "Could not update the task")
    }
  }

  async function remove(id) {
    if (!window.confirm("Delete this task?")) return
    const res = await apiFetch(`/tasks/${id}`, { method: "DELETE" })
    if (res.ok) setTasks((prev) => prev.filter((t) => t.id !== id))
    else setError(res.body?.detail || "Could not delete the task")
  }

  const overdueCount = tasks.filter(isOverdue).length
  const doneCount = tasks.filter((t) => t.status === "done").length

  const visible = tasks.filter((t) => {
    if (filter === "all") return true
    if (filter === "overdue") return isOverdue(t)
    return t.status === filter
  })

  return (
    <div className="space-y-5">
      <div className="grid grid-cols-3 gap-3">
        <div className="bg-slate-800 rounded-xl p-4">
          <p className="text-2xl font-bold">{tasks.length}</p>
          <p className="text-xs text-slate-400">Total tasks</p>
        </div>
        <div className="bg-slate-800 rounded-xl p-4">
          <p className="text-2xl font-bold text-green-400">{doneCount}</p>
          <p className="text-xs text-slate-400">Completed</p>
        </div>
        <div className="bg-slate-800 rounded-xl p-4">
          <p className="text-2xl font-bold text-red-400">{overdueCount}</p>
          <p className="text-xs text-slate-400">Overdue</p>
        </div>
      </div>

      <div className="flex gap-2 flex-wrap">
        {FILTERS.map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-3 py-1 rounded text-sm ${
              filter === f ? "bg-indigo-600" : "bg-slate-700 hover:bg-slate-600"
            }`}
          >
            {f.replace("_", " ")}
          </button>
        ))}
        <button onClick={load} className="px-3 py-1 rounded text-sm bg-slate-700 hover:bg-slate-600 ml-auto">
          Refresh
        </button>
      </div>

      {error && <p className="text-red-400 text-sm">{error}</p>}
      {loading && <p className="text-slate-400 text-sm">Loading...</p>}
      {!loading && visible.length === 0 && (
        <p className="text-slate-400 text-sm">No tasks here yet.</p>
      )}

      {visible.map((t) => (
        <div
          key={t.id}
          className={`bg-slate-800 rounded-xl p-5 space-y-2 border ${
            isOverdue(t) ? "border-red-500" : "border-transparent"
          }`}
        >
          <div className="flex items-start justify-between gap-3">
            <p className={`font-semibold ${t.status === "done" ? "line-through text-slate-500" : ""}`}>
              {t.title}
            </p>
            <span className={`text-xs px-2 py-1 rounded ${priorityStyle[t.priority] || "bg-slate-600"}`}>
              {t.priority}
            </span>
          </div>

          {t.description && <p className="text-sm text-slate-400">{t.description}</p>}

          <div className="flex gap-4 text-sm flex-wrap items-center">
            <span className={t.owner ? "text-green-400" : "text-yellow-400"}>
              Owner: {t.owner || "Unassigned"}
            </span>
            <span className={isOverdue(t) ? "text-red-400 font-semibold" : "text-slate-300"}>
              Deadline: {t.deadline || "None"}
              {isOverdue(t) && " (OVERDUE)"}
            </span>
            {t.meetings?.title && <span className="text-slate-500">From: {t.meetings.title}</span>}
          </div>

          <div className="flex gap-3 items-center pt-1">
            <select
              value={t.status}
              onChange={(e) => changeStatus(t.id, e.target.value)}
              className="px-2 py-1 rounded bg-slate-700 text-sm"
            >
              <option value="todo">To do</option>
              <option value="in_progress">In progress</option>
              <option value="done">Done</option>
            </select>
            <button onClick={() => remove(t.id)} className="text-xs text-slate-400 hover:text-red-400">
              Delete
            </button>
          </div>
        </div>
      ))}
    </div>
  )
}