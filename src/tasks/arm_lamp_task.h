// TaskManagerIO task: lights the ARM switch's lamp steadily while the float
// probe is connected, and blinks it at 2 Hz while the probe is unplugged.
//
// The lamp gets its power from the ARM switch, so it can light only while ARM
// is on. This output switches the lamp's ground through Q2.
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

#include "float_sensor_task.h"

class ArmLamp : public Executable {
public:
    // Stores the float sensor to watch and the lamp output pin (HIGH = on).
    // Doesn't touch the hardware.
    ArmLamp(const FloatSensor& sensor, uint8_t lampPin);

    // Sets up the output with the lamp off.
    void begin();

    // Runs on each task tick: lamp on while connected, toggled while
    // disconnected. The task period (config::ARM_LAMP_PERIOD_MS) is half a
    // blink.
    void exec() override;

private:
    // Turns the lamp output on or off.
    void setLamp(bool on);

    const FloatSensor& sensor_;
    const uint8_t lampPin_;
    bool lit_ = false;  // Current lamp output.
};
