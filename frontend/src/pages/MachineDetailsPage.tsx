import { useLatestTelemetry, useTelemetryHistory } from '../hooks/useTelemetry'
import { StatusBadge }   from '../components/StatusBadge'
import { SensorTable }   from '../components/SensorTable'
import { SectionHeader } from '../components/SectionHeader'
import { HealthGauge }   from '../components/HealthGauge'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ResponsiveContainer,
} from 'recharts'

export function MachineDetailsPage() {
  const latest  = useLatestTelemetry()
  const history = useTelemetryHistory()

  if (!latest) {
    return (
      <div className="text-gray-400 text-sm mt-10 text-center">
        Waiting for telemetry data…
      </div>
    )
  }

  const chartData = history.map((p, i) => ({
    t:           i,
    temperature: p.temperature,
    current:     p.current,
    vibration:   p.vibration !== null ? +(p.vibration * 100).toFixed(3) : null,
  }))

  return (
    <div className="space-y-6">
      {/* Machine Info + Health */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="card col-span-2">
          <div className="card-header">
            <span className="text-sm font-semibold text-gray-700">Machine Information</span>
            <StatusBadge value={latest.state} variant="machine-state" />
          </div>
          <div className="card-body grid grid-cols-2 gap-4 text-sm">
            {[
              ['Machine Profile', latest.machine],
              ['Current State',   latest.state],
              ['Active Fault',    latest.fault],
              ['Sensor Valid',    latest.valid ? 'Yes' : 'No'],
              ['Tick Count',      String(latest.timestamp)],
              ['Last Updated',    new Date(latest.received_at).toLocaleTimeString()],
            ].map(([label, value]) => (
              <div key={label} className="flex flex-col gap-0.5">
                <span className="text-xs text-gray-400 uppercase tracking-wide">{label}</span>
                <span className="font-medium text-gray-800 font-mono text-sm">{value}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card p-4 flex flex-col items-center justify-center gap-3">
          <HealthGauge score={latest.health_score} />
          {Object.entries(latest.health_penalties).length > 0 && (
            <div className="w-full space-y-1 mt-2">
              {Object.entries(latest.health_penalties).map(([k, v]) => (
                <div key={k} className="flex justify-between text-xs text-gray-500">
                  <span>{k.replace(/_/g, ' ')}</span>
                  <span className="text-red-500 font-mono font-semibold">-{v}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Sensor Table */}
      <div className="card">
        <div className="card-header">
          <span className="text-sm font-semibold text-gray-700">Sensor Readings</span>
          <StatusBadge value={latest.fault} variant="fault" />
        </div>
        <div className="card-body">
          <SensorTable packet={latest} />
        </div>
      </div>

      {/* Historical Chart */}
      <div className="card">
        <div className="card-header">
          <span className="text-sm font-semibold text-gray-700">Historical Trends</span>
          <span className="text-xs text-gray-400">Last {history.length} samples</span>
        </div>
        <div className="card-body">
          <ResponsiveContainer width="100%" height={240}>
            <LineChart data={chartData} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f2f5" />
              <XAxis dataKey="t" tick={{ fontSize: 10 }} tickLine={false} />
              <YAxis tick={{ fontSize: 10 }} tickLine={false} />
              <Tooltip contentStyle={{ fontSize: 11 }} />
              <Legend wrapperStyle={{ fontSize: 11 }} />
              <Line type="monotone" dataKey="temperature" stroke="#ef4444" dot={false} strokeWidth={1.5} name="Temp (°C)" isAnimationActive={false} />
              <Line type="monotone" dataKey="current"     stroke="#f59e0b" dot={false} strokeWidth={1.5} name="Current (A)" isAnimationActive={false} />
              <Line type="monotone" dataKey="vibration"   stroke="#8b5cf6" dot={false} strokeWidth={1.5} name="Vib ×100" isAnimationActive={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}
