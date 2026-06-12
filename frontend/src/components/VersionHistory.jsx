export default function VersionHistory({ versions, activeVersionId, onSelectVersion, variant = 'compact' }) {
  // Sort versions: oldest is v1, newest is vN
  const displayedVersions = [...versions].reverse();

  // Helper to parse JSON safely
  const parseReqDoc = (reqDoc) => {
    if (!reqDoc) return {};
    if (typeof reqDoc === 'object') return reqDoc;
    try {
      return JSON.parse(reqDoc);
    } catch {
      return {};
    }
  };

  const getStatusStyle = (status) => {
    switch (status) {
      case 'completed':
      case 'completed_with_warnings':
        return 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20';
      case 'failed':
        return 'bg-rose-500/10 text-rose-400 border-rose-500/20';
      case 'running':
      case 'queued':
        return 'bg-brand-blue/10 text-brand-blue border-brand-blue/20 animate-pulse';
      default:
        return 'bg-slate-800 text-slate-400 border-slate-700';
    }
  };

  // 1. Compact View (Timeline under Builder tab)
  if (variant === 'compact') {
    return (
      <div className="glass-panel rounded-2xl border border-slate-800/80 p-5 bg-slate-950/40 flex flex-col h-[280px]">
        {/* Header */}
        <div className="flex items-center gap-2 pb-3 border-b border-slate-800/50 mb-4">
          <svg className="w-4.5 h-4.5 text-brand-blue" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <span className="text-xs font-bold text-slate-200 uppercase tracking-wider font-mono">Version Timeline</span>
        </div>

        {/* Timeline scroll container */}
        <div className="flex-1 flex flex-col justify-center overflow-x-auto custom-scrollbar px-4">
          {displayedVersions.length === 0 ? (
            <p className="text-xs text-slate-500 italic text-center py-6">No versions recorded yet. Generate your first project!</p>
          ) : (
            <div className="relative flex items-center min-w-max py-8">
              {/* Horizontal line */}
              <div className="absolute left-6 right-6 top-[54px] h-[2px] bg-slate-800/80 z-0" />
              
              {displayedVersions.map((ver, idx) => {
                const versionNum = `v${idx + 1}`
                const isActive = ver.id === activeVersionId
                const reqDoc = parseReqDoc(ver.requirement_doc)
                
                return (
                  <div key={ver.id} className="relative flex flex-col items-center px-6 z-10">
                    {/* Dot Button */}
                    <button
                      onClick={() => onSelectVersion(ver.id)}
                      className={`w-9 h-9 rounded-full flex items-center justify-center text-xs font-mono font-bold transition-all duration-300 relative border ${
                        isActive
                          ? 'bg-brand-purple text-white border-brand-purple shadow-glow-purple scale-110'
                          : 'bg-slate-900 text-slate-400 border-slate-800 hover:border-slate-700 hover:text-slate-200'
                      }`}
                    >
                      {versionNum}
                    </button>

                    {isActive && (
                      <div className="absolute top-10 w-2 h-2 rounded-full bg-brand-purple shadow-glow-purple mt-1 animate-ping" />
                    )}

                    {/* Meta labels */}
                    <div className="mt-4 text-center max-w-[120px]">
                      <p className={`text-[10px] font-semibold truncate ${isActive ? 'text-white' : 'text-slate-400'}`}>
                        {reqDoc.title || 'Untitled Project'}
                      </p>
                      <p className="text-[8px] text-slate-500 mt-0.5 truncate font-mono uppercase">
                        {ver.status.replace(/_/g, ' ')}
                      </p>
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </div>
      </div>
    );
  }

  // 2. Full Page View (Dedicated tab dashboard)
  const activeVersionIndex = displayedVersions.findIndex(v => v.id === activeVersionId);
  const activeVersionNum = activeVersionIndex !== -1 ? `v${activeVersionIndex + 1}` : 'N/A';
  const latestBuild = displayedVersions[displayedVersions.length - 1];

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h2 className="text-xl font-bold text-white font-mono uppercase tracking-wider">Version History Control</h2>
        <p className="text-slate-500 text-xs mt-1">Review deployment builds, audit prompt histories, and roll back environments.</p>
      </div>

      {/* Overview stats cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="glass-panel p-5 rounded-2xl border border-slate-800/80 bg-slate-950/20 flex flex-col justify-between">
          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider font-mono">Total Builds</span>
          <span className="text-3xl font-black text-brand-blue mt-2 font-mono">{versions.length}</span>
          <p className="text-[10px] text-slate-500 mt-2">Iterative project builds logged in the SQLite registry.</p>
        </div>
        <div className="glass-panel p-5 rounded-2xl border border-slate-800/80 bg-slate-950/20 flex flex-col justify-between">
          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider font-mono">Active Workspace Build</span>
          <span className="text-3xl font-black text-brand-purple mt-2 font-mono">{activeVersionNum}</span>
          <p className="text-[10px] text-slate-500 mt-2">Currently loaded workspace. You can switch this at any time below.</p>
        </div>
        <div className="glass-panel p-5 rounded-2xl border border-slate-800/80 bg-slate-950/20 flex flex-col justify-between">
          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider font-mono">Environment Status</span>
          <div className="flex items-center gap-2 mt-2">
            <div className={`w-2.5 h-2.5 rounded-full ${latestBuild?.status === 'completed' ? 'bg-emerald-500 dot-glow-active' : 'bg-brand-purple animate-pulse'}`} />
            <span className="text-sm font-bold text-white font-mono uppercase tracking-wider">
              {latestBuild ? latestBuild.status.replace(/_/g, ' ') : 'Offline'}
            </span>
          </div>
          <p className="text-[10px] text-slate-500 mt-2">Deployment hosting container server is online and active.</p>
        </div>
      </div>

      {/* Main vertical versions log */}
      <div className="glass-panel rounded-2xl border border-slate-800/80 bg-slate-950/40 p-6">
        <div className="flex items-center gap-2 pb-4 border-b border-slate-800/50 mb-6">
          <svg className="w-5 h-5 text-brand-blue" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
          </svg>
          <h3 className="text-sm font-bold text-white uppercase tracking-wider font-mono">Changelog Audit Logs</h3>
        </div>

        <div className="space-y-4">
          {displayedVersions.length === 0 ? (
            <div className="text-center py-16 text-slate-500 italic text-xs">
              No deployments found. Start creating your project to see the changelogs!
            </div>
          ) : (
            displayedVersions.map((ver, idx) => {
              const versionIndex = displayedVersions.length - 1 - idx;
              const versionTag = `v${versionIndex + 1}`;
              const isActive = ver.id === activeVersionId;
              const reqDoc = parseReqDoc(ver.requirement_doc);
              const dateStr = ver.created_at ? new Date(ver.created_at).toLocaleString() : 'N/A';

              return (
                <div
                  key={ver.id}
                  className={`p-5 rounded-2xl border transition duration-300 flex flex-col md:flex-row justify-between items-start md:items-center gap-4 ${
                    isActive
                      ? 'bg-slate-900/40 border-brand-purple/40 shadow-glow-purple'
                      : 'bg-slate-950/20 border-slate-800/80 hover:border-slate-700'
                  }`}
                >
                  {/* Left: Version Tag & Details */}
                  <div className="flex items-start gap-4">
                    <div className={`w-12 h-12 rounded-xl border flex items-center justify-center font-mono font-bold text-sm shrink-0 ${
                      isActive
                        ? 'bg-gradient-to-tr from-brand-blue to-brand-purple text-white border-transparent shadow-glow-combined'
                        : 'bg-slate-950 text-slate-400 border-slate-800'
                    }`}>
                      {versionTag}
                    </div>

                    <div className="space-y-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <h4 className="text-sm font-bold text-white">{reqDoc.title || 'Untitled Build'}</h4>
                        <span className={`text-[9px] uppercase font-mono px-2 py-0.5 rounded border ${getStatusStyle(ver.status)}`}>
                          {ver.status}
                        </span>
                        {isActive && (
                          <span className="text-[9px] font-bold text-brand-purple font-mono bg-brand-purple/10 px-2 py-0.5 rounded border border-brand-purple/20">
                            ACTIVE WORKSPACE
                          </span>
                        )}
                      </div>
                      <p className="text-slate-400 text-xs max-w-xl leading-relaxed">{ver.user_request}</p>
                      <p className="text-[10px] text-slate-500 font-mono">Generated: {dateStr}</p>
                    </div>
                  </div>

                  {/* Right: Actions */}
                  <div className="flex items-center gap-2 w-full md:w-auto justify-end">
                    {ver.preview_url && ver.status === 'completed' && (
                      <a
                        href={ver.preview_url}
                        target="_blank"
                        rel="noreferrer"
                        className="p-2 rounded-xl border border-slate-800 hover:border-slate-600 hover:bg-slate-900 text-slate-300 hover:text-white transition text-xs flex items-center gap-1 font-semibold"
                        title="Open Live Preview"
                      >
                        <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                          <path strokeLinecap="round" strokeLinejoin="round" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                        </svg>
                      </a>
                    )}
                    
                    <button
                      onClick={() => onSelectVersion(ver.id)}
                      disabled={isActive}
                      className={`px-4 py-2 rounded-xl text-xs font-bold transition duration-300 shrink-0 ${
                        isActive
                          ? 'bg-slate-800 text-slate-500 border border-slate-750 cursor-default'
                          : 'bg-brand-blue hover:bg-brand-blue-hover text-white hover:shadow-glow-blue'
                      }`}
                    >
                      {isActive ? 'Active Workspace' : 'Load Workspace'}
                    </button>
                  </div>
                </div>
              );
            })
          )}
        </div>
      </div>
    </div>
  );
}
