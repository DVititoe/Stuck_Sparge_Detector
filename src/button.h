// Debounced momentary push button wired from a pin to GND.
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

class Button : public Executable {
public:
    using PressHandler = void (*)();

    // onPress is called once each time the button is pressed (after debounce).
    Button(uint8_t pin, PressHandler onPress);

    void begin();

    // Task body: poll the pin. Run every few milliseconds.
    void exec() override;

private:
    const uint8_t pin_;
    const PressHandler onPress_;
    bool rawPressed_ = false;     // last raw reading
    bool stablePressed_ = false;  // debounced state
    uint32_t rawChangedAtMs_ = 0;
};
