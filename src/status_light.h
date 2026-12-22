/**
 * @file status_light.h
 * @brief Status light: solid while the float probe is connected, blinking at
 *        2 Hz while it is unplugged.
 */
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

#include "float_sensor.h"

/**
 * @brief Shows whether the float probe is plugged in.
 *
 * Runs as a TaskManagerIO task every half blink period
 * (config::STATUS_LIGHT_PERIOD_MS).
 */
class StatusLight : public Executable {
public:
    /**
     * @brief Creates the status light. Doesn't touch the hardware.
     * @param sensor   Float sensor to watch.
     * @param lightPin Output driving the light MOSFET gate (HIGH = on).
     */
    StatusLight(const FloatSensor& sensor, uint8_t lightPin);

    /// @brief Sets up the output, starting with the light off.
    void begin();

    /// @brief Task body: solid on while connected, toggles while disconnected.
    void exec() override;

private:
    /**
     * @brief Sets the light output.
     * @param on true to light it, false to turn it off.
     */
    void setLight(bool on);

    const FloatSensor& sensor_;  ///< Float sensor being watched.
    const uint8_t lightPin_;     ///< Light output pin.
    bool lit_ = false;           ///< Current light output.
};
