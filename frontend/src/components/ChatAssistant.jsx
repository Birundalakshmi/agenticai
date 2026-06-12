import { useState, useRef, useEffect } from 'react'

export default function ChatAssistant({ messages, onSendMessage, loading, onApplyUpdate }) {
  const [input, setInput] = useState('')
  const messagesEndRef = useRef(null)

  const handleSubmit = (e) => {
    e.preventDefault()
    if (input.trim()) {
      onSendMessage(input.trim())
      setInput('')
    }
  }

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  return (
    <div className="glass-panel rounded-2xl border border-slate-800/80 flex flex-col h-[280px] bg-slate-950/40 overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-3 border-b border-slate-800/50 bg-slate-950/30">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-brand-purple shadow-glow-purple dot-glow-active" />
          <span className="text-xs font-bold text-slate-200 uppercase tracking-wider">AI Chat Orchestrator</span>
        </div>
        <span className="text-[10px] text-slate-500 font-mono">Agent status: Active</span>
      </div>

      {/* Message Area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3.5 custom-scrollbar">
        {messages.map((msg, i) => {
          const isUser = msg.sender === 'user'
          return (
            <div key={i} className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-[80%] rounded-2xl px-4 py-2 text-xs border ${
                isUser 
                  ? 'bg-brand-purple/20 text-white border-brand-purple/35 rounded-tr-none shadow-glow-purple'
                  : 'bg-slate-900/80 text-slate-300 border-slate-800/80 rounded-tl-none'
              }`}>
                {!isUser && (
                  <div className="font-bold text-[10px] text-brand-blue uppercase tracking-wider mb-1 font-mono">
                    {msg.sender.replace(/_/g, ' ')}
                  </div>
                )}
                <p className="leading-relaxed">{msg.text}</p>
                {msg.isUpdateRequest && onApplyUpdate && (
                  <div className="mt-3 pt-3 border-t border-slate-800/40 flex flex-col gap-2">
                    <div className="text-[10px] text-slate-400 font-medium italic">
                      This message contains project updates.
                    </div>
                    <button
                      type="button"
                      onClick={() => onApplyUpdate(msg.suggestedUpdatePrompt || msg.text)}
                      className="flex items-center justify-center gap-1.5 py-1.5 px-3 rounded-lg bg-gradient-to-r from-brand-purple to-violet-600 hover:from-brand-purple/90 hover:to-violet-600/90 text-white font-bold text-[10px] uppercase tracking-wider transition duration-300 hover:shadow-glow-purple"
                    >
                      <svg className="w-3.5 h-3.5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 1121.21 7.89H18v3z" />
                      </svg>
                      Apply Update
                    </button>
                  </div>
                )}
                {msg.time && (
                  <span className="text-[9px] text-slate-500 font-mono block text-right mt-1.5">{msg.time}</span>
                )}
              </div>
            </div>
          )
        })}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-slate-900/80 text-slate-400 border border-slate-800/80 rounded-2xl rounded-tl-none px-4 py-2.5 flex items-center gap-1.5 shadow-md">
              <span className="w-1.5 h-1.5 rounded-full bg-brand-blue animate-bounce" style={{ animationDelay: '0ms' }} />
              <span className="w-1.5 h-1.5 rounded-full bg-brand-purple animate-bounce" style={{ animationDelay: '150ms' }} />
              <span className="w-1.5 h-1.5 rounded-full bg-brand-blue animate-bounce" style={{ animationDelay: '300ms' }} />
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Form */}
      <form onSubmit={handleSubmit} className="p-3 border-t border-slate-800/60 bg-slate-950/30 flex gap-2">
        <input
          type="text"
          value={input}
          disabled={loading}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask AI Orchestrator to optimize, explain, or edit the files..."
          className="flex-1 bg-slate-900/70 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:ring-1 focus:ring-brand-blue/50 focus:border-brand-blue/30 disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="px-4 py-2.5 rounded-xl bg-gradient-to-r from-brand-blue to-brand-purple text-white hover:shadow-glow-combined transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed shrink-0 flex items-center justify-center"
        >
          <svg className="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M14 5l7 7m0 0l-7 7m7-7H3" />
          </svg>
        </button>
      </form>
    </div>
  )
}
