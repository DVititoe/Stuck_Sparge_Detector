// The temperature unit (degF or degC), saved in EEPROM so it survives a power
// cycle.
#pragma once

#include <Arduino.h>

enum class TempUnit : uint8_t {
    Fahrenheit,  // The default.
    Celsius,
};

class UnitSetting {
public:
    // Stores the address of the EEPROM byte that holds the unit. Doesn't read
    // it until load().
    explicit UnitSetting(int eepromAddress);

    // Loads the saved unit. A blank or invalid EEPROM byte means Fahrenheit.
    void load();

    // Returns the current unit.
    TempUnit unit() const { return unit_; }

    // Switches between degF and degC and saves the new choice.
    void toggle();

private:
    // Writes the current unit to EEPROM (only if it changed).
    void save() const;

    const int eepromAddress_;
    TempUnit unit_ = TempUnit::Fahrenheit;
};
