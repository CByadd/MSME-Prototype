import { create } from 'zustand'
import type { TelemetryPacket, AlertRecord } from '../types/telemetry'

const HISTORY_MAX = 120 // 2 minutes at 1 Hz

interface TelemetryState {
  latest:    TelemetryPacket | null
  history:   TelemetryPacket[]
  alerts:    AlertRecord[]
  connected: boolean
  setLatest:    (packet: TelemetryPacket) => void
  setConnected: (v: boolean) => void
}

export const useTelemetryStore = create<TelemetryState>((set) => ({
  latest:    null,
  history:   [],
  alerts:    [],
  connected: false,

  setLatest: (packet) =>
    set((state) => ({
      latest:  packet,
      history: [...state.history.slice(-(HISTORY_MAX - 1)), packet],
      alerts:  packet.alerts?.length
        ? [...state.alerts.slice(-199), ...packet.alerts]
        : state.alerts,
    })),

  setConnected: (connected) => set({ connected }),
}))
