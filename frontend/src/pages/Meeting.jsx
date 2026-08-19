import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  ArrowLeft, Brain, Loader2, AlertCircle, Trash2,
  Calendar, FileAudio, Clock
} from 'lucide-react'

import Summary     from '../components/Summary'
import Decisions   from '../components/Decisions'
import ActionItems from '../components/ActionItems'
import Transcript  from '../components/Transcript'
import InfoSection from '../components/InfoSection'

import { fetchMeeting, deleteMeeting, APIError } from '../services/api'

function formatDate(iso) {
  return new Date(iso).toLocaleString('en-US', {
    month: 'long', day: 'numeric', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

function StatusBadge({ status }) {
  const map = {
    completed:  { cls: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30', label: 'Completed' },
    processing: { cls: 'bg-amber-500/15 text-amber-400 border-amber-500/30',  label: 'Processing' },
    failed:     { cls: 'bg-red-500/15 text-red-400 border-red-500/30',         label: 'Failed' },
  }
  const cfg = map[status] || map.processing
  return (
    <span className={`text-xs font-medium px-2.5 py-1 rounded-full border ${cfg.cls}`}>
      {cfg.label}
    </span>
  )
}

export default function Meeting() {
  const { id }    = useParams()
  const navigate  = useNavigate()

  const [meeting, setMeeting]       = useState(null)
  const [loading, setLoading]       = useState(true)
  const [error, setError]           = useState(null)
  const [deleting, setDeleting]     = useState(false)
  const [deleteConfirm, setDeleteConfirm] = useState(false)

  useEffect(() => {
    async function load() {
      setLoading(true)
      setError(null)
      try {
        const data = await fetchMeeting(id)
        setMeeting(data)
      } catch (err) {
        setError(err instanceof APIError ? err.message : 'Failed to load meeting.')
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [id])

  const handleDelete = async () => {
    if (!deleteConfirm) { setDeleteConfirm(true); return }
    setDeleting(true)
    try {
      await deleteMeeting(id)
      navigate('/')
    } catch {
      setDeleting(false)
      setDeleteConfirm(false)
    }
  }

  // ── Loading state ─────────────────────────────────────────────────────
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="flex flex-col items-center gap-3 text-slate-400">
          <Loader2 size={32} className="animate-spin text-brand-400" />
          <p className="text-sm">Loading meeting…</p>
        </div>
      </div>
    )
  }

  // ── Error state ───────────────────────────────────────────────────────
  if (error || !meeting) {
    return (
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="text-center max-w-sm">
          <div className="w-14 h-14 rounded-2xl bg-red-500/10 flex items-center justify-center mx-auto mb-4">
            <AlertCircle size={24} className="text-red-400" />
          </div>
          <h2 className="text-lg font-semibold text-slate-100 mb-2">Meeting Not Found</h2>
          <p className="text-slate-400 text-sm mb-6">{error || 'This meeting does not exist or has been deleted.'}</p>
          <button
            onClick={() => navigate('/')}
            className="flex items-center gap-2 text-brand-400 hover:text-brand-300 transition-colors mx-auto text-sm"
          >
            <ArrowLeft size={14} /> Back to Home
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="relative min-h-screen overflow-hidden">
      {/* Background orbs */}
      <div className="bg-orb bg-orb-1" />
      <div className="bg-orb bg-orb-2" />

      <div className="relative z-10 max-w-3xl mx-auto px-4 py-10">

        {/* ── Top navigation bar ─────────────────────────────────────── */}
        <nav className="flex items-center justify-between mb-8">
          <button
            id="back-btn"
            onClick={() => navigate('/')}
            className="flex items-center gap-2 text-slate-400 hover:text-slate-100 transition-colors text-sm group"
          >
            <ArrowLeft size={16} className="group-hover:-translate-x-0.5 transition-transform" />
            Back
          </button>

          <div className="flex items-center gap-2">
            <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-brand-500 to-brand-700 flex items-center justify-center">
              <Brain size={14} className="text-white" />
            </div>
            <span className="text-sm font-semibold text-slate-300">MeetMind</span>
          </div>

          <button
            id="delete-meeting-btn"
            onClick={handleDelete}
            disabled={deleting}
            className="flex items-center gap-1.5 text-xs text-slate-500 hover:text-red-400 transition-colors px-2.5 py-1.5 rounded-lg hover:bg-red-400/10"
          >
            {deleting
              ? <Loader2 size={13} className="animate-spin" />
              : <Trash2 size={13} />
            }
            {deleteConfirm ? 'Confirm?' : 'Delete'}
          </button>
        </nav>

        {/* ── Meeting header ─────────────────────────────────────────── */}
        <header className="glass-card p-6 mb-6 animate-fade-in">
          <div className="flex items-start gap-4">
            <div className="w-12 h-12 rounded-xl bg-brand-600/20 flex items-center justify-center shrink-0">
              <FileAudio size={22} className="text-brand-400" />
            </div>
            <div className="flex-1 min-w-0">
              <h1 className="text-lg font-bold text-slate-100 truncate">{meeting.filename}</h1>
              <div className="flex flex-wrap items-center gap-3 mt-2">
                <StatusBadge status={meeting.status} />
                <span className="flex items-center gap-1.5 text-xs text-slate-500">
                  <Calendar size={11} />
                  {formatDate(meeting.created_at)}
                </span>
                {meeting.duration_seconds && (
                  <span className="flex items-center gap-1.5 text-xs text-slate-500">
                    <Clock size={11} />
                    {Math.round(meeting.duration_seconds / 60)} min
                  </span>
                )}
              </div>
            </div>
          </div>

          {/* Failed error message */}
          {meeting.status === 'failed' && meeting.error_message && (
            <div className="mt-4 flex items-start gap-2 text-red-400 text-sm bg-red-400/10 border border-red-400/20 rounded-xl px-4 py-3">
              <AlertCircle size={14} className="mt-0.5 shrink-0" />
              <span>{meeting.error_message}</span>
            </div>
          )}
        </header>

        {/* ── Analysis results ───────────────────────────────────────── */}
        {meeting.status === 'completed' && (
          <div className="space-y-5">
            <Summary text={meeting.executive_summary} />

            <InfoSection
              title="Key Topics"
              items={meeting.key_topics || []}
              variant="topic"
            />

            <Decisions decisions={meeting.key_decisions || []} />

            <ActionItems items={meeting.action_items || []} />

            <InfoSection
              title="Open Questions"
              items={meeting.open_questions || []}
              variant="question"
            />

            <InfoSection
              title="Risks & Blockers"
              items={meeting.risks_or_blockers || []}
              variant="risk"
            />

            <Transcript
              transcript={meeting.transcript}
              diarizedTranscript={meeting.diarized_transcript}
            />
          </div>
        )}

        {/* Processing state */}
        {meeting.status === 'processing' && (
          <div className="glass-card p-10 text-center animate-fade-in">
            <Loader2 size={28} className="animate-spin text-brand-400 mx-auto mb-3" />
            <p className="text-slate-300 text-sm font-medium">This meeting is still being processed…</p>
            <p className="text-slate-500 text-xs mt-1">Refresh in a moment to see the results.</p>
          </div>
        )}
      </div>
    </div>
  )
}
