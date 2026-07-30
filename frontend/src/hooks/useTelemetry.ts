import { useQuery } from '@tanstack/react-query'
import { api } from '../services/apiService'
import { useTelemetryStore } from '../store/telemetryStore'

export function useLatestTelemetry() {
  return useTelemetryStore((s) => s.latest)
}

export function useTelemetryHistory() {
  return useTelemetryStore((s) => s.history)
}

export function useConnectionStatus() {
  return useTelemetryStore((s) => s.connected)
}

export function useAlerts() {
  return useQuery({
    queryKey:       ['alerts'],
    queryFn:        () => api.getAlerts(),
    refetchInterval: 5000,
  })
}

export function useHealthHistory(machine: string) {
  return useQuery({
    queryKey:       ['health-history', machine],
    queryFn:        () => api.getHealthHistory(machine, 1),
    refetchInterval: 10000,
  })
}
