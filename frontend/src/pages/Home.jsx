import { useState, useCallback, useEffect } from 'react'
import { Brain, History, Loader2, AlertCircle, Zap } from 'lucide-react'

import AudioUploader   from '../components/AudioUploader'
import ProcessingStatus from '../components/ProcessingStatus'
import MeetingCard      from '../components/MeetingCard'

import { uploadMeeting, fetchMeetings, deleteMeeting, APIError } from '../services/api'

// Ordered list of processing stages shown in the status stepper
const PIPELINE_STAGES = [
  'uploading',
  'transcribing',
  'analyzing',
  'extracting',
  'generating',
  'saving',
]

// Simulate advancing through stages while the backend processes
// (the real pipeline is a single blocking POST; we animate through stages
// based on elapsed time to give the user meaningful feedback)
function useStageSimulator(isProcessing) {
  const [stageIdx, setStageIdx] = useState(0)

  useEffect(() => {
    if (!isProcessing) { setStageIdx(0); return }

    // Advance a stage every ~4 seconds (total ~24 s for 6 stages)
    const id = setInterval(() => {
      setStageIdx(prev => Math.min(prev + 1, PIPELINE_STAGES.length - 1))
    }, 4000)

    return () => clearInterval(id)
  }, [isProcessing])

  return PIPELINE_STAGES[stageIdx]
}

