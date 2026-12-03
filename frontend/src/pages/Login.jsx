import { useState } from "react"
import { supabase } from "../lib/supabaseClient"

export default function Login() {
  const [mode, setMode] = useState("signin") // signin | signup
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [error, setError] = useState("")
  const [info, setInfo] = useState("")
  const [loading, setLoading] = useState(false)

  async function handleSubmit() {
    setError("")
    setInfo("")
    setLoading(true)

    const { data, error } =
      mode === "signin"
        ? await supabase.auth.signInWithPassword({ email, password })
        : await supabase.auth.signUp({ email, password })

    setLoading(false)

    if (error) {
      setError(error.message)
    } else if (mode === "signup" && !data.session) {
      setInfo("Account created. Check your email to confirm, then sign in.")
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-900 text-white">
      <div className="w-full max-w-sm bg-slate-800 rounded-xl p-8 space-y-4">
        <h1 className="text-3xl font-bold text-center">Meet2Action</h1>
        <p className="text-slate-400 text-center text-sm">
          {mode === "signin" ? "Sign in to your account" : "Create a new account"}
        </p>

        <input
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="w-full px-3 py-2 rounded bg-slate-700 outline-none focus:ring-2 focus:ring-indigo-500"
        />
        <input
          type="password"
          placeholder="Password (min 6 characters)"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="w-full px-3 py-2 rounded bg-slate-700 outline-none focus:ring-2 focus:ring-indigo-500"
        />

        {error && <p className="text-red-400 text-sm">{error}</p>}
        {info && <p className="text-green-400 text-sm">{info}</p>}

        <button
          onClick={handleSubmit}
          disabled={loading || !email || !password}
          className="w-full py-2 rounded bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 font-semibold"
        >
          {loading ? "Please wait..." : mode === "signin" ? "Sign in" : "Sign up"}
        </button>

        <button
          onClick={() => {
            setMode(mode === "signin" ? "signup" : "signin")
            setError("")
            setInfo("")
          }}
          className="w-full text-sm text-slate-400 hover:text-white"
        >
          {mode === "signin" ? "No account? Sign up" : "Already have an account? Sign in"}
        </button>
      </div>
    </div>
  )
}