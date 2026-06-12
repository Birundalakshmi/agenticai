export default function Header({ projectTitle, status, activeVersion, onShowDocs, onShowHistory }) {
  return (
    <header className="glass-panel border-b border-slate-800/80 bg-slate-950/20 backdrop-blur-md sticky top-0 z-40 px-8 py-4">
      <div className="flex items-center justify-between">
        {/* Title and Subtitle */}
        <div>
          <h1 className="text-xl font-extrabold text-white tracking-tight flex items-center gap-3">
            {projectTitle || 'Autonomous Software Development'}
            {status && (
              <span className={`text-[10px] uppercase font-mono px-2 py-0.5 rounded-full border ${
                status === 'completed' 
                  ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                  : status === 'completed_with_warnings'
                  ? 'bg-amber-500/10 text-amber-400 border-amber-500/30'
                  : status === 'failed'
                  ? 'bg-red-500/10 text-red-400 border-red-500/30'
                  : 'bg-brand-blue/10 text-brand-blue border-brand-blue/30 animate-pulse'
              }`}>
                {status.replace(/_/g, ' ')}
              </span>
            )}
          </h1>
          <p className="text-xs text-slate-400 mt-1 flex items-center gap-1.5 font-medium">
            <span className="w-1.5 h-1.5 rounded-full bg-brand-blue" />
            Autonomous agentic orchestration layer generating full-stack codebases
          </p>
        </div>

        {/* Action Controls & Badges */}
        <div className="flex items-center gap-3.5">
          <button 
            onClick={onShowDocs}
            className="text-xs font-semibold px-4 py-2 rounded-lg bg-slate-900/60 border border-slate-800 text-slate-300 hover:text-white hover:border-slate-700 transition-all duration-300 hover:shadow-glow-blue"
          >
            Docs
          </button>
          <button
            onClick={onShowHistory}
            className="text-xs font-semibold px-4 py-2 rounded-lg bg-slate-900/60 border border-slate-800 text-slate-300 hover:text-white hover:border-slate-700 transition-all duration-300 hover:shadow-glow-purple"
          >
            History
          </button>
          <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-brand-purple/10 border border-brand-purple/30 text-brand-purple text-xs font-mono font-bold shadow-glow-purple">
            <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4" />
            </svg>
            {activeVersion || 'v1'}
          </div>
        </div>
      </div>
    </header>
  )
}
