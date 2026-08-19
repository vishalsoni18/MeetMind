import { CheckSquare, User, Calendar, Zap } from 'lucide-react'

const PRIORITY_STYLES = {
  High:   'bg-red-500/15 text-red-400 border-red-500/30',
  Medium: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  Low:    'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
}

function PriorityBadge({ priority }) {
  const normalized = priority?.charAt(0).toUpperCase() + priority?.slice(1).toLowerCase()
  const style = PRIORITY_STYLES[normalized] || PRIORITY_STYLES.Medium
  return (
    <span className={`inline-flex items-center gap-1 text-xs px-2 py-0.5 rounded-full border font-medium ${style}`}>
      <Zap size={10} />
      {normalized}
    </span>
  )
}

/**
 * Action Items table.
 *
 * Props:
 *   items — ActionItem[] { task, owner, deadline, priority }
 */
export default function ActionItems({ items = [] }) {
  if (!items.length) return null

  return (
    <section id="section-action-items" className="glass-card p-6 animate-slide-up">
      <div className="flex items-center gap-2.5 mb-5">
        <div className="w-8 h-8 rounded-lg bg-emerald-600/20 flex items-center justify-center">
          <CheckSquare size={16} className="text-emerald-400" />
        </div>
        <h2 className="text-base font-semibold text-slate-100">Action Items</h2>
        <span className="ml-auto text-xs text-slate-500 bg-surface-700 px-2 py-0.5 rounded-full">
          {items.length}
        </span>
      </div>

      {/* Desktop table */}
      <div className="hidden md:block overflow-x-auto">
        <table className="w-full text-sm border-collapse">
          <thead>
            <tr className="border-b border-white/5">
              <th className="text-left text-xs font-semibold text-slate-500 uppercase tracking-wider pb-3 pr-4">Task</th>
              <th className="text-left text-xs font-semibold text-slate-500 uppercase tracking-wider pb-3 pr-4 w-36">
                <span className="flex items-center gap-1.5"><User size={11} />Owner</span>
              </th>
              <th className="text-left text-xs font-semibold text-slate-500 uppercase tracking-wider pb-3 pr-4 w-32">
                <span className="flex items-center gap-1.5"><Calendar size={11} />Deadline</span>
              </th>
              <th className="text-left text-xs font-semibold text-slate-500 uppercase tracking-wider pb-3 w-24">Priority</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/5">
            {items.map((item, idx) => (
              <tr key={idx} className="hover:bg-white/[0.02] transition-colors">
                <td className="py-3.5 pr-4 text-slate-200">{item.task}</td>
                <td className="py-3.5 pr-4">
                  <span className={`text-xs font-medium px-2 py-1 rounded-lg ${
                    item.owner === 'Unassigned'
                      ? 'text-slate-500 bg-surface-700'
                      : 'text-brand-300 bg-brand-600/20'
                  }`}>
                    {item.owner}
                  </span>
                </td>
                <td className="py-3.5 pr-4 text-slate-400 text-xs">{item.deadline}</td>
                <td className="py-3.5"><PriorityBadge priority={item.priority} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Mobile cards */}
      <div className="md:hidden space-y-3">
        {items.map((item, idx) => (
          <div key={idx} className="bg-surface-700/50 rounded-xl p-4 space-y-2.5">
            <p className="text-slate-200 text-sm font-medium">{item.task}</p>
            <div className="flex flex-wrap gap-2">
              <span className={`text-xs px-2 py-0.5 rounded-lg ${
                item.owner === 'Unassigned' ? 'text-slate-500 bg-surface-700' : 'text-brand-300 bg-brand-600/20'
              }`}>
                👤 {item.owner}
              </span>
              <span className="text-xs text-slate-400 bg-surface-700 px-2 py-0.5 rounded-lg">
                📅 {item.deadline}
              </span>
              <PriorityBadge priority={item.priority} />
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}
