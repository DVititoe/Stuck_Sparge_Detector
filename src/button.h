/**
 * @file button.h
 * @brief Debounced momentary push button wired from a pin to GND.
 */
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

/**
 * @brief Polls a push button and calls a handler once per press.
 *
 * The pin uses its internal pull-up, so the button reads LOW when pressed.
 * A change counts only after it has been stable for
 * config::BUTTON_DEBOUNCE_MS. Runs as a TaskManagerIO task.
 */
class Button : public Executable {
public:
    /// @brief Function called once each time the button is pressed.
    using PressHandler = void (*)();

    /**
     * @brief Creates the button. Doesn't touch the hardware.
     * @param pin     Input pin, with the button wired to GND.
     * @param onPress Called once per press, after debouncing. May be nullptr.
     */
    Button(uint8_t pin, PressHandler onPress);

    /// @brief Sets up the pin. A button held down at power-up doesn't count as a press.
    void begin();

    /// @brief Task body: polls the pin. Run every few milliseconds.
    void exec() override;

private:
    const uint8_t pin_;             ///< Input pin.
    const PressHandler onPress_;    ///< Press handler.
    bool rawPressed_ = false;       ///< Last raw reading.
    bool stablePressed_ = false;    ///< Debounced state.
    uint32_t rawChangedAtMs_ = 0;   ///< millis() when the raw reading last changed.
};
