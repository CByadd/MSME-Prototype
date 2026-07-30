import type { TelemetryPacket } from '../types/telemetry'

interface SensorTableProps {
  packet: TelemetryPacket
}

const ROWS = [
  { name: 'Temperature', key: 'temperature' as const, unit: '°C',    fmt: (v: number) => v.toFixed(1), threshold: '< 60 °C normal' },
  { name: 'RPM',         key: 'rpm'         as const, unit: 'RPM',   fmt: (v: number) => v.toFixed(0), threshold: 'Profile-dependent' },
  { name: 'Current',     key: 'current'     as const, unit: 'A',     fmt: (v: number) => v.toFixed(2), threshold: '< 8 A normal' },
  { name: 'Vibration',   key: 'vibration'   as const, unit: 'mm/s²', fmt: (v: number) => v.toFixed(3), threshold: '< 0.5 normal' },
  { name: 'Pressure',    key: 'pressure'    as const, unit: 'bar',   fmt: (v: number) => v.toFixed(2), threshold: 'Profile-dependent' },
]

export function SensorTable({ packet }: SensorTableProps) {
  return (
    <table className="w-full text-sm">
      <thead>
        <tr className="border-b border-surface-200 text-xs text-gray-500 uppercase">
          <th className="pb-2 text-left font-medium">Sensor</th>
          <th className="pb-2 text-right font-medium">Value</th>
          <th className="pb-2 text-right font-medium">Unit</th>
          <th className="pb-2 text-right font-medium">Normal Range</th>
        </tr>
      </thead>
      <tbody>
        {ROWS.map(({ name, key, unit, fmt, threshold }) => {
          const raw = packet[key]
          return (
            <tr key={name} className="border-b border-surface-100">
              <td className="py-2.5 font-medium text-gray-700">{name}</td>
              <td className="py-2.5 text-right font-mono font-semibold text-gray-900">
                {raw !== null && raw !== undefined ? fmt(raw) : '—'}
              </td>
              <td className="py-2.5 text-right text-gray-400">{unit}</td>
              <td className="py-2.5 text-right text-gray-400 text-xs">{threshold}</td>
            </tr>
          )
        })}
      </tbody>
    </table>
  )
}
