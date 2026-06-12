import { useState } from 'react'

const EXAMPLES = [
  'Build a restaurant website',
  'Create a portfolio website for a photographer',
  'Build an online bookstore with product listings',
  'Create a fitness gym landing page',
]

export default function RequestForm({ onSubmit, onUpdate, loading, disabled, currentProject }) {
  const [createPrompt, setCreatePrompt] = useState('')
  const [updatePrompt, setUpdatePrompt] = useState('')

  const handleCreateSubmit = (e) => {
    e.preventDefault()
    if (createPrompt.trim()) {
      onSubmit(createPrompt.trim())
      setCreatePrompt('')
    }
  }

  const handleUpdateSubmit = (e) => {
    e.preventDefault()
    if (updatePrompt.trim() && onUpdate) {
      onUpdate(updatePrompt.trim())
      setUpdatePrompt('')
    }
  }

  return (
    <div className="space-y-6">
      {/* 1. Create Project Card */}
      <div className="glass-panel rounded-2xl border border-slate-800/80 p-5 bg-slate-950/40">
        <div className="flex items-center gap-2 pb-3 border-b border-slate-800/50 mb-4">
          <div className="w-2.5 h-2.5 rounded-full bg-brand-blue shadow-glow-blue" />
          <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Create Project</h3>
        </div>

        <form onSubmit={handleCreateSubmit} className="space-y-4">
          <div>
            <textarea
              value={createPrompt}
              onChange={(e) => setCreatePrompt(e.target.value)}
              disabled={disabled}
              rows={4}
              maxLength={1000}
              placeholder="e.g., Build a restaurant website with menu, reservations, and contact page..."
              className="w-full bg-slate-900/70 border border-slate-800 rounded-xl px-4 py-3 text-xs text-white placeholder-slate-500 focus:outline-none focus:ring-1 focus:ring-brand-blue/50 focus:border-brand-blue/30 resize-none disabled:opacity-50"
            />
            {/* Character counter */}
            <div className="text-right text-[10px] text-slate-500 mt-1 font-mono">
              {createPrompt.length} / 1000 chars
            </div>
          </div>

          {/* Prompt examples */}
          <div className="flex flex-wrap gap-1.5">
            {EXAMPLES.map((ex) => (
              <button
                key={ex}
                type="button"
                disabled={disabled}
                onClick={() => setCreatePrompt(ex)}
                className="text-[10px] px-2.5 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-slate-400 hover:text-slate-200 hover:border-slate-700 hover:bg-slate-900/60 transition disabled:opacity-50"
              >
                {ex}
              </button>
            ))}
          </div>

          <button
            type="submit"
            disabled={loading || disabled || !createPrompt.trim()}
            className="w-full bg-gradient-to-r from-brand-blue via-brand-purple to-violet-600 text-white font-bold text-xs uppercase py-3 px-4 rounded-xl tracking-wider hover:shadow-glow-combined transition duration-300 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Orchestrator Working...
              </>
            ) : (
              'Generate Project'
            )}
          </button>
        </form>
      </div>

      {/* 2. Update Project Card */}
      <div className="glass-panel rounded-2xl border border-slate-800/80 p-5 bg-slate-950/40">
        <div className="flex items-center gap-2 pb-3 border-b border-slate-800/50 mb-4">
          <div className="w-2.5 h-2.5 rounded-full bg-brand-purple shadow-glow-purple" />
          <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Update Project</h3>
        </div>

        <form onSubmit={handleUpdateSubmit} className="space-y-4">
          <textarea
            value={updatePrompt}
            onChange={(e) => setUpdatePrompt(e.target.value)}
            disabled={disabled}
            rows={3}
            maxLength={1000}
            placeholder="Describe modifications (e.g., 'Add a dark mode button', 'Add pricing page')..."
            className="w-full bg-slate-900/70 border border-slate-800 rounded-xl px-4 py-3 text-xs text-white placeholder-slate-500 focus:outline-none focus:ring-1 focus:ring-brand-purple/50 focus:border-brand-purple/30 resize-none disabled:opacity-50"
          />

          <button
            type="submit"
            disabled={disabled || !updatePrompt.trim()}
            className="w-full bg-slate-900 border border-brand-purple/40 text-brand-purple hover:bg-brand-purple/10 hover:border-brand-purple/60 hover:text-white font-bold text-xs uppercase py-2.5 px-4 rounded-xl tracking-wider transition duration-300 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 shadow-glow-purple"
          >
            Update Project
          </button>
        </form>
      </div>
    </div>
  )
}
