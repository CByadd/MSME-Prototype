# RetroSense AI — Architecture

## Data Flow

```
1. Arduino firmware transmits JSON telemetry at 1 Hz over UART (9600 baud)
2. FastAPI SerialReader reads bytes, decodes JSON
3. MachineProcessor validates & normalises the packet
4. HealthEngine computes a 0–100 score
5. AlertEngine checks thresholds and writes alerts
6. SQLite stores telemetry, health, alerts, machine_state
7. Socket.IO event `telemetry` is broadcast to all connected dashboard clients
8. React dashboard consumes events and renders charts & KPIs
```

## Commands (Dashboard → Arduino)

| Command | Payload | Effect |
|---------|---------|--------|
| SET_MACHINE | `{"cmd":"SET_MACHINE","machine":"PUMP"}` | Change active machine profile |
| SET_FAULT | `{"cmd":"SET_FAULT","fault":"MOTOR_OVERLOAD"}` | Inject fault |
| RESET_FAULT | `{"cmd":"RESET_FAULT"}` | Clear active fault |

## Machine Profiles

| Profile | Base Temp (°C) | Base RPM | Base Current (A) | Base Vibration (mm/s²) | Base Pressure (bar) |
|---------|---------------|----------|-----------------|----------------------|-------------------|
| LATHE | 42 | 1450 | 5.2 | 0.15 | 1.4 |
| CONVEYOR | 35 | 120 | 3.8 | 0.22 | 0.8 |
| PUMP | 38 | 1800 | 6.1 | 0.18 | 3.2 |
| AIR_COMPRESSOR | 50 | 1200 | 7.5 | 0.25 | 6.5 |

## Health Score Algorithm

```
score = 100 - Σ penalties
penalties:
  high_temperature : linear 0→35 pts between 60°C and 80°C
  high_vibration   : linear 0→30 pts between 0.5 and 1.2 mm/s²
  high_current     : linear 0→25 pts between 8 A and 12 A
  sensor_failure   : 100 pts (score floors at 0)
```

## SQLite Tables

- `telemetry` — every raw packet
- `alerts` — generated alert records
- `health_history` — sampled health scores (every 10 packets)
- `machine_state` — current machine state snapshots

## Setup

### Prerequisites
- Python 3.11+
- Node.js 20+
- Arduino IDE with ArduinoJson v6

### Development (Mock Serial — No Hardware)
```bash
# Terminal 1
cd backend
pip install -r requirements.txt
python main.py          # USE_MOCK_SERIAL=true by default

# Terminal 2
cd frontend
npm install
npm run dev             # http://localhost:5173
```

### Production (Real Arduino)
```bash
export USE_MOCK_SERIAL=false
export SERIAL_PORT=/dev/ttyACM0   # or COM3 on Windows
python main.py
```
