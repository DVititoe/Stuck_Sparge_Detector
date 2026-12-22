// Stuck-mash alarm: sounds the siren once high water has lasted long enough.
// The ARM switch is in series with the siren, so turning ARM off silences it
// without any help from the firmware.
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

#include "float_sensor.h"

class SirenAlarm : public Executable {
public:
    SirenAlarm(const FloatSensor& sensor, uint8_t sirenPin);

    // Drives the siren output low. Call before anything else in setup().
    void begin();

    // Task body: applies the on and off delays and drives the siren.
    void exec() override;

    bool isSounding() const { return sounding_; }

private:
    void setSiren(bool on);

    const FloatSensor& sensor_;
    const uint8_t sirenPin_;
    bool sounding_ = false;
    bool highWater_ = false;      // last high-water reading seen
    uint32_t changedAtMs_ = 0;    // when highWater_ last changed
};
