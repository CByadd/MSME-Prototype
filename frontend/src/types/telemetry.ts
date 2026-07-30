/** Mirrors the Python TelemetryPacket + health additions from pipeline.py */
export interface TelemetryPacket {
  machine:           string
  state:             string
  fault:             string
  timestamp:         number
  valid:             boolean
  temperature:       number | null
  rpm:               number | null
  current:           number | null
  vibration:         number | null
  pressure:          number | null
  health_score:      number
  health_penalties:  Record<string, number>
  alerts:            AlertRecord[]
  received_at:       string
}

export interface AlertRecord {
  id?:          number
  created_at?:  string
  machine:      string
  severity:     'INFO' | 'WARNING' | 'CRITICAL'
  description:  string
  acknowledged?: boolean
}

export type MachineType = 'LATHE' | 'CONVEYOR' | 'PUMP' | 'AIR_COMPRESSOR'

export type FaultType =
  | 'HEALTHY'
  | 'BEARING_WEAR'
  | 'MOTOR_OVERLOAD'
  | 'COOLING_FAILURE'
  | 'LOOSE_BELT'
  | 'SENSOR_FAILURE'
  | 'EMERGENCY_STOP'
  | 'POWER_LOSS'

export type MachineState =
  | 'BOOT'
  | 'IDLE'
  | 'STARTING'
  | 'RUNNING'
  | 'STOPPING'
  | 'FAULT'
