/**
 * @file probe_buzzer.h
 * @brief Board buzzer: rapid beeps while the float probe is unplugged.
 */
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

#include "float_sensor.h"

/**
 * @brief Beeps the small buzzer on the controller board while the float probe
 *        is unplugged, and keeps it quiet otherwise.
 *
 * The siren stays silent for an unplugged probe, so this is the audible
 * warning for it. It doesn't depend on the ARM switch. Runs as a
 * TaskManagerIO task every half beep period (config::BUZZER_BEEP_PERIOD_MS).
 */
class ProbeBuzzer : public Executable {
public:
    /**
     * @brief Creates the buzzer driver. Doesn't touch the hardware.
     * @param sensor    Float sensor to watch.
     * @param buzzerPin Output driving the buzzer MOSFET gate (HIGH = sounding).
     */
    ProbeBuzzer(const FloatSensor& sensor, uint8_t buzzerPin);

    /// @brief Sets up the output, starting with the buzzer off.
    void begin();

    /// @brief Task body: toggles while disconnected, off while connected.
    void exec() override;

private:
    /**
     * @brief Sets the buzzer output.
     * @param on true to sound it, false to silence it.
     */
    void setBuzzer(bool on);

    const FloatSensor& sensor_;  ///< Float sensor being watched.
    const uint8_t buzzerPin_;    ///< Buzzer output pin.
    bool sounding_ = false;      ///< Current buzzer output.
};
