// TaskManagerIO task: sounds the siren when the mash is stuck.
//
// The siren starts once high water adds up to config::ALARM_ON_DELAY_MS. Time
// without high water counts back down, so a brief splash drains away, but a
// float that flickers while mostly lifted still sounds the alarm. The siren
// stops after high water has been gone for config::ALARM_OFF_DELAY_MS. An
// unplugged probe never sounds it. The ARM switch is in series with the siren, so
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

    // Runs every config::ALARM_UPDATE_PERIOD_MS: applies the on and off
    // delays, drives the siren and feeds the watchdog.
    void exec() override;

    // Returns true while the firmware is sounding the siren.
    bool isSounding() const { return sounding_; }

private:
    // Turns the siren output on or off.
    void setSiren(bool on);

    const FloatSensor& sensor_;
    const uint8_t sirenPin_;
    bool sounding_ = false;         // Current siren output.
    uint16_t highWaterMs_ = 0;      // Time in high water, less time out of it. 0 to ALARM_ON_DELAY_MS.
    uint32_t lastHighWaterMs_ = 0;  // millis() at the last high-water reading.
};
