// Status light: solid while the float probe is connected, blinking at 2 Hz
// while it is unplugged.
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

#include "float_sensor.h"

class StatusLight : public Executable {
public:
    StatusLight(const FloatSensor& sensor, uint8_t lightPin);

    void begin();

    // Task body: run every half blink period (250 ms for 2 Hz).
    void exec() override;

private:
    void setLight(bool on);

    const FloatSensor& sensor_;
    const uint8_t lightPin_;
    bool lit_ = false;
};
