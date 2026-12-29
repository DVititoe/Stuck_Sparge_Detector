// The temperature unit (degF or degC), chosen with the units jumper on the
// circuit board (JP1).
#pragma once

#include <Arduino.h>

enum class TempUnit : uint8_t {
    Fahrenheit,  // No jumper cap.
    Celsius,     // Jumper cap fitted.
};

class UnitJumper {
public:
    // Stores the pin the jumper connects to GND. Doesn't touch the hardware.
    explicit UnitJumper(uint8_t pin);

    // Sets up the pin with its internal pull-up and reads the jumper. It is
    // read only here, so a change takes effect at the next power-up.
    void begin();

    // Returns the unit read at power-up.
    TempUnit unit() const { return unit_; }

private:
    const uint8_t pin_;
    TempUnit unit_ = TempUnit::Fahrenheit;
};
