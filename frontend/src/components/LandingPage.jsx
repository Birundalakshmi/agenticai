export default function LandingPage({ onNavigate }) {
  const agents = [
    { name: 'Requirement Agent', desc: 'Translates user requests into structured technical specifications.', icon: '📋' },
    { name: 'Planning Agent', desc: 'Maps data models, routing tables, and UI styles.', icon: '🗺️' },
    { name: 'UI/UX Agent', desc: 'Designs layout structures, color styling variables, and page sections.', icon: '🎨' },
    { name: 'Code Generator Agent', desc: 'Writes functional React, HTML, CSS, and backend database code.', icon: '💻' },
    { name: 'Testing Agent', desc: 'Validates code syntax and runs visual UI quality checks.', icon: '🛡️' },
    { name: 'Documentation Agent', desc: 'Generates user deployment guides and readme summaries.', icon: '📝' }
  ]

  return (
    <div className="min-h-screen bg-[#050816] text-slate-100 flex flex-col font-sans overflow-x-hidden relative">
      {/* Background neon glows */}
      <div className="absolute top-[-10%] left-[-10%] w-[50vw] h-[50vw] rounded-full bg-brand-blue/5 blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[50vw] h-[50vw] rounded-full bg-brand-purple/5 blur-[120px] pointer-events-none" />

      {/* Navigation Header */}
      <header className="glass-panel border-b border-slate-800/80 sticky top-0 z-50 bg-[#050816]/75 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-6 py-4 flex justify-between items-center">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-brand-blue to-brand-purple flex items-center justify-center font-bold text-white shadow-glow-combined">
              A
            </div>
            <span className="font-extrabold text-base tracking-wider uppercase text-white">AI Project Builder</span>
          </div>

          <div className="flex items-center gap-4">
            <button
              onClick={() => onNavigate('login')}
              className="text-xs font-semibold text-slate-400 hover:text-white transition duration-300"
            >
              Sign In
            </button>
            <button
              onClick={() => onNavigate('register')}
              className="px-4 py-2 rounded-xl bg-gradient-to-r from-brand-blue to-brand-purple text-xs font-bold text-white hover:shadow-glow-combined hover:scale-[1.03] transition-all duration-300"
            >
              Register Now
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="flex-1 flex flex-col items-center justify-center text-center px-6 py-20 max-w-4xl mx-auto relative z-10">
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-slate-900 border border-slate-800 text-[10px] uppercase tracking-widest text-brand-blue font-bold mb-6 animate-pulse">
          <span className="w-1.5 h-1.5 rounded-full bg-brand-blue shadow-glow-blue" />
          Autonomous Multi-Agent Architecture
        </div>

        <h1 className="text-4xl md:text-6xl font-black tracking-tight leading-tight mb-6 bg-gradient-to-r from-white via-slate-200 to-slate-400 bg-clip-text text-transparent">
          Orchestrate Specialized Developer Agents In Real Time
        </h1>

        <p className="text-slate-400 text-sm md:text-base max-w-2xl leading-relaxed mb-10">
          Transform your specifications into full-stack web applications. Our agent orchestrator organizes requiremnts, UX layouts, code writing, and testing in seconds.
        </p>

        <div className="flex gap-4">
          <button
            onClick={() => onNavigate('register')}
            className="px-8 py-3.5 rounded-xl bg-gradient-to-r from-brand-blue to-brand-purple text-xs font-bold text-white uppercase tracking-wider hover:shadow-glow-combined hover:scale-[1.03] active:scale-[0.98] transition-all duration-300"
          >
            Start Building Free
          </button>
          <button
            onClick={() => onNavigate('login')}
            className="px-8 py-3.5 rounded-xl bg-slate-900 border border-slate-800 text-xs font-bold text-slate-300 uppercase tracking-wider hover:border-slate-700 hover:text-white transition duration-300"
          >
            Access Workspace
          </button>
        </div>
      </section>

      {/* Agents Feature Grid */}
      <section className="py-20 max-w-7xl mx-auto px-6 relative z-10">
        <div className="text-center mb-16">
          <h2 className="text-2xl md:text-3xl font-extrabold text-white mb-2">The Multi-Agent Team</h2>
          <p className="text-slate-500 text-xs md:text-sm">Six specialized nodes coordinating your design and build pipeline</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {agents.map((agent, i) => (
            <div
              key={i}
              className="glass-panel p-6 rounded-2xl border border-slate-800/80 bg-slate-950/20 hover:border-brand-blue/30 hover:shadow-glow-blue transition duration-300"
            >
              <span className="text-3xl block mb-4">{agent.icon}</span>
              <h3 className="text-sm font-bold text-slate-200 mb-2 font-mono uppercase tracking-wider">{agent.name}</h3>
              <p className="text-slate-500 text-xs leading-relaxed">{agent.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-900 bg-slate-950/80 py-8 text-center text-xs text-slate-600">
        &copy; {new Date().getFullYear()} AI Project Builder. Powered by LangGraph & Gemini. All rights reserved.
      </footer>
    </div>
  )
}
