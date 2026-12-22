/**
 * @file float_sensor.h
 * @brief Float probe input: classifies the A0 voltage into one of three states.
 */
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

/// @brief State of the float probe, as read on A0.
enum class ProbeState : uint8_t {
    Disconnected,  ///< Probe unplugged, or wiring open on the box side of the EOL resistor.
    Dry,           ///< Float down, switch closed.
    HighWater,     ///< Float lifted, or a break between the plug and the float.
};

/**
 * @brief Samples the float probe and keeps its latest state.
 *
 * Runs as a TaskManagerIO task. Readings that fall between the configured
 * ranges keep the previous state, which gives some hysteresis.
 */
class FloatSensor : public Executable {
public:
    /**
     * @brief Creates the sensor. Doesn't touch the hardware.
     * @param pin Analog input connected to the float probe.
     */
    explicit FloatSensor(uint8_t pin);

    /// @brief Sets up the pin and takes a first reading, so state() is valid before the first task runs.
    void begin();

    /// @brief Task body: reads A0 and updates the state.
    void exec() override;

    /**
     * @brief Latest probe state.
     * @return The state from the most recent reading.
     */
    ProbeState state() const { return state_; }

    /**
     * @brief Whether the probe is plugged in.
     * @return true for Dry or HighWater, false for Disconnected.
     */
    bool isConnected() const { return state_ != ProbeState::Disconnected; }

private:
    /**
     * @brief Reads A0 several times and averages the results.
     * @return Averaged ADC reading, 0-1023.
     */
    uint16_t readAverage() const;

    /**
     * @brief Updates the state from an ADC reading.
     * @param reading Averaged ADC reading, 0-1023.
     */
    void classify(uint16_t reading);

    const uint8_t pin_;                            ///< Analog input pin.
    ProbeState state_ = ProbeState::Disconnected;  ///< Latest state.
};
