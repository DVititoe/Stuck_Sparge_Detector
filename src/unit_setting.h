// Temperature unit (degF or degC), saved in EEPROM so it survives a power cycle.
#pragma once

#include <Arduino.h>

enum class TempUnit : uint8_t {
    Fahrenheit,
    Celsius,
};

class UnitSetting {
public:
    explicit UnitSetting(int eepromAddress);

    // Loads the saved unit. A blank or invalid EEPROM byte means Fahrenheit.
    void load();

    TempUnit unit() const { return unit_; }

    // Switches between degF and degC and saves the new choice.
    void toggle();

private:
    void save() const;

    const int eepromAddress_;
    TempUnit unit_ = TempUnit::Fahrenheit;
};
