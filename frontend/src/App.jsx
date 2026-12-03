import { useEffect, useState } from "react"

const API_URL = import.meta.env.VITE_API_URL

export default function App() {
  const [status, setStatus] = useState("checking...")
  const [ok, setOk] = useState(null)

  useEffect(() => {
    fetch(`${API_URL}/health`)
      .then((res) => res.json())
      .then((data) => {
        setStatus(`Backend: ${data.status.toUpperCase()}`)
        setOk(true)
      })
      .catch(() => {
        setStatus("Backend: unreachable")
        setOk(false)
      })
  }, [])

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-slate-900 text-white gap-4">
      <h1 className="text-4xl font-bold">Meet2Action</h1>
      <p className="text-slate-400">AI meeting-to-execution automation</p>
      <span
        className={`px-4 py-2 rounded-lg font-mono ${
          ok === null ? "bg-slate-700" : ok ? "bg-green-600" : "bg-red-600"
        }`}
      >
        {status}
      </span>
    </div>
  )
}
