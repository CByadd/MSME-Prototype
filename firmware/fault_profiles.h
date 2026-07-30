#pragma once

/**
 * Fault drift applied per second while a fault is active.
 * Values are additive deltas to sensor readings.
 */
struct FaultDrift {
    float tempDrift;       // °C/s
    float rpmDrift;        // RPM/s
    float currentDrift;    // A/s
    float vibrationDrift;  // mm/s² per second
    float pressureDrift;   // bar/s
    bool  invalidSensor;   // Trigger sensor failure mode
    bool  emergencyStop;   // Immediate halt
};

enum FaultType {
    HEALTHY = 0,
    BEARING_WEAR,
    MOTOR_OVERLOAD,
    COOLING_FAILURE,
    LOOSE_BELT,
    SENSOR_FAILURE,
    EMERGENCY_STOP,
    POWER_LOSS,
    FAULT_COUNT
};

static const char* FAULT_NAMES[FAULT_COUNT] = {
    "HEALTHY", "BEARING_WEAR", "MOTOR_OVERLOAD",
    "COOLING_FAILURE", "LOOSE_BELT", "SENSOR_FAILURE",
    "EMERGENCY_STOP", "POWER_LOSS"
};

//                              temp    rpm    curr   vib     press  inv    estop
static const FaultDrift FAULT_DRIFTS[FAULT_COUNT] = {
    {  0.00f,   0.0f,  0.00f,  0.000f,  0.00f, false, false }, // HEALTHY
    {  0.05f,  -0.5f,  0.02f,  0.010f, -0.01f, false, false }, // BEARING_WEAR
    {  0.08f,   0.0f,  0.10f,  0.005f,  0.00f, false, false }, // MOTOR_OVERLOAD
    {  0.15f,   0.0f,  0.02f,  0.000f,  0.00f, false, false }, // COOLING_FAILURE
    {  0.01f,  -2.0f,  0.01f,  0.020f,  0.00f, false, false }, // LOOSE_BELT
    {  0.00f,   0.0f,  0.00f,  0.000f,  0.00f, true,  false }, // SENSOR_FAILURE
    {  0.00f, -50.0f,  0.00f,  0.000f,  0.00f, false, true  }, // EMERGENCY_STOP
    {  0.00f, -50.0f, -0.50f,  0.000f, -0.50f, false, true  }, // POWER_LOSS
};
