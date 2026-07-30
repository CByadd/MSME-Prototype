/**
 * RetroSense AI — Arduino Sensor Simulator
 *
 * Transmits one JSON telemetry packet per second over Serial (9600 baud).
 * Listens for newline-terminated JSON commands: SET_MACHINE, SET_FAULT, RESET_FAULT.
 *
 * Dependencies:
 *   - ArduinoJson v6 (install via Library Manager)
 *
 * Architecture note:
 *   All domain logic lives in the header files.
 *   Replacing this file with a real industrial sensor interface requires
 *   ZERO changes to machine_profiles.h, fault_profiles.h, state_machine.h,
 *   or sensor_model.h.
 */

#include <ArduinoJson.h>
#include "machine_profiles.h"
#include "fault_profiles.h"
#include "state_machine.h"
#include "sensor_model.h"

static StateMachine    sm;
static SensorReadings  sensors;
static unsigned long   lastTransmit = 0;
static unsigned long   tickCount    = 0;
static String          inputBuffer;

// -------------------------------------------------------------------------
// Command Parser
// -------------------------------------------------------------------------

/**
 * Parse a JSON command line received from the host.
 * Supported commands: SET_MACHINE, SET_FAULT, RESET_FAULT
 */
static void parseCommand(const String& line) {
    StaticJsonDocument<128> doc;
    if (deserializeJson(doc, line) != DeserializationError::Ok) return;

    const char* cmd = doc["cmd"] | "";

    if (strcmp(cmd, "SET_MACHINE") == 0) {
        const char* m = doc["machine"] | "";
        for (int i = 0; i < MACHINE_COUNT; i++) {
            if (strcmp(m, PROFILES[i].name) == 0) {
                sm.setMachine((MachineType)i);
                sensors.reset();
                return;
            }
        }

    } else if (strcmp(cmd, "SET_FAULT") == 0) {
        const char* f = doc["fault"] | "";
        for (int i = 0; i < FAULT_COUNT; i++) {
            if (strcmp(f, FAULT_NAMES[i]) == 0) {
                sm.setFault((FaultType)i);
                return;
            }
        }

    } else if (strcmp(cmd, "RESET_FAULT") == 0) {
        sm.resetFault();
        sensors.reset();
    }
}

// -------------------------------------------------------------------------
// Serial Input Reader
// -------------------------------------------------------------------------

static void readSerial() {
    while (Serial.available()) {
        char c = (char)Serial.read();
        if (c == '\n') {
            inputBuffer.trim();
            if (inputBuffer.length() > 0) parseCommand(inputBuffer);
            inputBuffer = "";
        } else {
            inputBuffer += c;
        }
    }
}

// -------------------------------------------------------------------------
// Telemetry Transmitter
// -------------------------------------------------------------------------

static void transmitTelemetry() {
    StaticJsonDocument<256> doc;

    doc["machine"]   = PROFILES[(int)sm.machine].name;
    doc["state"]     = sm.stateName();
    doc["fault"]     = FAULT_NAMES[(int)sm.fault];
    doc["timestamp"] = tickCount;
    doc["valid"]     = sensors.valid;

    if (sensors.valid) {
        doc["temperature"] = serialized(String(sensors.temperature, 1));
        doc["rpm"]         = serialized(String(sensors.rpm, 0));
        doc["current"]     = serialized(String(sensors.current, 2));
        doc["vibration"]   = serialized(String(sensors.vibration, 3));
        doc["pressure"]    = serialized(String(sensors.pressure, 2));
    } else {
        doc["temperature"] = nullptr;
        doc["rpm"]         = nullptr;
        doc["current"]     = nullptr;
        doc["vibration"]   = nullptr;
        doc["pressure"]    = nullptr;
    }

    serializeJson(doc, Serial);
    Serial.println();
    tickCount++;
}

// -------------------------------------------------------------------------
// Arduino Entry Points
// -------------------------------------------------------------------------

void setup() {
    Serial.begin(9600);
    randomSeed(analogRead(A0));
    sm.begin();
    sensors.reset();
}

void loop() {
    readSerial();
    sm.update();

    unsigned long now = millis();
    if (now - lastTransmit >= 1000UL) {
        sensors.tick(sm);
        transmitTelemetry();
        lastTransmit = now;
    }
}
