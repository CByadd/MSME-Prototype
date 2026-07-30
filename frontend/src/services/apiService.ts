import type { AlertRecord, MachineType, FaultType } from '../types/telemetry'

const BASE = (import.meta.env.VITE_BACKEND_URL as string | undefined) ?? 'http://localhost:8000'

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`)
  if (!res.ok) throw new Error(`GET ${path} failed: ${res.status}`)
  return res.json() as Promise<T>
}

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body:    JSON.stringify(body),
  })
  if (!res.ok) throw new Error(`POST ${path} failed: ${res.status}`)
  return res.json() as Promise<T>
}

export const api = {
  getTelemetry:     (limit = 60)              => get<object[]>(`/api/telemetry?limit=${limit}`),
  getAlerts:        (limit = 100, offset = 0) => get<AlertRecord[]>(`/api/alerts?limit=${limit}&offset=${offset}`),
  getHealthHistory: (machine: string, hours = 1) =>
    get<{ score: number; recorded_at: string; penalties: string }[]>(
      `/api/health-history?machine=${machine}&hours=${hours}`
    ),
  setMachine: (machine: MachineType) => post('/api/command', { cmd: 'SET_MACHINE', machine }),
  setFault:   (fault: FaultType)     => post('/api/command', { cmd: 'SET_FAULT', fault }),
  resetFault: ()                     => post('/api/command', { cmd: 'RESET_FAULT' }),
}
