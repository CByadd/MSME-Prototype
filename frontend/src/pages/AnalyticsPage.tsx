import { useTelemetryHistory, useHealthHistory, useLatestTelemetry } from '../hooks/useTelemetry'
import { SectionHeader } from '../components/SectionHeader'
import { KpiCard }       from '../components/KpiCard'
import {
  AreaChart, Area, LineChart, Line,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from 'recharts'

function avg(arr: (number | null)[]): number {
  const valid = arr.filter((v): v is number => v !== null)
  return valid.length ? valid.reduce((a, b) => a + b, 0) / valid.length : 0
}

export function AnalyticsPage() {
  const latest  = useLatestTelemetry()
  const history = useTelemetryHistory()
  const { data: healthHistory = [] } = useHealthHistory(latest?.machine ?? 'LATHE')

  if (!latest || history.length === 0) {
    return <div className="text-gray-400 text-sm mt-10 text-center">Collecting data…</div>
  }

  const avgTemp    = avg(history.map(p => p.temperature))
  const avgCurrent = avg(history.map(p => p.current))
  const runningCount = history.filter(p => p.state === 'RUNNING').length
  const idleCount    = history.filter(p => p.state !== 'RUNNING').length

  const rpmData  = history.map((p, i) => ({ t: i, rpm: p.rpm }))
  const vibData  = history.map((p, i) => ({ t: i, vibration: p.vibration }))
  const healthData = (healthHistory as { score: number; recorded_at: string }[])
    .map((r, i) => ({ t: i, score: r.score }))

  return (
    <div className="space-y-6">
      <SectionHeader title="Engineering Analytics" subtitle="Computed from historical telemetry" />

      {/* Summary KPIs */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <KpiCard label="Avg Temperature" value={avgTemp.toFixed(1)} unit="°C" status={avgTemp > 60 ? 'warning' : 'ok'} />
        <KpiCard label="Avg Current"     value={avgCurrent.toFixed(2)} unit="A" />
        <KpiCard label="Running Samples" value={runningCount} subtext={`${((runningCount / history.length) * 100).toFixed(0)}% uptime`} status="ok" />
        <KpiCard label="Non-Running"     value={idleCount} subtext={`${((idleCount / history.length) * 100).toFixed(0)}% idle/other`} />
      </div>

      {/* RPM Trend */}
      <div className="card">
        <div className="card-header"><span className="text-sm font-semibold text-gray-700">RPM Trend</span></div>
        <div className="card-body">
          <ResponsiveContainer width="100%" height={200}>
            <AreaChart data={rpmData} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
              <defs>
                <linearGradient id="rpmGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3b62d9" stopOpacity={0.15} />
                  <stop offset="95%" stopColor="#3b62d9" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f2f5" />
              <XAxis dataKey="t" tick={{ fontSize: 10 }} tickLine={false} />
              <YAxis tick={{ fontSize: 10 }} tickLine={false} />
              <Tooltip contentStyle={{ fontSize: 11 }} />
              <Area type="monotone" dataKey="rpm" stroke="#3b62d9" fill="url(#rpmGrad)" dot={false} strokeWidth={1.5} isAnimationActive={false} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Vibration Trend */}
      <div className="card">
        <div className="card-header"><span className="text-sm font-semibold text-gray-700">Vibration Trend</span></div>
        <div className="card-body">
          <ResponsiveContainer width="100%" height={180}>
            <LineChart data={vibData} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f2f5" />
              <XAxis dataKey="t" tick={{ fontSize: 10 }} tickLine={false} />
              <YAxis tick={{ fontSize: 10 }} tickLine={false} />
              <Tooltip contentStyle={{ fontSize: 11 }} formatter={(v: any) => [`${(v as number)?.toFixed(4)} mm/s²`, 'Vibration']} />
              <Line type="monotone" dataKey="vibration" stroke="#8b5cf6" dot={false} strokeWidth={1.5} isAnimationActive={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Health History */}
      {healthData.length > 0 && (
        <div className="card">
          <div className="card-header"><span className="text-sm font-semibold text-gray-700">Health Score History</span></div>
          <div className="card-body">
            <ResponsiveContainer width="100%" height={180}>
              <AreaChart data={healthData} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="healthGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#16a34a" stopOpacity={0.15} />
                    <stop offset="95%" stopColor="#16a34a" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f2f5" />
                <XAxis dataKey="t" tick={{ fontSize: 10 }} tickLine={false} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 10 }} tickLine={false} />
                <Tooltip contentStyle={{ fontSize: 11 }} formatter={(v: any) => [`${(v as number)?.toFixed(1)}`, 'Health Score']} />
                <Area type="monotone" dataKey="score" stroke="#16a34a" fill="url(#healthGrad)" dot={false} strokeWidth={1.5} isAnimationActive={false} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  )
}
