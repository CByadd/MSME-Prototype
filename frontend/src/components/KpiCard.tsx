import { clsx } from 'clsx'
import type { ReactNode } from 'react'

interface KpiCardProps {
  label:    string
  value:    string | number | null
  unit?:    string
  icon?:    ReactNode
  status?:  'ok' | 'warning' | 'critical' | 'idle'
  subtext?: string
}

const STATUS_BORDER: Record<string, string> = {
  ok:       'border-l-4 border-l-green-500',
  warning:  'border-l-4 border-l-amber-500',
  critical: 'border-l-4 border-l-red-500',
  idle:     'border-l-4 border-l-gray-300',
}

export function KpiCard({ label, value, unit, icon, status = 'idle', subtext }: KpiCardProps) {
  return (
    <div className={clsx('card p-4 flex flex-col gap-2', STATUS_BORDER[status])}>
      <div className="flex items-center justify-between">
        <span className="kpi-label">{label}</span>
        {icon && <span className="text-gray-400">{icon}</span>}
      </div>
      <div className="flex items-end gap-1">
        <span className="kpi-value">{value ?? '—'}</span>
        {unit && <span className="kpi-unit mb-0.5">{unit}</span>}
      </div>
      {subtext && <p className="text-xs text-gray-400">{subtext}</p>}
    </div>
  )
}
