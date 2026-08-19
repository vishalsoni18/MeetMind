import { HelpCircle, AlertTriangle, Tag } from 'lucide-react'

/**
 * Reusable list section for open questions, risks, and key topics.
 *
 * Props:
 *   title   — section heading
 *   items   — string[]
 *   variant — 'question' | 'risk' | 'topic'
 */
export default function InfoSection({ title, items = [], variant = 'topic' }) {
  if (!items.length) return null

  const CONFIG = {
    question: {
      icon:      <HelpCircle size={16} className="text-amber-400" />,
      bg:        'bg-amber-600/20',
      itemBg:    'bg-amber-500/10 border-amber-500/20 text-amber-200',
      dotColor:  'bg-amber-400',
      id:        'section-questions',
    },
    risk: {
      icon:      <AlertTriangle size={16} className="text-red-400" />,
      bg:        'bg-red-600/20',
      itemBg:    'bg-red-500/10 border-red-500/20 text-red-200',
      dotColor:  'bg-red-400',
      id:        'section-risks',
    },
    topic: {
      icon:      <Tag size={16} className="text-cyan-400" />,
      bg:        'bg-cyan-600/20',
      itemBg:    'bg-surface-700 border-white/5 text-slate-300',
      dotColor:  'bg-cyan-400',
      id:        'section-topics',
    },
  }

  const cfg = CONFIG[variant]

  return (
    <section id={cfg.id} className="glass-card p-6 animate-slide-up">
      <div className="flex items-center gap-2.5 mb-4">
        <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${cfg.bg}`}>
          {cfg.icon}
        </div>
        <h2 className="text-base font-semibold text-slate-100">{title}</h2>
        <span className="ml-auto text-xs text-slate-500 bg-surface-700 px-2 py-0.5 rounded-full">
          {items.length}
        </span>
      </div>

      {variant === 'topic' ? (
        /* Topic chips */
        <div className="flex flex-wrap gap-2">
          {items.map((item, idx) => (
            <span
              key={idx}
              className={`inline-flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-full border ${cfg.itemBg}`}
            >
              <span className={`w-1.5 h-1.5 rounded-full ${cfg.dotColor}`} />
              {item}
            </span>
          ))}
        </div>
      ) : (
        /* Bulleted list for questions/risks */
        <ul className="space-y-2">
          {items.map((item, idx) => (
            <li
              key={idx}
              className={`flex items-start gap-3 text-sm px-3 py-2.5 rounded-xl border ${cfg.itemBg}`}
            >
              <span className={`w-1.5 h-1.5 rounded-full mt-1.5 shrink-0 ${cfg.dotColor}`} />
              {item}
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
