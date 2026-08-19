import { Gavel } from 'lucide-react'

/**
 * Key Decisions section.
 *
 * Props:
 *   decisions — string[]
 */
export default function Decisions({ decisions = [] }) {
  if (!decisions.length) return null

  return (
    <section id="section-decisions" className="glass-card p-6 animate-slide-up">
      <div className="flex items-center gap-2.5 mb-4">
        <div className="w-8 h-8 rounded-lg bg-purple-600/20 flex items-center justify-center">
          <Gavel size={16} className="text-purple-400" />
        </div>
        <h2 className="text-base font-semibold text-slate-100">Key Decisions</h2>
        <span className="ml-auto text-xs text-slate-500 bg-surface-700 px-2 py-0.5 rounded-full">
          {decisions.length}
        </span>
      </div>
      <ul className="space-y-2">
        {decisions.map((decision, idx) => (
          <li key={idx} className="flex items-start gap-3 text-sm text-slate-300">
            <span className="shrink-0 w-5 h-5 rounded-full bg-purple-600/20 text-purple-400 flex items-center justify-center text-xs font-bold mt-0.5">
              {idx + 1}
            </span>
            {decision}
          </li>
        ))}
      </ul>
    </section>
  )
}
