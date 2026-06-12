const PIPELINE_AGENTS = [
  { id: 'requirement', name: 'Requirement Agent', desc: 'Analyzes user specifications' },
  { id: 'planning', name: 'Planning Agent', desc: 'Maps workflow and design architecture' },
  { id: 'ui_ux', name: 'UI/UX Agent', desc: 'Designs layout style guide and theme specs' },
  { id: 'developer', name: 'Code Generation Agent', desc: 'Generates full-stack source code files' },
  { id: 'tester', name: 'Testing Agent', desc: 'Validates elements and runs syntax checks' },
  { id: 'documentation', name: 'Documentation Agent', desc: 'Compiles technical README and deployment guides' },
]

function getAgentStatus(agentId, currentAgent, status, fixAttempts) {
  const isFailed = status === 'failed'
  const isComplete = status === 'completed' || status === 'completed_with_warnings'

  // Map backend agent key to our pipeline steps
  // Backend agent names: 'requirement', 'ui_designer', 'developer', 'tester', 'fix', 'write_docs', 'finalize'
  const backendOrder = ['starting', 'requirement', 'ui_designer', 'developer', 'tester', 'fix', 'write_docs', 'finalize']
  const currentIdx = backendOrder.indexOf(currentAgent)

  if (isComplete) return { state: 'Completed', colorClass: 'bg-emerald-500 shadow-glow-green border-emerald-400' }
  if (isFailed && currentIdx !== -1) {
    // If the pipeline failed at this specific step, show as failed
    const failedMap = {
      requirement: 'requirement',
      ui_designer: 'ui_ux',
      developer: 'developer',
      tester: 'tester',
      fix: 'tester',
      write_docs: 'documentation',
    }
    if (failedMap[currentAgent] === agentId) {
      return { state: 'Failed', colorClass: 'bg-rose-500 shadow-rose-500/50 border-rose-400' }
    }
  }

  // Active mapping logic
  if (agentId === 'requirement') {
    if (currentAgent === 'starting' || currentAgent === 'requirement') {
      return { state: 'In Progress', colorClass: 'bg-brand-blue animate-pulse dot-glow-active border-brand-blue/60', active: true }
    }
    return { state: 'Completed', colorClass: 'bg-emerald-500 border-emerald-400' }
  }

  if (agentId === 'planning') {
    if (currentIdx > backendOrder.indexOf('requirement')) {
      return { state: 'Completed', colorClass: 'bg-emerald-500 border-emerald-400' }
    }
    if (currentAgent === 'requirement') {
      return { state: 'Pending', colorClass: 'bg-slate-700 border-slate-600' }
    }
    return { state: 'Pending', colorClass: 'bg-slate-700 border-slate-600' }
  }

  if (agentId === 'ui_ux') {
    if (currentAgent === 'ui_designer') {
      return { state: 'In Progress', colorClass: 'bg-brand-blue animate-pulse dot-glow-active border-brand-blue/60', active: true }
    }
    if (currentIdx > backendOrder.indexOf('ui_designer')) {
      return { state: 'Completed', colorClass: 'bg-emerald-500 border-emerald-400' }
    }
    return { state: 'Pending', colorClass: 'bg-slate-700 border-slate-600' }
  }

  if (agentId === 'developer') {
    if (currentAgent === 'developer') {
      return { state: 'In Progress', colorClass: 'bg-brand-blue animate-pulse dot-glow-active border-brand-blue/60', active: true }
    }
    if (currentIdx > backendOrder.indexOf('developer')) {
      return { state: 'Completed', colorClass: 'bg-emerald-500 border-emerald-400' }
    }
    return { state: 'Pending', colorClass: 'bg-slate-700 border-slate-600' }
  }

  if (agentId === 'tester') {
    if (currentAgent === 'tester' || currentAgent === 'fix') {
      const label = currentAgent === 'fix' ? `Repairing (Attempt ${fixAttempts})` : 'In Progress'
      return { state: label, colorClass: 'bg-brand-purple animate-pulse dot-glow-active border-brand-purple/60', active: true }
    }
    if (currentIdx > backendOrder.indexOf('fix')) {
      return { state: 'Completed', colorClass: 'bg-emerald-500 border-emerald-400' }
    }
    return { state: 'Pending', colorClass: 'bg-slate-700 border-slate-600' }
  }

  if (agentId === 'documentation') {
    if (currentAgent === 'write_docs' || currentAgent === 'finalize') {
      return { state: 'In Progress', colorClass: 'bg-brand-blue animate-pulse dot-glow-active border-brand-blue/60', active: true }
    }
    return { state: 'Pending', colorClass: 'bg-slate-700 border-slate-600' }
  }

  return { state: 'Pending', colorClass: 'bg-slate-700 border-slate-600' }
}

export default function AgentPipeline({ currentAgent, status, fixAttempts }) {
  return (
    <div className="glass-panel rounded-2xl border border-slate-800/80 p-5 bg-slate-950/40">
      {/* Header */}
      <div className="flex items-center gap-2 pb-3 border-b border-slate-800/50 mb-4">
        <div className="w-2.5 h-2.5 rounded-full bg-brand-blue shadow-glow-blue dot-glow-active" />
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Agent Progress</h3>
      </div>

      {/* Agents List */}
      <div className="space-y-4">
        {PIPELINE_AGENTS.map((agent) => {
          const { state, colorClass, active } = getAgentStatus(agent.id, currentAgent, status, fixAttempts)

          return (
            <div
              key={agent.id}
              className={`flex items-start gap-4 p-3 rounded-xl border transition-all duration-300 ${
                active
                  ? 'bg-gradient-to-r from-slate-900/50 to-brand-blue/5 border-brand-blue/20'
                  : 'bg-transparent border-transparent'
              }`}
            >
              {/* Status Dot */}
              <div className="pt-1 shrink-0">
                <span className={`block w-3 h-3 rounded-full border-2 ${colorClass}`} />
              </div>

              {/* Info Column */}
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between gap-2">
                  <h4 className={`text-xs font-bold ${active ? 'text-white' : 'text-slate-300'}`}>
                    {agent.name}
                  </h4>
                  <span className={`text-[9px] font-mono font-bold uppercase tracking-wider ${
                    state === 'Completed'
                      ? 'text-emerald-400'
                      : state === 'Failed'
                      ? 'text-rose-400'
                      : state.includes('In Progress') || state.includes('Repairing')
                      ? 'text-brand-blue'
                      : 'text-slate-500'
                  }`}>
                    {state}
                  </span>
                </div>
                <p className="text-[10px] text-slate-500 truncate mt-0.5">{agent.desc}</p>
              </div>

              {/* Loading Spinner for Active Agent */}
              {active && (
                <span className="w-3.5 h-3.5 border-2 border-brand-blue/20 border-t-brand-blue rounded-full animate-spin shrink-0 mt-0.5" />
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
