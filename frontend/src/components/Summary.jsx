import { Sparkles } from 'lucide-react'

/**
 * Executive summary section.
 *
 * Props:
 *   text — the summary string
 */
export default function Summary({ text }) {
  if (!text) return null

  return (
    <section id="section-summary" className="glass-card p-6 animate-slide-up">
      <div className="flex items-center gap-2.5 mb-4">
        <div className="w-8 h-8 rounded-lg bg-brand-600/20 flex items-center justify-center">
          <Sparkles size={16} className="text-brand-400" />
        </div>
        <h2 className="text-base font-semibold text-slate-100">Executive Summary</h2>
      </div>
      <p className="text-slate-300 leading-relaxed text-sm">{text}</p>
    </section>
  )
}
