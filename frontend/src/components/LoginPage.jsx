import { useState } from 'react'

export default function LoginPage({ onLogin, onNavigate }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    setError('')

    if (!username.trim() || !password.trim()) {
      setError('Please fill in all fields.')
      return
    }

    // Lookup user in localStorage
    const savedUserStr = localStorage.getItem(`auth_user_${username.trim().lower() || username.trim()}`)
    if (!savedUserStr) {
      setError('User not found. Please register.')
      return
    }

    const savedUser = JSON.parse(savedUserStr)
    if (savedUser.password !== password) {
      setError('Invalid password. Please try again.')
      return
    }

    // Success
    onLogin({ username: savedUser.username, email: savedUser.email })
  }

  return (
    <div className="min-h-screen bg-[#050816] text-slate-100 flex items-center justify-center font-sans px-4 relative">
      {/* Background neon glows */}
      <div className="absolute top-[-10%] left-[-10%] w-[50vw] h-[50vw] rounded-full bg-brand-blue/5 blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[50vw] h-[50vw] rounded-full bg-brand-purple/5 blur-[120px] pointer-events-none" />

      {/* Main glass card container */}
      <div className="glass-panel max-w-md w-full rounded-3xl border border-slate-800/80 p-8 bg-slate-950/40 relative z-10 shadow-2xl">
        
        {/* Header */}
        <div className="flex flex-col items-center mb-8">
          <button onClick={() => onNavigate('landing')} className="flex items-center gap-2 mb-4 hover:scale-[1.02] transition">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-brand-blue to-brand-purple flex items-center justify-center font-bold text-white shadow-glow-combined">
              A
            </div>
            <span className="font-extrabold text-sm tracking-wider uppercase text-white font-mono">AI Project Builder</span>
          </button>
          <h2 className="text-xl font-bold text-white">Welcome Back</h2>
          <p className="text-slate-500 text-xs mt-1">Access your orchestrator workspace</p>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-rose-500/10 border border-rose-500/20 rounded-xl text-rose-400 text-xs">
            {error}
          </div>
        )}

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-1 font-mono">Username</label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Enter your username"
              className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-xs text-white placeholder-slate-600 focus:outline-none focus:ring-1 focus:ring-brand-blue/50 focus:border-brand-blue/30"
            />
          </div>

          <div>
            <label className="block text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-1 font-mono">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-xs text-white placeholder-slate-600 focus:outline-none focus:ring-1 focus:ring-brand-blue/50 focus:border-brand-blue/30"
            />
          </div>

          <button
            type="submit"
            className="w-full bg-gradient-to-r from-brand-blue to-brand-purple text-white font-bold text-xs uppercase py-3.5 px-4 rounded-xl tracking-wider hover:shadow-glow-combined hover:scale-[1.01] active:scale-[0.99] transition duration-300 flex items-center justify-center gap-2 mt-6"
          >
            Sign In
          </button>
        </form>

        {/* Footer Navigation */}
        <div className="mt-6 text-center text-xs space-y-2">
          <p className="text-slate-500">
            Don't have an account?{' '}
            <button
              onClick={() => onNavigate('register')}
              className="text-brand-blue font-semibold hover:underline bg-transparent border-none p-0"
            >
              Register now
            </button>
          </p>
          <button
            onClick={() => onNavigate('landing')}
            className="text-slate-500 hover:text-slate-300 transition"
          >
            Back to Home
          </button>
        </div>

      </div>
    </div>
  )
}
