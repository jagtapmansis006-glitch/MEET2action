import { supabase } from "../lib/supabaseClient"
import Upload from "./Upload"

export default function Home({ session }) {
  return (
    <div className="min-h-screen bg-slate-900 text-white p-8">
      <div className="max-w-3xl mx-auto space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-3xl font-bold">Meet2Action</h1>
          <div className="flex items-center gap-4">
            <span className="text-sm text-slate-400">{session.user.email}</span>
            <button
              onClick={() => supabase.auth.signOut()}
              className="px-4 py-2 rounded bg-slate-700 hover:bg-slate-600"
            >
              Sign out
            </button>
          </div>
        </div>

        <Upload />
      </div>
    </div>
  )
}