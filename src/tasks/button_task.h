// TaskManagerIO task: polls a push button and calls a function once per press.
//
// The button is wired from the pin to GND, so it reads LOW when pressed.
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

class Button : public Executable {
public:
    // The type of function to call on each press: no arguments, no result.
    using PressHandler = void (*)();

    // Stores the input pin and the function to call on each press (may be
    // nullptr). Doesn't touch the hardware.
    Button(uint8_t pin, PressHandler onPress);

    // Sets up the pin with its internal pull-up. A button held down at
    // power-up doesn't count as a press.
    void begin();

    // Runs on each task tick: polls the pin and calls the press function once
    // the button has been down for config::BUTTON_DEBOUNCE_MS.
    void exec() override;

private:
    const uint8_t pin_;
    const PressHandler onPress_;
    bool rawPressed_ = false;      // Last raw reading.
    bool stablePressed_ = false;   // Debounced state.
    uint32_t rawChangedAtMs_ = 0;  // millis() when the raw reading last changed.
};
