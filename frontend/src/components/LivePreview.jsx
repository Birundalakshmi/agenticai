import { useState, useRef } from 'react'

export default function LivePreview({ previewUrl, loading, error, isComplete, onStart }) {
  const [device, setDevice] = useState('desktop') // 'desktop' | 'tablet' | 'mobile'
  const iframeRef = useRef(null)

  const handleRefresh = () => {
    if (iframeRef.current) {
      iframeRef.current.src = iframeRef.current.src
    }
  }

  // Width classes based on device selection
  const deviceWidths = {
    desktop: 'w-full h-[580px]',
    tablet: 'w-[768px] h-[580px] border-[12px] border-slate-900 rounded-3xl shadow-glow-combined',
    mobile: 'w-[375px] h-[580px] border-[12px] border-slate-900 rounded-[32px] shadow-glow-combined',
  }

  return (
    <div className="glass-panel rounded-2xl border border-slate-800/80 p-5 overflow-hidden flex flex-col h-full bg-slate-950/40">
      {/* Panel Header */}
      <div className="flex items-center justify-between pb-4 border-b border-slate-800/50 mb-4 flex-wrap gap-2">
        <div className="flex items-center gap-2">
          <div className="w-2.5 h-2.5 rounded-full bg-brand-blue shadow-glow-blue" />
          <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Live Preview</h3>
        </div>

        {isComplete && previewUrl && (
          <div className="flex items-center gap-4">
            {/* Device Toggles */}
            <div className="flex items-center gap-1 bg-slate-900/80 p-1 rounded-lg border border-slate-800">
              <button
                onClick={() => setDevice('desktop')}
                title="Desktop View"
                className={`p-1.5 rounded transition-all duration-300 ${
                  device === 'desktop' ? 'bg-brand-purple text-white' : 'text-slate-500 hover:text-slate-300'
                }`}
              >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                </svg>
              </button>
              <button
                onClick={() => setDevice('tablet')}
                title="Tablet View"
                className={`p-1.5 rounded transition-all duration-300 ${
                  device === 'tablet' ? 'bg-brand-purple text-white' : 'text-slate-500 hover:text-slate-300'
                }`}
              >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 18h.01M7 21h10a2 2 0 002-2V5a2 2 0 00-2-2H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                </svg>
              </button>
              <button
                onClick={() => setDevice('mobile')}
                title="Mobile View"
                className={`p-1.5 rounded transition-all duration-300 ${
                  device === 'mobile' ? 'bg-brand-purple text-white' : 'text-slate-500 hover:text-slate-300'
                }`}
              >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 18h.01M8 21h8a2 2 0 002-2V5a2 2 0 00-2-2H8a2 2 0 00-2 2v14a2 2 0 002 2z" />
                </svg>
              </button>
            </div>

            {/* Action Buttons */}
            <div className="flex items-center gap-1.5">
              <button
                onClick={handleRefresh}
                title="Refresh Frame"
                className="p-2 rounded-lg bg-slate-900/60 border border-slate-800 text-slate-400 hover:text-white hover:border-slate-700 transition"
              >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 1121.21 7.89H18v3z" />
                </svg>
              </button>
              <a
                href={previewUrl}
                target="_blank"
                rel="noopener noreferrer"
                title="Open in new tab"
                className="p-2 rounded-lg bg-slate-900/60 border border-slate-800 text-brand-blue hover:text-white hover:bg-brand-blue/10 hover:border-brand-blue/30 transition shadow-glow-blue"
              >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                </svg>
              </a>
            </div>
          </div>
        )}
      </div>

      {/* Frame Container */}
      <div className="flex-1 flex justify-center items-center bg-slate-950/60 rounded-xl border border-slate-900/80 p-2 overflow-auto">
        {!isComplete ? (
          <div className="text-center py-20 px-6">
            <div className="text-5xl mb-4 animate-bounce">⚡</div>
            <h4 className="text-slate-300 font-semibold mb-2">Build Pipeline In Progress</h4>
            <p className="text-slate-500 text-xs max-w-sm mx-auto">
              The live site preview container is preparing. Once the developer and designer agents finish coding, you can view it here.
            </p>
          </div>
        ) : loading ? (
          <div className="flex flex-col items-center justify-center py-20 text-slate-400">
            <div className="w-12 h-12 border-4 border-brand-purple/20 border-t-brand-purple rounded-full animate-spin mb-4" />
            <h4 className="text-slate-300 font-semibold mb-1">Booting Dev Server...</h4>
            <p className="text-slate-500 text-xs">Installing dependencies and compiling assets</p>
          </div>
        ) : !previewUrl ? (
          <div className="text-center py-20 px-6">
            <div className="text-5xl mb-4">🖥️</div>
            <h4 className="text-slate-300 font-semibold mb-2">Vite Server Suspended</h4>
            <p className="text-slate-500 text-xs max-w-sm mx-auto mb-6">
              Launch a live development server to view the fully rendered code.
            </p>
            {error && (
              <div className="mb-4 text-xs text-red-400 bg-red-950/30 border border-red-900/50 p-3 rounded-lg max-w-sm mx-auto">
                {error}
              </div>
            )}
            <button
              onClick={onStart}
              className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-brand-blue to-brand-purple text-white font-semibold text-xs tracking-wider uppercase hover:shadow-glow-combined transition duration-300"
            >
              Start Preview Server
            </button>
          </div>
        ) : (
          <div className={`transition-all duration-300 flex justify-center items-center overflow-hidden`}>
            <iframe
              ref={iframeRef}
              title="Autonomous Preview"
              src={previewUrl}
              className={`${deviceWidths[device]} border-0 bg-white shadow-2xl transition-all duration-500`}
              sandbox="allow-scripts allow-same-origin allow-forms allow-popups"
            />
          </div>
        )}
      </div>
    </div>
  )
}
