import { useState, useEffect } from 'react'

export default function CodeViewer({ files, selectedFile, onSelectFile }) {
  const fileList = files ? Object.keys(files).sort() : []
  const activeFile = selectedFile || fileList[0] || ''
  
  // Auto-select first file if none selected
  useEffect(() => {
    if (fileList.length > 0 && !selectedFile) {
      onSelectFile(fileList[0])
    }
  }, [fileList, selectedFile, onSelectFile])

  // Get file extension
  const getFileExt = (filename) => {
    const parts = filename.split('.')
    return parts.length > 1 ? parts[parts.length - 1] : ''
  }

  // Get File Icons
  const getFileIcon = (filename) => {
    const ext = getFileExt(filename)
    if (ext === 'html') {
      return (
        <span className="w-5 h-5 rounded bg-orange-600/20 text-orange-400 flex items-center justify-center font-bold text-[10px] border border-orange-500/20 font-mono shadow-sm shrink-0">
          &lt;/&gt;
        </span>
      )
    }
    if (ext === 'css') {
      return (
        <span className="w-5 h-5 rounded bg-sky-600/20 text-sky-400 flex items-center justify-center font-bold text-[10px] border border-sky-500/20 font-mono shadow-sm shrink-0">
          CSS
        </span>
      )
    }
    if (ext === 'js' || ext === 'jsx') {
      return (
        <span className="w-5 h-5 rounded bg-amber-500/20 text-amber-300 flex items-center justify-center font-bold text-[10px] border border-amber-500/20 font-mono shadow-sm shrink-0">
          JS
        </span>
      )
    }
    if (ext === 'md') {
      return (
        <span className="w-5 h-5 rounded bg-emerald-600/20 text-emerald-400 flex items-center justify-center font-bold text-[10px] border border-emerald-500/20 font-mono shadow-sm shrink-0">
          MD
        </span>
      )
    }
    return (
      <span className="w-5 h-5 rounded bg-slate-700/30 text-slate-400 flex items-center justify-center font-bold text-[10px] border border-slate-700/50 font-mono shadow-sm shrink-0">
        TXT
      </span>
    )
  }

  // Regex syntax highlighter
  const highlight = (code, filename) => {
    if (!code) return ''
    const ext = getFileExt(filename)
    
    // HTML Escape
    let escaped = code
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')

    if (ext === 'html') {
      // Tags
      escaped = escaped.replace(/(&lt;\/?[a-zA-Z0-9:-]+)/g, '<span class="text-pink-400 font-semibold">$1</span>')
      escaped = escaped.replace(/(&gt;)/g, '<span class="text-pink-400 font-semibold">$1</span>')
      // Attributes
      escaped = escaped.replace(/(\s[a-zA-Z0-9:-]+=)/g, '<span class="text-yellow-300">$1</span>')
      // Strings
      escaped = escaped.replace(/(&quot;.*?&quot;)/g, '<span class="text-emerald-400">$1</span>')
      escaped = escaped.replace(/(&apos;.*?&apos;)/g, '<span class="text-emerald-400">$1</span>')
    } else if (ext === 'css') {
      // Properties
      escaped = escaped.replace(/([a-zA-Z-]+:)/g, '<span class="text-sky-300">$1</span>')
      // Selector names or values
      escaped = escaped.replace(/(:[^;]+;)/g, (m) => m.replace(/(:)(.*)(;)/, '$1<span class="text-amber-300">$2</span>$3'))
      // Comments
      escaped = escaped.replace(/(\/\*.*?\*\/)/g, '<span class="text-slate-500 italic">$1</span>')
    } else if (ext === 'js' || ext === 'jsx' || ext === 'ts' || ext === 'json') {
      // Keywords
      escaped = escaped.replace(/\b(const|let|var|function|return|import|export|default|if|else|for|while|async|await|class|extends|new|from|true|false|null|undefined)\b/g, '<span class="text-purple-400 font-semibold">$1</span>')
      // Strings
      escaped = escaped.replace(/(&quot;.*?&quot;)/g, '<span class="text-emerald-400">$1</span>')
      escaped = escaped.replace(/(&apos;.*?&apos;)/g, '<span class="text-emerald-400">$1</span>')
      escaped = escaped.replace(/(`.*?`)/g, '<span class="text-emerald-400">$1</span>')
      // Comments
      escaped = escaped.replace(/(\/\/.*)/g, '<span class="text-slate-500 italic">$1</span>')
      // Numbers
      escaped = escaped.replace(/\b(\d+)\b/g, '<span class="text-amber-400">$1</span>')
    } else {
      // Markdown
      escaped = escaped.replace(/(^#+ .*)/gm, '<span class="text-purple-300 font-bold">$1</span>')
      escaped = escaped.replace(/(`.*?`)/g, '<span class="text-sky-300 bg-slate-900/60 px-1 rounded font-mono">$1</span>')
    }
    return escaped
  }

  const codeContent = files && activeFile ? files[activeFile] : ''
  const highlightedHtml = highlight(codeContent, activeFile)
  const lines = codeContent ? codeContent.split('\n') : []

  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4 h-full">
      {/* 1. Files Card */}
      <div className="md:col-span-1 glass-panel rounded-2xl border border-slate-800/80 p-4 flex flex-col bg-slate-950/40">
        <div className="flex items-center gap-2 pb-3 border-b border-slate-800/50 mb-3">
          <svg className="w-4.5 h-4.5 text-brand-purple" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
          </svg>
          <span className="text-xs font-bold text-slate-200 uppercase tracking-wider">Explorer</span>
        </div>

        <div className="flex-1 overflow-y-auto space-y-1 pr-1">
          {fileList.length === 0 ? (
            <p className="text-[11px] text-slate-500 italic text-center py-6">No files generated yet</p>
          ) : (
            fileList.map((filename) => {
              const isActive = activeFile === filename
              return (
                <button
                  key={filename}
                  onClick={() => onSelectFile(filename)}
                  className={`w-full flex items-center gap-3 px-3 py-2 rounded-xl text-left text-xs transition-all duration-300 border ${
                    isActive
                      ? 'bg-slate-900/80 text-white border-brand-purple/20 shadow-sm'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/40 border-transparent'
                  }`}
                >
                  {getFileIcon(filename)}
                  <span className="truncate flex-1 font-mono">{filename}</span>
                  {isActive && (
                    <span className="w-1.5 h-1.5 rounded-full bg-brand-purple shadow-glow-purple shrink-0" />
                  )}
                </button>
              )
            })
          )}
        </div>
      </div>

      {/* 2. Code Viewer Card */}
      <div className="md:col-span-3 glass-panel rounded-2xl border border-slate-800/80 overflow-hidden flex flex-col bg-[#0b0f19]/80 shadow-2xl">
        {/* Editor Top Bar */}
        <div className="flex items-center justify-between px-5 py-2.5 bg-slate-950/40 border-b border-slate-900/80">
          <div className="flex items-center gap-2">
            {/* Window controls */}
            <div className="flex gap-1.5 mr-2">
              <span className="w-2.5 h-2.5 rounded-full bg-rose-500/80" />
              <span className="w-2.5 h-2.5 rounded-full bg-amber-500/80" />
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500/80" />
            </div>
            {activeFile && (
              <span className="text-[11px] font-mono text-slate-400 flex items-center gap-2 bg-slate-900/50 px-2 py-0.5 rounded border border-slate-800/60">
                {getFileExt(activeFile).toUpperCase()}
                <span>•</span>
                {activeFile}
              </span>
            )}
          </div>

          {/* File selector dropdown (mobile friendly option or helper) */}
          <div className="relative">
            <select
              value={activeFile}
              onChange={(e) => onSelectFile(e.target.value)}
              className="bg-slate-900 border border-slate-800 rounded px-2.5 py-1 text-[11px] text-slate-300 focus:outline-none focus:ring-1 focus:ring-brand-purple/50 font-mono cursor-pointer"
            >
              {fileList.length === 0 ? (
                <option value="">No files</option>
              ) : (
                fileList.map((filename) => (
                  <option key={filename} value={filename}>
                    {filename}
                  </option>
                ))
              )}
            </select>
          </div>
        </div>

        {/* Scrollable code block */}
        <div className="flex-1 overflow-auto font-mono text-xs p-4 bg-slate-950/25 flex leading-relaxed">
          {lines.length === 0 ? (
            <div className="flex-1 flex items-center justify-center text-slate-500 italic py-20">
              No content to display. Start project builder.
            </div>
          ) : (
            <>
              {/* Line Numbers column */}
              <div className="text-right text-slate-600 select-none pr-4 border-r border-slate-900/80 text-[10px] w-8">
                {lines.map((_, i) => (
                  <div key={i}>{i + 1}</div>
                ))}
              </div>
              
              {/* Highlighted code column */}
              <pre 
                className="pl-4 flex-1 text-slate-300 overflow-x-auto whitespace-pre selection:bg-brand-purple/20 selection:text-white"
                dangerouslySetInnerHTML={{ __html: highlightedHtml }}
              />
            </>
          )}
        </div>
      </div>
    </div>
  )
}
