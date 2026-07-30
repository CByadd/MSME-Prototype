# RetroSense AI

A production-quality IoT Retrofit prototype demonstrating Industry 4.0 machine monitoring.

## Architecture

```
Arduino UNO (Sensor Simulator)
        ↓  Serial / USB
Raspberry Pi 4 (FastAPI Edge Gateway)
        ↓  Socket.IO + REST
React Dashboard (Industrial HMI)
```

## Quick Start

See `docs/architecture.md` for full setup instructions.

### Backend (Python 3.11+)
```bash
cd backend
pip install -r requirements.txt
python main.py
```

### Frontend (Node 20+)
```bash
cd frontend
npm install
npm run dev
```

### Firmware
Open `firmware/main.ino` in Arduino IDE, install ArduinoJson v6, upload to Arduino UNO.
