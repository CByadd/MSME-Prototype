import { Thermometer, Zap, Gauge, Activity } from 'lucide-react'
import { KpiCard }        from '../components/KpiCard'
import { HealthGauge }    from '../components/HealthGauge'
import { StatusBadge }    from '../components/StatusBadge'
import { SparklineChart } from '../components/SparklineChart'
import { SectionHeader }  from '../components/SectionHeader'
import { useLatestTelemetry, useTelemetryHistory, useConnectionStatus } from '../hooks/useTelemetry'

function tempStatus(t: number | null): 'ok' | 'warning' | 'critical' | 'idle' {
  if (t === null) return 'idle'
  if (t > 75)    return 'critical'
  if (t > 60)    return 'warning'
  return 'ok'
}

export function OverviewPage() {
  const latest    = useLatestTelemetry()
  const history   = useTelemetryHistory()
  const connected = useConnectionStatus()

  if (!latest) {
    return (
      <div className="flex items-center justify-center h-64 text-gray-400 text-sm">
        {connected ? 'Waiting for first telemetry packet…' : 'Connecting to gateway…'}
      </div>
    )
  }

  const lastUpdate = new Date(latest.received_at).toLocaleTimeString()

  return (
    <div className="space-y-6">
      {/* Status Row */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="card p-4 flex flex-col gap-2 col-span-2 md:col-span-1">
          <span className="kpi-label">Connection</span>
          <StatusBadge value={connected ? 'Connected' : 'Disconnected'} variant="connection" />
          <p className="text-xs text-gray-400 mt-1">Last update: {lastUpdate}</p>
        </div>
        <div className="card p-4 flex flex-col gap-2">
          <span className="kpi-label">Machine</span>
          <span className="text-lg font-bold font-mono text-gray-800">{latest.machine}</span>
          <StatusBadge value={latest.state} variant="machine-state" />
        </div>
        <div className="card p-4 flex flex-col gap-2">
          <span className="kpi-label">Active Fault</span>
          <StatusBadge value={latest.fault} variant="fault" />
        </div>
        <div className="card p-4 flex items-center justify-center">
          <HealthGauge score={latest.health_score} />
        </div>
      </div>

      {/* KPI Cards */}
      <div>
        <SectionHeader title="Live Sensor Readings" subtitle="Updated every second from edge gateway" />
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <KpiCard
            label="Temperature" value={latest.temperature?.toFixed(1) ?? '—'} unit="°C"
            icon={<Thermometer size={16} />} status={tempStatus(latest.temperature)}
          />
          <KpiCard
            label="RPM" value={latest.rpm?.toFixed(0) ?? '—'}
            icon={<Gauge size={16} />}
            status={latest.state === 'RUNNING' ? 'ok' : 'idle'}
          />
          <KpiCard
            label="Current" value={latest.current?.toFixed(2) ?? '—'} unit="A"
            icon={<Zap size={16} />}
            status={(latest.current ?? 0) > 8 ? 'warning' : 'ok'}
          />
          <KpiCard
            label="Vibration" value={latest.vibration?.toFixed(3) ?? '—'} unit="mm/s²"
            icon={<Activity size={16} />}
            status={(latest.vibration ?? 0) > 0.5 ? 'warning' : 'ok'}
          />
        </div>
      </div>

      {/* Live Charts */}
      <div>
        <SectionHeader title="Live Trends" subtitle="Last 2 minutes" />
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[
            { key: 'temperature', label: 'Temperature (°C)',  color: '#ef4444' },
            { key: 'rpm',         label: 'RPM',               color: '#3b62d9' },
            { key: 'current',     label: 'Current (A)',        color: '#f59e0b' },
            { key: 'vibration',   label: 'Vibration (mm/s²)', color: '#8b5cf6' },
          ].map(({ key, label, color }) => (
            <div key={key} className="card">
              <div className="card-header">
                <span className="text-xs font-medium text-gray-600">{label}</span>
              </div>
              <div className="p-3">
                <SparklineChart data={history as any[]} dataKey={key} color={color} />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
