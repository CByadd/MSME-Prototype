#pragma once
#include <Arduino.h>

/**
 * Base sensor profile for each machine type.
 * All values represent the RUNNING state nominal readings.
 */
struct MachineProfile {
    const char* name;
    float baseTemp;       // °C
    float baseRPM;        // RPM
    float baseCurrent;    // Amperes
    float baseVibration;  // mm/s²
    float basePressure;   // bar
};

enum MachineType {
    LATHE = 0,
    CONVEYOR,
    PUMP,
    AIR_COMPRESSOR,
    MACHINE_COUNT
};

static const MachineProfile PROFILES[MACHINE_COUNT] = {
    { "LATHE",          42.0f, 1450.0f, 5.2f, 0.15f, 1.4f },
    { "CONVEYOR",       35.0f,  120.0f, 3.8f, 0.22f, 0.8f },
    { "PUMP",           38.0f, 1800.0f, 6.1f, 0.18f, 3.2f },
    { "AIR_COMPRESSOR", 50.0f, 1200.0f, 7.5f, 0.25f, 6.5f },
};
