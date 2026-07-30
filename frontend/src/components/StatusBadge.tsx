import { clsx } from 'clsx'

interface StatusBadgeProps {
  value:   string
  variant: 'machine-state' | 'fault' | 'severity' | 'connection'
}

function classForMachineState(v: string): string {
  if (v === 'RUNNING')  return 'badge-ok'
  if (v === 'FAULT')    return 'badge-critical'
  if (v === 'STARTING') return 'badge-warning'
  return 'badge-idle'
}

function classForFault(v: string): string {
  return v === 'HEALTHY' ? 'badge-ok' : 'badge-critical'
}

function classForSeverity(v: string): string {
  if (v === 'CRITICAL') return 'badge-critical'
  if (v === 'WARNING')  return 'badge-warning'
  return 'badge-idle'
}

function classForConnection(v: string): string {
  return v === 'Connected' ? 'badge-ok' : 'badge-critical'
}

export function StatusBadge({ value, variant }: StatusBadgeProps) {
  const cls =
    variant === 'machine-state' ? classForMachineState(value)
    : variant === 'fault'       ? classForFault(value)
    : variant === 'severity'    ? classForSeverity(value)
    : classForConnection(value)

  return <span className={clsx('badge', cls)}>{value.replace(/_/g, ' ')}</span>
}
