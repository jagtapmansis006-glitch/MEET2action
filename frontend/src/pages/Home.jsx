import { useState } from "react"
import { supabase } from "../lib/supabaseClient"
import { apiFetch } from "../lib/api"

export default function Home({ session }) {
  const [result, setResult] = useState(null)

  async function callProtected() {
    setResult(await apiFetch("/me"))
  }

  async function callWithoutToken() {
    setResult(await apiFetch("/me", { auth: false }))
  }

  return (
    <div className="min-h-screen bg-slate-900 text-white p-8">
      <div className="max-w-2xl mx-auto space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-3xl font-bold">Meet2Action</h1>
          <button
            onClick={() => supabase.auth.signOut()}
            className="px-4 py-2 rounded bg-slate-700 hover:bg-slate-600"
          >
            Sign out
          </button>
        </div>

        <p className="text-slate-300">
          Logged in as <span className="font-mono text-green-400">{session.user.email}</span>
        </p>

        <div className="bg-slate-800 rounded-xl p-6 space-y-4">
          <h2 className="text-xl font-semibold">Auth test</h2>
          <div className="flex gap-3 flex-wrap">
            <button
              onClick={callProtected}
              className="px-4 py-2 rounded bg-indigo-600 hover:bg-indigo-500"
            >
              Call /me WITH token
            </button>
            <button
              onClick={callWithoutToken}
              className="px-4 py-2 rounded bg-red-600 hover:bg-red-500"
            >
              Call /me WITHOUT token
            </button>
          </div>

          {result && (
            <pre className="bg-slate-950 rounded p-4 text-sm overflow-x-auto">
{`HTTP ${result.status} ${result.ok ? "OK" : "ERROR"}\n${JSON.stringify(result.body, null, 2)}`}
            </pre>
          )}
        </div>
      </div>
    </div>
  )
}
