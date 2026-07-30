import { useState } from 'react'
import { api }          from '../services/apiService'
import { useLatestTelemetry, useConnectionStatus } from '../hooks/useTelemetry'
import { StatusBadge }  from '../components/StatusBadge'
import { SectionHeader } from '../components/SectionHeader'
import type { MachineType, FaultType } from '../types/telemetry'

const MACHINES: MachineType[] = ['LATHE', 'CONVEYOR', 'PUMP', 'AIR_COMPRESSOR']
const FAULTS: FaultType[] = [
  'HEALTHY', 'BEARING_WEAR', 'MOTOR_OVERLOAD', 'COOLING_FAILURE',
  'LOOSE_BELT', 'SENSOR_FAILURE', 'EMERGENCY_STOP', 'POWER_LOSS',
]

export function SettingsPage() {
  const latest    = useLatestTelemetry()
  const connected = useConnectionStatus()
  const [busy, setBusy] = useState(false)
  const [msg,  setMsg]  = useState('')

  async function handleMachine(m: MachineType) {
    setBusy(true); setMsg('')
    try { await api.setMachine(m); setMsg(`Switched to ${m}`) }
    catch { setMsg('Command failed') }
    finally { setBusy(false) }
  }

  async function handleFault(f: FaultType) {
    setBusy(true); setMsg('')
    try {
      if (f === 'HEALTHY') await api.resetFault()
      else await api.setFault(f)
      setMsg(f === 'HEALTHY' ? 'Fault cleared' : `Fault injected: ${f}`)
    } catch { setMsg('Command failed') }
    finally { setBusy(false) }
  }

  return (
    <div className="space-y-6 max-w-2xl">
      <SectionHeader title="Gateway Settings" subtitle="Configure serial connection and machine profile" />

      {/* Connection Status */}
      <div className="card">
        <div className="card-header"><span className="text-sm font-semibold text-gray-700">Connection Status</span></div>
        <div className="card-body space-y-2 text-sm">
          <div className="flex items-center justify-between">
            <span className="text-gray-500">Socket.IO</span>
            <StatusBadge value={connected ? 'Connected' : 'Disconnected'} variant="connection" />
          </div>
          <div className="flex items-center justify-between">
            <span className="text-gray-500">Serial Mode</span>
            <span className="font-mono text-gray-700">Mock (Development)</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-gray-500">Baud Rate</span>
            <span className="font-mono text-gray-700">9600</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-gray-500">Sampling Interval</span>
            <span className="font-mono text-gray-700">1 s</span>
          </div>
        </div>
      </div>

      {/* Machine Profile */}
      <div className="card">
        <div className="card-header">
          <span className="text-sm font-semibold text-gray-700">Machine Profile</span>
          {latest && <StatusBadge value={latest.machine} variant="machine-state" />}
        </div>
        <div className="card-body">
          <p className="text-xs text-gray-500 mb-3">Switch the active machine profile. Telemetry will update immediately.</p>
          <div className="grid grid-cols-2 gap-2">
            {MACHINES.map(m => (
              <button key={m}
                onClick={() => handleMachine(m)}
                disabled={busy || latest?.machine === m}
                className="px-4 py-2 border border-surface-200 rounded text-sm font-medium
                           hover:bg-surface-50 disabled:opacity-40 disabled:cursor-not-allowed
                           transition-colors text-left"
              >
                {m.replace(/_/g, ' ')}
                {latest?.machine === m && <span className="ml-2 text-xs text-brand-500">(active)</span>}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Fault Injection */}
      <div className="card">
        <div className="card-header">
          <span className="text-sm font-semibold text-gray-700">Fault Injection</span>
          {latest && <StatusBadge value={latest.fault} variant="fault" />}
        </div>
        <div className="card-body">
          <p className="text-xs text-gray-500 mb-3">Inject a fault into the active machine. Faults evolve gradually over time.</p>
          <div className="grid grid-cols-2 gap-2">
            {FAULTS.map(f => (
              <button key={f}
                onClick={() => handleFault(f)}
                disabled={busy}
                className="px-4 py-2 border border-surface-200 rounded text-sm font-medium
                           hover:bg-surface-50 disabled:opacity-40 disabled:cursor-not-allowed
                           transition-colors text-left"
              >
                {f === 'HEALTHY' ? '✓ Clear Fault' : f.replace(/_/g, ' ')}
              </button>
            ))}
          </div>
          {msg && <p className="mt-3 text-xs font-medium text-brand-600">{msg}</p>}
        </div>
      </div>
    </div>
  )
}