export default function Home() {
  const [selectedFile, setSelectedFile]   = useState(null)
  const [isProcessing, setIsProcessing]   = useState(false)
  const [processingError, setProcessingError] = useState(null)
  const [meetings, setMeetings]           = useState([])
  const [historyLoading, setHistoryLoading] = useState(true)
  const [deleteError, setDeleteError]     = useState(null)

  const currentStage = useStageSimulator(isProcessing)

  // ── Load meeting history on mount ────────────────────────────────────────
  useEffect(() => {
    loadHistory()
  }, [])

  async function loadHistory() {
    setHistoryLoading(true)
    try {
      const data = await fetchMeetings()
      setMeetings(data)
    } catch {
      // Non-fatal — history section just stays empty
    } finally {
      setHistoryLoading(false)
    }
  }

  // ── Upload & process ─────────────────────────────────────────────────────
  const handleAnalyze = useCallback(async () => {
    if (!selectedFile || isProcessing) return
    setIsProcessing(true)
    setProcessingError(null)

    try {
      await uploadMeeting(selectedFile, () => {})
      // Redirect to the new meeting page is handled in the API response
      await loadHistory()
      setSelectedFile(null)
    } catch (err) {
      const message = err instanceof APIError ? err.message : 'Unexpected error. Please try again.'
      setProcessingError(message)
    } finally {
      setIsProcessing(false)
    }
  }, [selectedFile, isProcessing])

  // We navigate to the result after upload using the meeting ID
  const handleUploadAndNavigate = useCallback(async () => {
    if (!selectedFile || isProcessing) return
    setIsProcessing(true)
    setProcessingError(null)

    try {
      const meeting = await uploadMeeting(selectedFile, () => {})
      // Navigate to the meeting detail page
      window.location.href = `/meetings/${meeting.id}`
    } catch (err) {
      const message = err instanceof APIError ? err.message : 'Unexpected error. Please try again.'
      setProcessingError(message)
      setIsProcessing(false)
      await loadHistory()
    }
  }, [selectedFile, isProcessing])

  // ── Delete ────────────────────────────────────────────────────────────────
  const handleDelete = useCallback(async (id) => {
    setDeleteError(null)
    try {
      await deleteMeeting(id)
      setMeetings(prev => prev.filter(m => m.id !== id))
    } catch {
      setDeleteError('Failed to delete meeting. Please try again.')
    }
  }, [])

  return (
    <div className="relative min-h-screen overflow-hidden">
      {/* Animated background orbs */}
      <div className="bg-orb bg-orb-1" />
      <div className="bg-orb bg-orb-2" />
      <div className="bg-orb bg-orb-3" />

      <div className="relative z-10 max-w-3xl mx-auto px-4 py-12 sm:py-20">

        {/* ── Header ───────────────────────────────────────────────────── */}
        <header className="text-center mb-14 animate-fade-in">
          <div className="flex items-center justify-center gap-3 mb-5">
            <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-brand-500 to-brand-700 flex items-center justify-center shadow-lg shadow-brand-600/40">
              <Brain size={24} className="text-white" />
            </div>
            <h1 className="text-3xl font-bold tracking-tight gradient-text">MeetMind</h1>
          </div>
          <p className="text-slate-400 text-lg font-light max-w-md mx-auto leading-relaxed">
            AI Meeting Intelligence — transform your recordings into structured insights
          </p>
        </header>

        {/* ── Upload card ─────────────────────────────────────────────── */}
        <section id="upload-section" className="glass-card p-8 mb-8 glow-blue animate-slide-up">
          <AudioUploader
            onFileSelect={setSelectedFile}
            disabled={isProcessing}
          />

          {/* Processing status stepper */}
          {isProcessing && (
            <div className="mt-6">
              <ProcessingStatus
                currentStage={currentStage}
                error={processingError}
                completed={false}
              />
            </div>
          )}

          {/* Error message (non-processing) */}
          {processingError && !isProcessing && (
            <div className="mt-4 flex items-start gap-2 text-red-400 text-sm bg-red-400/10 border border-red-400/20 rounded-xl px-4 py-3 animate-fade-in">
              <AlertCircle size={15} className="mt-0.5 shrink-0" />
              <div>
                <span className="font-medium">Processing failed: </span>
                {processingError}
                <button
                  onClick={handleUploadAndNavigate}
                  className="block mt-1 text-brand-400 hover:text-brand-300 underline underline-offset-2"
                >
                  Retry
                </button>
              </div>
            </div>
          )}

          {/* Analyze button */}
          <button
            id="analyze-btn"
            onClick={handleUploadAndNavigate}
            disabled={!selectedFile || isProcessing}
            className="
              mt-6 w-full flex items-center justify-center gap-2.5
              py-3.5 px-6 rounded-xl font-semibold text-sm
              transition-all duration-200 select-none
              disabled:opacity-40 disabled:cursor-not-allowed
              enabled:bg-gradient-to-r enabled:from-brand-600 enabled:to-brand-500
              enabled:hover:from-brand-500 enabled:hover:to-brand-400
              enabled:shadow-lg enabled:shadow-brand-600/30
              enabled:hover:shadow-brand-600/50 enabled:hover:-translate-y-0.5
              text-white
            "
          >
            {isProcessing ? (
              <><Loader2 size={16} className="animate-spin" /> Processing…</>
            ) : (
              <><Zap size={16} /> Analyze Meeting</>
            )}
          </button>
        </section>

        {/* ── Meeting history ──────────────────────────────────────────── */}
        <section id="history-section">
          <div className="flex items-center gap-2.5 mb-4">
            <History size={16} className="text-slate-400" />
            <h2 className="text-sm font-semibold text-slate-300 uppercase tracking-wider">
              Recent Meetings
            </h2>
            {meetings.length > 0 && (
              <span className="ml-auto text-xs text-slate-500 bg-surface-800 border border-white/5 px-2 py-0.5 rounded-full">
                {meetings.length}
              </span>
            )}
          </div>

          {deleteError && (
            <div className="mb-3 text-xs text-red-400 bg-red-400/10 border border-red-400/20 rounded-xl px-3 py-2">
              {deleteError}
            </div>
          )}

          {historyLoading ? (
            <div className="flex items-center justify-center py-12 text-slate-500">
              <Loader2 size={20} className="animate-spin mr-2" />
              <span className="text-sm">Loading history…</span>
            </div>
          ) : meetings.length === 0 ? (
            <div className="glass-card py-14 text-center animate-fade-in">
              <div className="w-12 h-12 rounded-2xl bg-surface-700 flex items-center justify-center mx-auto mb-3">
                <Brain size={22} className="text-slate-600" />
              </div>
              <p className="text-slate-500 text-sm">No meetings yet.</p>
              <p className="text-slate-600 text-xs mt-1">Upload your first recording above.</p>
            </div>
          ) : (
            <div className="space-y-3 animate-fade-in">
              {meetings.map(m => (
                <MeetingCard key={m.id} meeting={m} onDelete={handleDelete} />
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  )
}
