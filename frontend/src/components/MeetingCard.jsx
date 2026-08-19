import { useNavigate } from 'react-router-dom'
import { FileAudio, Calendar, CheckSquare, ChevronRight, Trash2, Clock } from 'lucide-react'

const STATUS_STYLES = {
  completed:  { dot: 'bg-emerald-400', text: 'text-emerald-400',  label: 'Completed' },
  processing: { dot: 'bg-amber-400 animate-pulse', text: 'text-amber-400', label: 'Processing' },
  failed:     { dot: 'bg-red-400',     text: 'text-red-400',     label: 'Failed' },
}

function formatDate(isoString) {
  const d = new Date(isoString)
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}

function formatTime(isoString) {
  return new Date(isoString).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })
}

/**
 * Meeting history card used in the Home page list.
 *
 * Props:
 *   meeting  — MeetingListItem object from the API
 *   onDelete — called when the delete button is clicked
 */
export default function MeetingCard({ meeting, onDelete }) {
  const navigate = useNavigate()
  const status   = STATUS_STYLES[meeting.status] || STATUS_STYLES.processing

  const handleDelete = (e) => {
    e.stopPropagation()
    onDelete(meeting.id)
  }

  return (
    <article
      id={`meeting-card-${meeting.id}`}
      role="button"
      tabIndex={0}
      onClick={() => navigate(`/meetings/${meeting.id}`)}
      onKeyDown={(e) => e.key === 'Enter' && navigate(`/meetings/${meeting.id}`)}
      className="
        glass-card p-5 cursor-pointer group
        hover:border-brand-500/30 hover:bg-surface-700/60
        transition-all duration-200 hover:shadow-lg hover:shadow-brand-600/10
        focus-visible:ring-2 focus-visible:ring-brand-500
      "
    >
      <div className="flex items-start gap-4">
        {/* Icon */}
        <div className="w-10 h-10 rounded-xl bg-surface-700 flex items-center justify-center shrink-0 group-hover:bg-brand-600/20 transition-colors">
          <FileAudio size={18} className="text-slate-400 group-hover:text-brand-400 transition-colors" />
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-2">
            <h3 className="text-sm font-semibold text-slate-100 truncate group-hover:text-brand-300 transition-colors">
              {meeting.filename}
            </h3>
            <ChevronRight size={16} className="text-slate-600 group-hover:text-brand-400 shrink-0 transition-all group-hover:translate-x-0.5" />
          </div>

          {/* Meta row */}
          <div className="flex flex-wrap items-center gap-3 mt-2">
            {/* Status */}
            <span className="flex items-center gap-1.5">
              <span className={`w-1.5 h-1.5 rounded-full ${status.dot}`} />
              <span className={`text-xs ${status.text}`}>{status.label}</span>
            </span>

            {/* Date */}
            <span className="flex items-center gap-1 text-xs text-slate-500">
              <Calendar size={11} />
              {formatDate(meeting.created_at)}
            </span>

            {/* Time */}
            <span className="flex items-center gap-1 text-xs text-slate-500">
              <Clock size={11} />
              {formatTime(meeting.created_at)}
            </span>

            {/* Action items count */}
            {meeting.action_item_count > 0 && (
              <span className="flex items-center gap-1 text-xs text-slate-400 bg-surface-700 px-2 py-0.5 rounded-full">
                <CheckSquare size={11} className="text-emerald-400" />
                {meeting.action_item_count} action {meeting.action_item_count === 1 ? 'item' : 'items'}
              </span>
            )}
          </div>

          {/* Summary preview */}
          {meeting.summary_preview && (
            <p className="text-xs text-slate-500 mt-2 line-clamp-2 leading-relaxed">
              {meeting.summary_preview}
            </p>
          )}
        </div>

        {/* Delete button */}
        <button
          id={`delete-meeting-${meeting.id}`}
          onClick={handleDelete}
          className="
            shrink-0 w-7 h-7 rounded-lg flex items-center justify-center
            text-slate-600 hover:text-red-400 hover:bg-red-400/10
            transition-all opacity-0 group-hover:opacity-100
          "
          title="Delete meeting"
          aria-label={`Delete ${meeting.filename}`}
        >
          <Trash2 size={14} />
        </button>
      </div>
    </article>
  )
}
