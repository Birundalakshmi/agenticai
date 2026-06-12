import { useEffect, useState } from 'react'
import { startPreview } from '../api'

const TABS = [
  { id: 'preview', label: 'Live Preview' },
  { id: 'requirements', label: 'Requirements' },
  { id: 'design', label: 'UI Design' },
  { id: 'code', label: 'Source Code' },
  { id: 'tests', label: 'Test Report' },
  { id: 'docs', label: 'Documentation' },
]

export default function ProjectOutput({ project, files, onLoadFiles, onPreviewUrl }) {
  const [tab, setTab] = useState('requirements')
  const [selectedFile, setSelectedFile] = useState(null)
  const [previewUrl, setPreviewUrl] = useState(project?.preview_url || '')
  const [previewLoading, setPreviewLoading] = useState(false)
  const [previewError, setPreviewError] = useState('')

  useEffect(() => {
    setPreviewUrl(project?.preview_url || '')
  }, [project?.preview_url, project?.id])

  const isComplete =
    project?.status === 'completed' || project?.status === 'completed_with_warnings'

  const handleStartPreview = async () => {
    setPreviewLoading(true)
    setPreviewError('')
    try {
      const data = await startPreview(project.id)
      setPreviewUrl(data.preview_url)
      onPreviewUrl?.(data.preview_url)
    } catch (err) {
      setPreviewError(err.message)
    } finally {
      setPreviewLoading(false)
    }
  }

  if (!project) return null

  const handleTabChange = (id) => {
    setTab(id)
    if (id === 'code' && !files && onLoadFiles) onLoadFiles()
    if (id === 'preview' && isComplete && !previewUrl && !previewLoading) {
      handleStartPreview()
    }
  }

  return (
    <div className="bg-slate-800/50 rounded-xl border border-slate-700 overflow-hidden">
      <div className="flex items-center justify-between px-6 py-4 border-b border-slate-700">
        <div>
          <h3 className="text-lg font-semibold text-white">
            {project.requirement_doc?.title || 'Generated Project'}
          </h3>
          <p className="text-sm text-slate-400">
            Status:{' '}
            <span
              className={
                project.status === 'completed'
                  ? 'text-emerald-400'
                  : project.status === 'completed_with_warnings'
                    ? 'text-amber-400'
                    : project.status === 'failed'
                      ? 'text-red-400'
                      : 'text-sky-400'
              }
            >
              {project.status.replace(/_/g, ' ')}
            </span>
          </p>
        </div>
        <div className="flex gap-2">
          {(previewUrl || project.preview_url) && (
            <a
              href={previewUrl || project.preview_url}
              target="_blank"
              rel="noopener noreferrer"
              className="px-4 py-2 bg-emerald-600 text-white text-sm rounded-lg hover:bg-emerald-500 transition"
            >
              Open Preview
            </a>
          )}
          {(project.status === 'completed' || project.status === 'completed_with_warnings') && (
            <a
              href={`/api/projects/${project.id}/download`}
              className="px-4 py-2 bg-sky-600 text-white text-sm rounded-lg hover:bg-sky-500 transition"
            >
              Download ZIP
            </a>
          )}
        </div>
      </div>

      <div className="flex border-b border-slate-700 overflow-x-auto">
        {TABS.map((t) => (
          <button
            key={t.id}
            onClick={() => handleTabChange(t.id)}
            className={`px-4 py-3 text-sm font-medium whitespace-nowrap transition ${
              tab === t.id
                ? 'text-sky-400 border-b-2 border-sky-400'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      <div className={`p-6 overflow-auto ${tab === 'preview' ? '' : 'max-h-[500px]'}`}>
        {tab === 'preview' && (
          <PreviewPanel
            previewUrl={previewUrl || project.preview_url}
            loading={previewLoading}
            error={previewError}
            isComplete={isComplete}
            onStart={handleStartPreview}
          />
        )}
        {tab === 'requirements' && (
          <JsonView data={project.requirement_doc} />
        )}
        {tab === 'design' && <JsonView data={project.ui_design} />}
        {tab === 'tests' && <TestReport report={project.test_report} />}
        {tab === 'docs' && <DocsView docs={project.documentation} />}
        {tab === 'code' && (
          <CodeView
            files={files}
            selectedFile={selectedFile}
            onSelectFile={setSelectedFile}
          />
        )}
      </div>
    </div>
  )
}

function PreviewPanel({ previewUrl, loading, error, isComplete, onStart }) {
  if (!isComplete) {
    return (
      <p className="text-slate-500 text-sm">
        Preview will be available when generation completes.
      </p>
    )
  }

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-16 text-slate-400">
        <div className="w-10 h-10 border-4 border-emerald-500/30 border-t-emerald-500 rounded-full animate-spin mb-4" />
        <p>Starting preview server… (npm install may take a minute)</p>
      </div>
    )
  }

  if (!previewUrl) {
    return (
      <div className="text-center py-12">
        <p className="text-slate-400 mb-4">Launch a live Vite dev server for this project.</p>
        {error && (
          <p className="text-red-400 text-sm mb-4 bg-red-500/10 border border-red-500/20 rounded p-3">
            {error}
          </p>
        )}
        <button
          onClick={onStart}
          className="px-6 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-500 transition"
        >
          Start Preview
        </button>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between gap-2 flex-wrap">
        <p className="text-sm text-slate-400">
          Live site at{' '}
          <a
            href={previewUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="text-emerald-400 hover:underline"
          >
            {previewUrl}
          </a>
        </p>
        <button
          onClick={onStart}
          className="text-xs px-3 py-1 bg-slate-700 text-slate-300 rounded hover:bg-slate-600"
        >
          Restart Preview
        </button>
      </div>
      {error && <p className="text-amber-400 text-sm">{error}</p>}
      <div className="rounded-lg border border-slate-700 overflow-hidden bg-white">
        <iframe
          title="Generated site preview"
          src={previewUrl}
          className="w-full h-[min(70vh,600px)] border-0"
          sandbox="allow-scripts allow-same-origin allow-forms allow-popups"
        />
      </div>
    </div>
  )
}

function JsonView({ data }) {
  if (!data || Object.keys(data).length === 0) {
    return <p className="text-slate-500">No data available yet.</p>
  }
  return (
    <pre className="text-sm text-slate-300 bg-slate-900 rounded-lg p-4 overflow-auto">
      {JSON.stringify(data, null, 2)}
    </pre>
  )
}

function TestReport({ report }) {
  if (!report || Object.keys(report).length === 0) {
    return <p className="text-slate-500">Test report not available yet.</p>
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-3">
        <span
          className={`px-3 py-1 rounded-full text-sm font-medium ${
            report.passed ? 'bg-emerald-500/20 text-emerald-400' : 'bg-red-500/20 text-red-400'
          }`}
        >
          {report.passed ? 'PASSED' : 'FAILED'}
        </span>
        <span className="text-slate-400 text-sm">{report.summary}</span>
      </div>

      {report.errors?.length > 0 && (
        <div>
          <h4 className="text-red-400 font-medium mb-2">Errors ({report.errors.length})</h4>
          <ul className="space-y-2">
            {report.errors.map((err, i) => (
              <li key={i} className="text-sm bg-red-500/10 border border-red-500/20 rounded p-3">
                <span className="text-red-300 font-mono text-xs">[{err.type}]</span>{' '}
                {err.file && <span className="text-slate-400">{err.file}: </span>}
                {err.message}
              </li>
            ))}
          </ul>
        </div>
      )}

      {report.warnings?.length > 0 && (
        <div>
          <h4 className="text-amber-400 font-medium mb-2">Warnings ({report.warnings.length})</h4>
          <ul className="space-y-1">
            {report.warnings.map((w, i) => (
              <li key={i} className="text-sm text-amber-300/80">
                {w.message}
              </li>
            ))}
          </ul>
        </div>
      )}

      {report.checks?.length > 0 && (
        <div>
          <h4 className="text-slate-300 font-medium mb-2">Checks</h4>
          <div className="grid grid-cols-2 gap-2">
            {report.checks.map((c, i) => (
              <div
                key={i}
                className={`text-xs px-2 py-1 rounded ${
                  c.passed ? 'bg-emerald-500/10 text-emerald-400' : 'bg-red-500/10 text-red-400'
                }`}
              >
                {c.check}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function DocsView({ docs }) {
  if (!docs || Object.keys(docs).length === 0) {
    return <p className="text-slate-500">Documentation not available yet.</p>
  }

  const entries = Object.entries(docs)
  const [active, setActive] = useState(entries[0]?.[0])

  return (
    <div>
      <div className="flex gap-2 mb-4 flex-wrap">
        {entries.map(([name]) => (
          <button
            key={name}
            onClick={() => setActive(name)}
            className={`px-3 py-1 text-sm rounded ${
              active === name ? 'bg-sky-600 text-white' : 'bg-slate-700 text-slate-300'
            }`}
          >
            {name}
          </button>
        ))}
      </div>
      <pre className="text-sm text-slate-300 bg-slate-900 rounded-lg p-4 overflow-auto whitespace-pre-wrap">
        {docs[active]}
      </pre>
    </div>
  )
}

function CodeView({ files, selectedFile, onSelectFile }) {
  if (!files) {
    return <p className="text-slate-500">Loading source files...</p>
  }

  const fileList = Object.keys(files).sort()
  const active = selectedFile || fileList[0]

  return (
    <div className="flex gap-4 h-[400px]">
      <div className="w-48 shrink-0 overflow-auto bg-slate-900 rounded-lg">
        {fileList.map((path) => (
          <button
            key={path}
            onClick={() => onSelectFile(path)}
            className={`block w-full text-left px-3 py-2 text-xs font-mono truncate ${
              active === path ? 'bg-sky-600/30 text-sky-300' : 'text-slate-400 hover:bg-slate-800'
            }`}
          >
            {path}
          </button>
        ))}
      </div>
      <pre className="flex-1 text-xs text-slate-300 bg-slate-900 rounded-lg p-4 overflow-auto">
        {files[active]}
      </pre>
    </div>
  )
}
