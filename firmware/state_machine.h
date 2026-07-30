#pragma once
#include <Arduino.h>
#include "machine_profiles.h"
#include "fault_profiles.h"

enum MachineState {
    STATE_BOOT = 0,
    STATE_IDLE,
    STATE_STARTING,
    STATE_RUNNING,
    STATE_STOPPING,
    STATE_FAULT
};

static const char* STATE_NAMES[] = {
    "BOOT", "IDLE", "STARTING", "RUNNING", "STOPPING", "FAULT"
};

struct StateMachine {
    MachineState  state;
    MachineType   machine;
    FaultType     fault;
    unsigned long stateEnteredAt;
    unsigned long stateDurationMs;

    void begin() {
        state           = STATE_BOOT;
        machine         = LATHE;
        fault           = HEALTHY;
        stateEnteredAt  = millis();
        stateDurationMs = 2000UL;
    }

    void setMachine(MachineType m) {
        machine = m;
        fault   = HEALTHY;
        transitionTo(STATE_IDLE);
    }

    void setFault(FaultType f) {
        fault = f;
        if (f == EMERGENCY_STOP || f == POWER_LOSS) {
            transitionTo(STATE_FAULT);
        }
    }

    void resetFault() {
        fault = HEALTHY;
        if (state == STATE_FAULT) {
            transitionTo(STATE_IDLE);
        }
    }

    /** Call once per loop tick to advance the state machine. */
    void update() {
        if (millis() - stateEnteredAt < stateDurationMs) return;
        switch (state) {
            case STATE_BOOT:     transitionTo(STATE_IDLE);     break;
            case STATE_IDLE:     transitionTo(STATE_STARTING); break;
            case STATE_STARTING: transitionTo(STATE_RUNNING);  break;
            case STATE_RUNNING:  break;
            case STATE_STOPPING: transitionTo(STATE_IDLE);     break;
            case STATE_FAULT:    break;
        }
    }

    const char* stateName() const { return STATE_NAMES[(int)state]; }

private:
    void transitionTo(MachineState next) {
        state          = next;
        stateEnteredAt = millis();
        switch (next) {
            case STATE_BOOT:     stateDurationMs = 2000UL;       break;
            case STATE_IDLE:     stateDurationMs = 3000UL;       break;
            case STATE_STARTING: stateDurationMs = 4000UL;       break;
            case STATE_RUNNING:  stateDurationMs = ULONG_MAX;    break;
            case STATE_STOPPING: stateDurationMs = 2000UL;       break;
            case STATE_FAULT:    stateDurationMs = ULONG_MAX;    break;
        }
    }
};
