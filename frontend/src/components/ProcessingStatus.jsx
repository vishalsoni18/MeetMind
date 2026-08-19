import { CheckCircle, XCircle, Loader2 } from 'lucide-react'

const STAGES = [
  { key: 'uploading',   label: 'Uploading audio file' },
  { key: 'transcribing', label: 'Transcribing meeting audio' },
  { key: 'analyzing',   label: 'Analyzing transcript with AI' },
  { key: 'extracting',  label: 'Extracting action items' },
  { key: 'generating',  label: 'Generating executive summary' },
  { key: 'saving',      label: 'Saving to database' },
]

function StageIcon({ status }) {
  if (status === 'done')    return <CheckCircle size={16} className="text-emerald-400 shrink-0" />
  if (status === 'failed')  return <XCircle size={16} className="text-red-400 shrink-0" />
  if (status === 'active')  return <Loader2 size={16} className="text-brand-400 animate-spin shrink-0" />
  return <div className="w-4 h-4 rounded-full border border-surface-500 shrink-0" />
}

/**
 * Processing progress stepper.
 *
 * Props:
 *   currentStage  — key of the currently active stage (string)
 *   error         — error message if processing failed
 *   completed     — true when all stages finished successfully
 */
export default function ProcessingStatus({ currentStage, error, completed }) {
  const getStatus = (stageKey) => {
    if (error && stageKey === currentStage) return 'failed'
    if (completed) return 'done'

    const currentIdx = STAGES.findIndex(s => s.key === currentStage)
    const stageIdx   = STAGES.findIndex(s => s.key === stageKey)

    if (stageIdx < currentIdx)  return 'done'
    if (stageIdx === currentIdx) return error ? 'failed' : 'active'
    return 'pending'
  }

  return (
    <div className="glass-card px-6 py-5 space-y-1 animate-slide-up">
      <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-4">
        Processing Status
      </p>

      {STAGES.map((stage, idx) => {
        const status = getStatus(stage.key)
        return (
          <div
            key={stage.key}
            id={`stage-${stage.key}`}
            className={`
              flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all duration-300
              ${status === 'active'  ? 'bg-brand-600/10 border border-brand-500/20' : ''}
              ${status === 'done'    ? 'opacity-70' : ''}
              ${status === 'failed'  ? 'bg-red-500/10 border border-red-500/20' : ''}
              ${status === 'pending' ? 'opacity-30' : ''}
            `}
          >
            <StageIcon status={status} />
            <span className={`text-sm ${status === 'active' ? 'text-slate-100 font-medium' : 'text-slate-400'}`}>
              {stage.label}
            </span>
            {status === 'done' && (
              <span className="ml-auto text-xs text-emerald-500">Done</span>
            )}
          </div>
        )
      })}

      {error && (
        <div className="mt-4 text-sm text-red-400 bg-red-400/10 border border-red-400/20 rounded-xl px-4 py-3">
          <span className="font-medium">Error: </span>{error}
        </div>
      )}
    </div>
  )
}
