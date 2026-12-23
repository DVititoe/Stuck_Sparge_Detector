/**
 * @file arm_lamp.h
 * @brief ARM switch lamp: solid while the float probe is connected, blinking
 *        at 2 Hz while it is unplugged.
 */
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

#include "float_sensor.h"

/**
 * @brief Shows on the ARM switch's lamp whether the float probe is plugged in.
 *
 * The lamp's supply comes from the ARM switch's own load terminal, so it can
 * light only while ARM is on; this output switches its ground through Q2.
 * Runs as a TaskManagerIO task every half blink period
 * (config::ARM_LAMP_PERIOD_MS).
 */
class ArmLamp : public Executable {
public:
    /**
     * @brief Creates the lamp driver. Doesn't touch the hardware.
     * @param sensor  Float sensor to watch.
     * @param lampPin Output driving the lamp MOSFET gate (HIGH = on).
     */
    ArmLamp(const FloatSensor& sensor, uint8_t lampPin);

    /// @brief Sets up the output, starting with the lamp off.
    void begin();

    /// @brief Task body: solid on while connected, toggles while disconnected.
    void exec() override;

private:
    /**
     * @brief Sets the lamp output.
     * @param on true to light it, false to turn it off.
     */
    void setLamp(bool on);

    const FloatSensor& sensor_;  ///< Float sensor being watched.
    const uint8_t lampPin_;      ///< Lamp output pin.
    bool lit_ = false;           ///< Current lamp output.
};
