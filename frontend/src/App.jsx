import { useCallback, useEffect, useRef, useState } from 'react'
import Sidebar from './components/Sidebar'
import Header from './components/Header'
import RequestForm from './components/RequestForm'
import AgentPipeline from './components/AgentPipeline'
import LivePreview from './components/LivePreview'
import CodeViewer from './components/CodeViewer'
import ChatAssistant from './components/ChatAssistant'
import VersionHistory from './components/VersionHistory'
import LandingPage from './components/LandingPage'
import LoginPage from './components/LoginPage'
import RegisterPage from './components/RegisterPage'
import {
  connectWebSocket,
  generateProject,
  getProject,
  getProjectFiles,
  startPreview,
  listProjects,
  sendChatMessage
} from './api'

export default function App() {
  // Authentication & Views routing
  const [currentUser, setCurrentUser] = useState(() => {
    const saved = localStorage.getItem('auth_current_user')
    return saved ? JSON.parse(saved) : null
  })
  const [view, setView] = useState(() => {
    const saved = localStorage.getItem('auth_current_user')
    return saved ? 'dashboard' : 'landing'
  })

  // Navigation
  const [activeTab, setActiveTab] = useState('builder') // 'builder' | 'projects' | 'chat' | 'versions' | 'settings'
  
  // Projects & Files
  const [project, setProject] = useState(null)
  const [files, setFiles] = useState(null)
  const [selectedFile, setSelectedFile] = useState(null)
  const [projectHistory, setProjectHistory] = useState([])
  
  // Loading & Error states
  const [loading, setLoading] = useState(false)
  const [chatLoading, setChatLoading] = useState(false)
  const [error, setError] = useState(null)
  const [previewLoading, setPreviewLoading] = useState(false)
  const [previewError, setPreviewError] = useState('')

  // Chat message logs
  const [chatMessages, setChatMessages] = useState([
    {
      sender: 'Orchestrator',
      text: 'Welcome to the Autonomous Software Development Platform. Enter a prompt in the Builder to spin up your website. Six specialized agents will coordinate to build, test, and write documentation for you.',
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  ])

  const wsRef = useRef(null)
  const pollRef = useRef(null)

  // Fetch all projects for history timeline
  const loadHistory = useCallback(async (userObj = currentUser) => {
    try {
      const history = await listProjects()
      if (userObj) {
        const userProjectsKey = `projects_user_${userObj.username}`
        const userProjectIds = JSON.parse(localStorage.getItem(userProjectsKey) || '[]')
        const filtered = history.filter(p => userProjectIds.includes(p.id))
        setProjectHistory(filtered)
        return filtered
      } else {
        setProjectHistory([])
        return []
      }
    } catch (err) {
      console.error('Failed to load history:', err)
      return []
    }
  }, [currentUser])

  // Load project details & files
  const loadProject = useCallback(async (projId) => {
    try {
      const data = await getProject(projId)
      setProject(data)
      setSelectedFile(null)
      
      // Load source files
      try {
        const filesData = await getProjectFiles(projId)
        setFiles(filesData.files)
      } catch {
        setFiles(null)
      }
      return data
    } catch (err) {
      setError('Failed to load project: ' + err.message)
      return null
    }
  }, [])

  const refreshProject = useCallback(async (id) => {
    try {
      const data = await getProject(id)
      setProject(data)
      return data
    } catch {
      return null
    }
  }, [])

  const stopPolling = useCallback(() => {
    if (pollRef.current) {
      clearInterval(pollRef.current)
      pollRef.current = null
    }
  }, [])

  const startPolling = useCallback(
    (id) => {
      stopPolling()
      pollRef.current = setInterval(async () => {
        const data = await refreshProject(id)
        if (
          data &&
          ['completed', 'completed_with_warnings', 'failed'].includes(data.status)
        ) {
          stopPolling()
          setLoading(false)
          loadHistory(currentUser)
          
          // Fetch files when completed
          try {
            const filesData = await getProjectFiles(id)
            setFiles(filesData.files)
          } catch {
            /* ignore */
          }
        }
      }, 3000)
    },
    [refreshProject, stopPolling, loadHistory, currentUser]
  )

  useEffect(() => {
    if (currentUser) {
      loadHistory(currentUser).then((history) => {
        if (history && history.length > 0) {
          loadProject(history[0].id)
        } else {
          setProject(null)
          setFiles(null)
          setSelectedFile(null)
        }
      })
    } else {
      setProjectHistory([])
      setProject(null)
      setFiles(null)
      setSelectedFile(null)
    }

    return () => {
      stopPolling()
      wsRef.current?.close()
    }
  }, [currentUser, stopPolling, loadHistory, loadProject])

  // Real-time Chat agent message parser
  const addAgentChatMessage = (agent, status, fixAttempts) => {
    let text = ''
    if (agent === 'starting') text = 'Orchestrator: Spinning up agent nodes.'
    else if (agent === 'requirement') text = 'Requirement Agent: Commencing user request analysis. Generating software specification document.'
    else if (agent === 'ui_designer') text = 'UI/UX Agent: Layout blueprints and styling variables locked. Designing system colors.'
    else if (agent === 'developer') text = 'Developer Agent: Writing source code files (index.html, style.css, script.js).'
    else if (agent === 'tester') text = 'Tester Agent: Writing visual checkpoints and syntax verifications.'
    else if (agent === 'fix') text = `Fix Agent: Correcting test failures and code discrepancies (Attempt ${fixAttempts}).`
    else if (agent === 'write_docs') text = 'Documentation Agent: Drafting technical deployment guides and README outline.'
    else if (agent === 'finalize') text = 'Orchestrator: Archiving deliverables and instantiating development server.'
    else if (agent === 'complete') text = 'Orchestrator: Project generation succeeded. Preview server online.'
    else if (agent === 'error') text = `Orchestrator: Process failed. Error log generated.`

    if (text) {
      setChatMessages((prev) => [
        ...prev,
        {
          sender: agent === 'complete' || agent === 'starting' || agent === 'finalize' || agent === 'error' ? 'Orchestrator' : agent,
          text,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ])
    }
  }

  const handleGenerate = async (request, parentId = null) => {
    setLoading(true)
    setError(null)
    setProject(null)
    setFiles(null)
    setSelectedFile(null)
    wsRef.current?.close()

    setChatMessages((prev) => [
      ...prev,
      {
        sender: 'user',
        text: `Generate Project: "${request}"`,
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }
    ])

    try {
      const data = await generateProject(request, parentId)
      
      // Associate with current user
      if (currentUser) {
        const userProjectsKey = `projects_user_${currentUser.username}`
        const currentProjects = JSON.parse(localStorage.getItem(userProjectsKey) || '[]')
        localStorage.setItem(userProjectsKey, JSON.stringify([...currentProjects, data.id]))
      }

      setProject(data)
      loadHistory(currentUser)

      wsRef.current = connectWebSocket(data.id, async (msg) => {
        setProject((prev) => {
          if (!prev) return prev
          
          // Add agent log message to chat
          if (msg.agent !== prev.current_agent || msg.status !== prev.status) {
            addAgentChatMessage(msg.agent, msg.status, msg.fix_attempts)
          }

          return {
            ...prev,
            current_agent: msg.agent || prev.current_agent,
            status: msg.status || prev.status,
            fix_attempts: msg.fix_attempts ?? prev.fix_attempts,
            preview_url: msg.preview_url || prev.preview_url,
            error_message: msg.error || msg.error_message || prev.error_message,
          }
        })

        if (msg.error || msg.error_message) {
          setError(msg.error || msg.error_message)
          addAgentChatMessage('error', 'failed', 0)
        }

        await refreshProject(data.id)
        
        if (msg.agent === 'complete' || msg.status === 'failed') {
          setLoading(false)
          stopPolling()
          loadHistory(currentUser)
          // Load files when complete
          try {
            const filesData = await getProjectFiles(data.id)
            setFiles(filesData.files)
          } catch {
            /* ignore */
          }
        }
      })

      startPolling(data.id)
      addAgentChatMessage('starting', 'running', 0)
    } catch (err) {
      setError(err.message)
      setLoading(false)
    }
  }

  const handleUpdateProject = async (updateText) => {
    if (!project) {
      handleGenerate(updateText)
      return
    }
    const combinedPrompt = `${project.user_request} (Updated with: ${updateText})`
    handleGenerate(combinedPrompt, project.id)
  }

  const handleLogin = (user) => {
    localStorage.setItem('auth_current_user', JSON.stringify(user))
    setCurrentUser(user)
    setView('dashboard')
  }

  const handleRegister = (user) => {
    localStorage.setItem('auth_current_user', JSON.stringify(user))
    setCurrentUser(user)
    setView('dashboard')
  }

  const handleLogout = () => {
    localStorage.removeItem('auth_current_user')
    setCurrentUser(null)
    setView('landing')
  }

  const handleStartPreview = async () => {
    if (!project) return
    setPreviewLoading(true)
    setPreviewError('')
    try {
      const data = await startPreview(project.id)
      setProject((prev) => prev ? { ...prev, preview_url: data.preview_url } : prev)
    } catch (err) {
      setPreviewError(err.message)
    } finally {
      setPreviewLoading(false)
    }
  }

  const handleSendMessage = async (text) => {
    setChatMessages((prev) => [
      ...prev,
      {
        sender: 'user',
        text,
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }
    ])

    setChatLoading(true)
    try {
      const res = await sendChatMessage(text, project?.id)
      setChatMessages((prev) => [
        ...prev,
        {
          sender: 'Orchestrator',
          text: res.response,
          isUpdateRequest: res.is_update_request,
          suggestedUpdatePrompt: res.suggested_update_prompt,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ])
    } catch (err) {
      setChatMessages((prev) => [
        ...prev,
        {
          sender: 'Orchestrator',
          text: `Error contacting assistant: ${err.message}. If you want to update the project code directly, you can also use the "Update Project" card in the sidebar.`,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ])
    } finally {
      setChatLoading(false)
    }
  }

  const isComplete =
    project?.status === 'completed' || project?.status === 'completed_with_warnings'

  // View routing
  if (view === 'landing') {
    return <LandingPage onNavigate={setView} />
  }

  if (view === 'login') {
    return <LoginPage onLogin={handleLogin} onNavigate={setView} />
  }

  if (view === 'register') {
    return <RegisterPage onRegister={handleRegister} onNavigate={setView} />
  }

  return (
    <div className="flex h-screen w-screen overflow-hidden text-slate-200 bg-[#050816]">
      {/* Sidebar Navigation */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        currentUser={currentUser}
        onLogout={handleLogout}
      />

      {/* Main Workspace Area */}
      <div className="flex-1 flex flex-col h-screen overflow-hidden">
        {/* Top Header */}
        <Header
          projectTitle={project?.requirement_doc?.title || 'Autonomous Developer Workspace'}
          status={project?.status || (loading ? 'running' : 'idle')}
          activeVersion={`v${projectHistory.findIndex(p => p.id === project?.id) + 1 || 1}`}
          onShowDocs={() => setActiveTab('settings')}
          onShowHistory={() => setActiveTab('versions')}
        />

        {/* Dashboard Panels Scroll Area */}
        <main className="flex-1 overflow-y-auto p-6 space-y-6">
          {(error || project?.error_message) && (
            <div className="p-4 bg-rose-500/10 border border-rose-500/20 rounded-2xl text-rose-400 text-xs shadow-md">
              <span className="font-bold uppercase tracking-wider block mb-1">Pipeline Alert</span>
              {error || project?.error_message}
            </div>
          )}

          {activeTab === 'builder' && (
            <div className="space-y-6">
              {/* Three-Column Top Panel */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-stretch">
                {/* Column 1: Left Content Panel */}
                <div className="lg:col-span-1 space-y-6">
                  <RequestForm
                    onSubmit={handleGenerate}
                    onUpdate={handleUpdateProject}
                    loading={loading}
                    disabled={loading}
                    currentProject={project}
                  />

                  {(project || loading) && (
                    <AgentPipeline
                      currentAgent={project?.current_agent || 'starting'}
                      status={project?.status || 'running'}
                      fixAttempts={project?.fix_attempts || 0}
                    />
                  )}
                </div>

                {/* Column 2: Center Main Panel (Live Preview) */}
                <div className="lg:col-span-1">
                  <LivePreview
                    previewUrl={project?.preview_url}
                    loading={previewLoading}
                    error={previewError}
                    isComplete={isComplete}
                    onStart={handleStartPreview}
                  />
                </div>

                {/* Column 3: Right Panel (Files & Code Viewer) */}
                <div className="lg:col-span-1">
                  <div className="glass-panel rounded-2xl border border-slate-800/80 p-5 bg-slate-950/40 h-full flex flex-col">
                    <div className="flex items-center gap-2 pb-3 border-b border-slate-800/50 mb-4">
                      <div className="w-2.5 h-2.5 rounded-full bg-brand-blue shadow-glow-blue" />
                      <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Quick Docs</h3>
                    </div>
                    <div className="flex-1 overflow-y-auto text-xs space-y-4 text-slate-400 pr-1">
                      {project?.requirement_doc?.description ? (
                        <div>
                          <h4 className="font-bold text-white uppercase tracking-wider text-[10px] mb-1 font-mono">Overview</h4>
                          <p className="leading-relaxed">{project.requirement_doc.description}</p>
                        </div>
                      ) : (
                        <p className="italic text-slate-500 text-[11px]">No active project documentation loaded.</p>
                      )}

                      {project?.documentation && Object.keys(project.documentation).length > 0 && (
                        <div>
                          <h4 className="font-bold text-white uppercase tracking-wider text-[10px] mb-1 font-mono">Setup Guide</h4>
                          <pre className="p-3 bg-slate-950/50 border border-slate-900 rounded-lg text-[10px] text-brand-blue font-mono whitespace-pre-wrap">
                            {Object.values(project.documentation)[0]}
                          </pre>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>

              {/* Source Code & File Viewer Panel (Takes full width below layout) */}
              {(project || files) && (
                <div className="mt-6">
                  <CodeViewer
                    files={files}
                    selectedFile={selectedFile}
                    onSelectFile={setSelectedFile}
                  />
                </div>
              )}

              {/* Bottom Section (Chat & Version History Timeline) */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
                <ChatAssistant
                  messages={chatMessages}
                  onSendMessage={handleSendMessage}
                  loading={chatLoading || loading}
                  onApplyUpdate={handleUpdateProject}
                />

                <VersionHistory
                  versions={projectHistory}
                  activeVersionId={project?.id}
                  onSelectVersion={loadProject}
                />
              </div>
            </div>
          )}

          {activeTab === 'projects' && (
            <div className="glass-panel rounded-2xl border border-slate-800/80 p-6 bg-slate-950/40 space-y-6">
              <h3 className="text-base font-bold text-white">Repository Deployments</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {projectHistory.length === 0 ? (
                  <p className="text-sm text-slate-500 italic">No deployments found</p>
                ) : (
                  projectHistory.map((proj, idx) => (
                    <div key={proj.id} className="p-4 bg-slate-900/60 border border-slate-800 rounded-xl flex flex-col justify-between hover:border-brand-purple/40 hover:shadow-glow-purple transition duration-300">
                      <div>
                        <div className="flex items-center justify-between mb-2">
                          <span className="text-[10px] font-bold font-mono text-brand-blue bg-brand-blue/10 px-2 py-0.5 rounded border border-brand-blue/20">
                            v{projectHistory.length - idx}
                          </span>
                          <span className={`text-[10px] uppercase font-mono px-2 py-0.5 rounded ${
                            proj.status === 'completed' ? 'bg-emerald-500/10 text-emerald-400' : 'bg-brand-purple/10 text-brand-purple'
                          }`}>
                            {proj.status}
                          </span>
                        </div>
                        <h4 className="text-sm font-bold text-white truncate">{proj.requirement_doc?.title || 'Untitled Project'}</h4>
                        <p className="text-xs text-slate-400 mt-2 line-clamp-3 leading-relaxed">{proj.user_request}</p>
                      </div>
                      <button
                        onClick={() => {
                          loadProject(proj.id)
                          setActiveTab('builder')
                        }}
                        className="mt-4 w-full bg-slate-800/60 border border-slate-700 hover:bg-brand-purple hover:border-brand-purple hover:text-white py-2 rounded-lg text-xs font-semibold transition duration-300"
                      >
                        Load Workspace
                      </button>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}

          {activeTab === 'chat' && (
            <div className="max-w-4xl mx-auto h-[600px] flex flex-col">
              <ChatAssistant
                messages={chatMessages}
                onSendMessage={handleSendMessage}
                loading={chatLoading || loading}
                onApplyUpdate={handleUpdateProject}
              />
            </div>
          )}

          {activeTab === 'versions' && (
            <div className="max-w-5xl mx-auto">
              <VersionHistory
                versions={projectHistory}
                activeVersionId={project?.id}
                onSelectVersion={loadProject}
                variant="full"
              />
            </div>
          )}

          {activeTab === 'settings' && (
            <div className="max-w-2xl mx-auto glass-panel rounded-2xl border border-slate-800/80 p-6 bg-slate-950/40 space-y-6">
              <h3 className="text-base font-bold text-white">System Settings</h3>
              <div className="space-y-4">
                <div className="p-4 bg-slate-900/40 border border-slate-800 rounded-xl">
                  <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2 font-mono">LLM Profile</h4>
                  <p className="text-xs text-slate-400">Model: <span className="text-brand-blue font-mono">Gemini 1.5 Pro / Flash</span></p>
                  <p className="text-xs text-slate-400 mt-1">Temperature: <span className="font-mono text-slate-300">0.2</span></p>
                </div>
                <div className="p-4 bg-slate-900/40 border border-slate-800 rounded-xl">
                  <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2 font-mono">Orchestrator Retries</h4>
                  <p className="text-xs text-slate-400">Max Repair Retries: <span className="font-mono text-brand-purple">3</span></p>
                  <p className="text-xs text-slate-400 mt-1">Auto-Fix on Test Failures: <span className="font-mono text-emerald-400">Enabled</span></p>
                </div>
                <div className="p-4 bg-slate-900/40 border border-slate-800 rounded-xl">
                  <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2 font-mono">Tech Stack Information</h4>
                  <div className="grid grid-cols-2 gap-2 text-xs text-slate-400 mt-2">
                    <div>Frontend: <span className="text-slate-300 font-mono">React / Tailwind / Vite</span></div>
                    <div>Backend: <span className="text-slate-300 font-mono">FastAPI / Uvicorn</span></div>
                    <div>Agent State: <span className="text-slate-300 font-mono">LangGraph StateGraph</span></div>
                    <div>Database: <span className="text-slate-300 font-mono">SQLite (SQLAlchemy)</span></div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  )
}
