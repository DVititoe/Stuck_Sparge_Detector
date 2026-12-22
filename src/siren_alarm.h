/**
 * @file siren_alarm.h
 * @brief Stuck-mash alarm: sounds the siren once high water has lasted long enough.
 *
 * The ARM switch is in series with the siren, so turning ARM off silences it
 * without any help from the firmware.
 */
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

#include "float_sensor.h"

/**
 * @brief Drives the siren from the float sensor state, with on and off delays.
 *
 * The siren sounds after high water has lasted config::ALARM_ON_DELAY_MS, and
 * stops after it has been gone for config::ALARM_OFF_DELAY_MS. An unplugged
 * probe never sounds the siren. Runs as a TaskManagerIO task.
 */
class SirenAlarm : public Executable {
public:
    /**
     * @brief Creates the alarm. Doesn't touch the hardware.
     * @param sensor   Float sensor to watch.
     * @param sirenPin Output driving the siren MOSFET gate (HIGH = on).
     */
    SirenAlarm(const FloatSensor& sensor, uint8_t sirenPin);

    /// @brief Drives the siren output low. Call before anything else in setup().
    void begin();

    /// @brief Task body: applies the on and off delays and drives the siren.
    void exec() override;

    /**
     * @brief Whether the siren output is on.
     * @return true while the firmware is sounding the siren.
     */
    bool isSounding() const { return sounding_; }

private:
    /**
     * @brief Sets the siren output.
     * @param on true to sound the siren, false to silence it.
     */
    void setSiren(bool on);

    const FloatSensor& sensor_;  ///< Float sensor being watched.
    const uint8_t sirenPin_;     ///< Siren output pin.
    bool sounding_ = false;      ///< Current siren output.
    bool highWater_ = false;     ///< Last high-water reading seen.
    uint32_t changedAtMs_ = 0;   ///< millis() when highWater_ last changed.
};
