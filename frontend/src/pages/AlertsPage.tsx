import { useAlerts } from '../hooks/useTelemetry'
import { useTelemetryStore } from '../store/telemetryStore'
import { StatusBadge }  from '../components/StatusBadge'
import { SectionHeader } from '../components/SectionHeader'
import { BellRing } from 'lucide-react'
import type { AlertRecord } from '../types/telemetry'

export function AlertsPage() {
  const { data: fetchedAlerts = [], isLoading } = useAlerts()
  const liveAlerts = useTelemetryStore((s) => s.alerts)

  const allAlerts: AlertRecord[] = [
    ...liveAlerts.filter(a => !a.id),
    ...fetchedAlerts,
  ].slice(0, 200)

  if (isLoading) return <div className="text-gray-400 text-sm mt-10 text-center">Loading alerts…</div>

  return (
    <div className="space-y-4">
      <SectionHeader title="Alert Log" subtitle="Machine fault and health alerts" />

      {allAlerts.length === 0 ? (
        <div className="card p-10 flex flex-col items-center gap-3 text-gray-400">
          <BellRing size={32} className="text-gray-300" />
          <p className="text-sm">No alerts recorded. System operating normally.</p>
        </div>
      ) : (
        <div className="card overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-surface-50 border-b border-surface-200 text-xs text-gray-500 uppercase">
                <th className="px-4 py-2 text-left font-medium">Severity</th>
                <th className="px-4 py-2 text-left font-medium">Timestamp</th>
                <th className="px-4 py-2 text-left font-medium">Machine</th>
                <th className="px-4 py-2 text-left font-medium">Description</th>
              </tr>
            </thead>
            <tbody>
              {allAlerts.map((alert, idx) => (
                <tr key={alert.id ?? idx} className="border-b border-surface-100 hover:bg-surface-50 transition-colors">
                  <td className="px-4 py-2.5">
                    <StatusBadge value={alert.severity} variant="severity" />
                  </td>
                  <td className="px-4 py-2.5 text-gray-500 font-mono text-xs">
                    {alert.created_at ? new Date(alert.created_at).toLocaleString() : 'Live'}
                  </td>
                  <td className="px-4 py-2.5 font-medium">{alert.machine}</td>
                  <td className="px-4 py-2.5 text-gray-600">{alert.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
