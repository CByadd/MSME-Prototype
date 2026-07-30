import { io, Socket } from 'socket.io-client'
import type { TelemetryPacket } from '../types/telemetry'
import { useTelemetryStore } from '../store/telemetryStore'

const BACKEND_URL = (import.meta.env.VITE_BACKEND_URL as string | undefined) ?? 'http://localhost:8000'

class SocketService {
  private socket: Socket | null = null

  connect(): void {
    if (this.socket?.connected) return

    this.socket = io(BACKEND_URL, {
      reconnection:         true,
      reconnectionDelay:    1000,
      reconnectionAttempts: Infinity,
      transports:           ['websocket', 'polling'],
    })

    this.socket.on('connect', () => {
      useTelemetryStore.getState().setConnected(true)
    })

    this.socket.on('disconnect', () => {
      useTelemetryStore.getState().setConnected(false)
    })

    this.socket.on('telemetry', (packet: TelemetryPacket) => {
      useTelemetryStore.getState().setLatest(packet)
    })
  }

  disconnect(): void {
    this.socket?.disconnect()
    this.socket = null
  }
}

/** Singleton socket service — connect() is called once at app boot. */
export const socketService = new SocketService()
