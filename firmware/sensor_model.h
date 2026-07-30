#pragma once
#include <Arduino.h>
#include "machine_profiles.h"
#include "fault_profiles.h"
#include "state_machine.h"

/**
 * Box-Muller transform: produces approximate Gaussian noise.
 * Returns a value scaled by sigma.
 */
static float gaussianNoise(float sigma) {
    float u1 = (float)random(1, 10000) / 10000.0f;
    float u2 = (float)random(1, 10000) / 10000.0f;
    return sigma * sqrtf(-2.0f * logf(u1)) * cosf(2.0f * PI * u2);
}

/** Per-state sensor multipliers (applied against base profile values). */
struct StateMultipliers {
    float tempMult;
    float rpmMult;
    float currentMult;
    float vibMult;
    float presMult;
};

// Indexed by MachineState enum
static const StateMultipliers STATE_MULT[] = {
    // BOOT
    { 0.90f, 0.00f, 0.10f, 0.50f, 0.90f },
    // IDLE
    { 0.92f, 0.00f, 0.20f, 0.60f, 0.92f },
    // STARTING
    { 0.95f, 0.60f, 0.70f, 0.80f, 0.95f },
    // RUNNING
    { 1.00f, 1.00f, 1.00f, 1.00f, 1.00f },
    // STOPPING
    { 0.97f, 0.30f, 0.50f, 0.70f, 0.97f },
    // FAULT
    { 1.10f, 0.00f, 0.30f, 1.20f, 1.10f },
};

struct SensorReadings {
    float temperature;
    float rpm;
    float current;
    float vibration;
    float pressure;
    bool  valid;

    // Accumulated drift (grows each tick while fault is active)
    float dTemp, dRpm, dCurrent, dVibration, dPressure;

    void reset() {
        dTemp = dRpm = dCurrent = dVibration = dPressure = 0.0f;
        valid = true;
    }

    /**
     * Compute one tick of sensor readings.
     * Formula: base × state_multiplier + accumulated_drift + gaussian_noise
     */
    void tick(const StateMachine& sm) {
        const MachineProfile&  prof  = PROFILES[(int)sm.machine];
        const StateMultipliers& soff = STATE_MULT[(int)sm.state];
        const FaultDrift&      fd    = FAULT_DRIFTS[(int)sm.fault];

        // Accumulate fault drift each second
        dTemp      += fd.tempDrift;
        dRpm       += fd.rpmDrift;
        dCurrent   += fd.currentDrift;
        dVibration += fd.vibrationDrift;
        dPressure  += fd.pressureDrift;

        // Clamp accumulated drift to physical limits
        dTemp      = constrain(dTemp,      -20.0f,  80.0f);
        dRpm       = constrain(dRpm,      -900.0f, 300.0f);
        dCurrent   = constrain(dCurrent,   -6.0f,  10.0f);
        dVibration = constrain(dVibration, -0.1f,   2.0f);
        dPressure  = constrain(dPressure,  -3.0f,   6.0f);

        if (fd.invalidSensor) {
            valid = false;
            temperature = rpm = current = vibration = pressure = -1.0f;
            return;
        }
        valid = true;

        // LOOSE_BELT: sinusoidal RPM fluctuation
        float rpmFluctuation = 0.0f;
        if (sm.fault == LOOSE_BELT) {
            rpmFluctuation = 30.0f * sinf((float)millis() / 800.0f);
        }

        temperature = prof.baseTemp       * soff.tempMult    + dTemp      + gaussianNoise(0.30f);
        rpm         = prof.baseRPM        * soff.rpmMult     + dRpm       + rpmFluctuation + gaussianNoise(5.0f);
        current     = prof.baseCurrent    * soff.currentMult + dCurrent   + gaussianNoise(0.05f);
        vibration   = prof.baseVibration  * soff.vibMult     + dVibration + gaussianNoise(0.005f);
        pressure    = prof.basePressure   * soff.presMult    + dPressure  + gaussianNoise(0.02f);

        // Physical constraints — sensors cannot read negative
        rpm       = max(0.0f, rpm);
        current   = max(0.0f, current);
        vibration = max(0.0f, vibration);
        pressure  = max(0.0f, pressure);
    }
};
