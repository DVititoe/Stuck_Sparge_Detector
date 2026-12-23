// TaskManagerIO task: beeps the small buzzer on the controller board rapidly
// while the float probe is unplugged.
//
// The siren stays silent for an unplugged probe, so this is the audible
// warning for it. It works whether the ARM switch is on or off.
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

#include "float_sensor_task.h"

class ProbeBuzzer : public Executable {
public:
    // Stores the float sensor to watch and the buzzer output pin (HIGH = on).
    // Doesn't touch the hardware.
    ProbeBuzzer(const FloatSensor& sensor, uint8_t buzzerPin);

    // Sets up the output with the buzzer off.
    void begin();

    // Runs on each task tick: buzzer off while connected, toggled while
    // disconnected. The task period (config::BUZZER_BEEP_PERIOD_MS) is half a
    // beep cycle.
    void exec() override;

private:
    // Turns the buzzer output on or off.
    void setBuzzer(bool on);

    const FloatSensor& sensor_;
    const uint8_t buzzerPin_;
    bool sounding_ = false;  // Current buzzer output.
};
