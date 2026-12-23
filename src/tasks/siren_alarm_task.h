// TaskManagerIO task: sounds the siren when the mash is stuck.
//
// The siren starts after high water has lasted config::ALARM_ON_DELAY_MS and
// stops after it has been gone for config::ALARM_OFF_DELAY_MS. An unplugged
// probe never sounds it. The ARM switch is in series with the siren, so
// turning ARM off silences it without any help from the firmware.
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

#include "float_sensor_task.h"

class SirenAlarm : public Executable {
public:
    // Stores the float sensor to watch and the siren output pin (HIGH = on).
    // Doesn't touch the hardware.
    SirenAlarm(const FloatSensor& sensor, uint8_t sirenPin);

    // Sets up the output with the siren off. Call before anything else in
    // setup().
    void begin();

    // Runs on each task tick: applies the on and off delays and drives the
    // siren.
    void exec() override;

    // Returns true while the firmware is sounding the siren.
    bool isSounding() const { return sounding_; }

private:
    // Turns the siren output on or off.
    void setSiren(bool on);

    const FloatSensor& sensor_;
    const uint8_t sirenPin_;
    bool sounding_ = false;     // Current siren output.
    bool highWater_ = false;    // Last high-water reading seen.
    uint32_t changedAtMs_ = 0;  // millis() when highWater_ last changed.
};
