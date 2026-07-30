import { useConnectionStatus } from '../hooks/useTelemetry'
import { clsx } from 'clsx'

interface TopBarProps {
  title: string
}

export function TopBar({ title }: TopBarProps) {
  const connected = useConnectionStatus()
  return (
    <header className="h-12 bg-white border-b border-surface-200 flex items-center px-6 gap-4 shrink-0">
      <h1 className="text-sm font-semibold text-gray-700 flex-1">{title}</h1>
      <div
        className={clsx(
          'flex items-center gap-1.5 text-xs font-medium',
          connected ? 'text-green-600' : 'text-red-600'
        )}
      >
        <span
          className={clsx(
            'w-2 h-2 rounded-full',
            connected ? 'bg-green-500 animate-pulse' : 'bg-red-500'
          )}
        />
        {connected ? 'Live' : 'Disconnected'}
      </div>
    </header>
  )
}
