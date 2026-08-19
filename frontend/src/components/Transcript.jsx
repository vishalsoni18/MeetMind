import { useState } from 'react'
import { FileText, ChevronDown, ChevronUp, Copy, Check } from 'lucide-react'

/**
 * Expandable transcript viewer.
 * Supports both plain and diarized (speaker-labeled) transcripts.
 *
 * Props:
 *   transcript         — plain transcript string
 *   diarizedTranscript — optional diarized transcript string (with speaker labels)
 */
export default function Transcript({ transcript, diarizedTranscript }) {
  const [expanded, setExpanded] = useState(false)
  const [copied, setCopied]     = useState(false)

  const displayText = diarizedTranscript || transcript
  if (!displayText) return null

  const isDiarized = Boolean(diarizedTranscript)

  const handleCopy = async () => {
    await navigator.clipboard.writeText(displayText)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  // Render diarized transcript with speaker color coding
  const renderDiarized = () => {
    const speakerColors = [
      'text-brand-300',
      'text-emerald-300',
      'text-purple-300',
      'text-amber-300',
      'text-cyan-300',
    ]
    const speakerMap = {}
    let colorIdx = 0

    return displayText.split('\n').map((line, idx) => {
      // Match patterns like "[00:02] Speaker 1: text" or "Speaker 1: text"
      const timestampMatch = line.match(/^(\[\d{2}:\d{2}\])\s*(Speaker\s+\w+|[\w\s]+?):\s*(.*)/)
      const noTimestampMatch = line.match(/^(Speaker\s+\w+|[\w\s]+?):\s*(.*)/)

      const match = timestampMatch || noTimestampMatch

      if (match) {
        const timestamp  = timestampMatch ? match[1] : null
        const speaker    = timestampMatch ? match[2] : match[1]
        const text       = timestampMatch ? match[3] : match[2]

        if (!(speaker in speakerMap)) {
          speakerMap[speaker] = speakerColors[colorIdx % speakerColors.length]
          colorIdx++
        }
        const color = speakerMap[speaker]

        return (
          <div key={idx} className="mb-3">
            <div className="flex items-center gap-2 mb-1">
              {timestamp && (
                <span className="text-xs text-slate-600 font-mono">{timestamp}</span>
              )}
              <span className={`text-xs font-semibold uppercase tracking-wider ${color}`}>
                {speaker}
              </span>
            </div>
            <p className="text-slate-300 text-sm leading-relaxed pl-1">{text}</p>
          </div>
        )
      }

      // Plain line
      return line.trim()
        ? <p key={idx} className="text-slate-300 text-sm leading-relaxed mb-2">{line}</p>
        : <div key={idx} className="h-2" />
    })
  }

  const PREVIEW_CHARS = 400
  const isLong = displayText.length > PREVIEW_CHARS

  return (
    <section id="section-transcript" className="glass-card p-6 animate-slide-up">
      <div className="flex items-center gap-2.5 mb-4">
        <div className="w-8 h-8 rounded-lg bg-slate-600/30 flex items-center justify-center">
          <FileText size={16} className="text-slate-400" />
        </div>
        <h2 className="text-base font-semibold text-slate-100">Transcript</h2>
        {isDiarized && (
          <span className="text-xs bg-brand-600/20 text-brand-300 border border-brand-500/30 px-2 py-0.5 rounded-full ml-1">
            Speaker labels
          </span>
        )}
        <button
          id="copy-transcript-btn"
          onClick={handleCopy}
          className="ml-auto flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-200 transition-colors px-2.5 py-1.5 rounded-lg hover:bg-white/5"
          title="Copy transcript"
        >
          {copied ? <Check size={13} className="text-emerald-400" /> : <Copy size={13} />}
          {copied ? 'Copied' : 'Copy'}
        </button>
      </div>

      {/* Transcript body */}
      <div className={`relative overflow-hidden transition-all duration-500 ${expanded ? 'max-h-none' : 'max-h-48'}`}>
        <div className="text-sm font-mono leading-relaxed bg-surface-900/50 rounded-xl p-4 border border-white/5">
          {isDiarized ? renderDiarized() : (
            <p className="text-slate-300 whitespace-pre-wrap">{displayText}</p>
          )}
        </div>
        {!expanded && isLong && (
          <div className="absolute bottom-0 left-0 right-0 h-16 bg-gradient-to-t from-surface-800/90 to-transparent rounded-b-xl" />
        )}
      </div>

      {isLong && (
        <button
          id="transcript-expand-btn"
          onClick={() => setExpanded(e => !e)}
          className="mt-3 flex items-center gap-1.5 text-xs text-brand-400 hover:text-brand-300 transition-colors mx-auto"
        >
          {expanded ? <><ChevronUp size={14} /> Show less</> : <><ChevronDown size={14} /> Show full transcript</>}
        </button>
      )}
    </section>
  )
}
