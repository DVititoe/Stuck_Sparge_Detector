// The correction added to every temperature reading before it is shown, saved
// in EEPROM so it survives a power cycle.
//
// It is stored in units of 1/90 degC, because both display steps are then
// whole numbers: 0.1 degC is 9 units and 1 degF is 50. Moving the units jumper
// therefore never changes the offset itself.
#pragma once

#include <Arduino.h>

#include "unit_jumper.h"

class TemperatureOffset {
public:
    // Stores the address of the first of the three EEPROM bytes that hold the
    // offset. Doesn't read them until load().
    explicit TemperatureOffset(int eepromAddress);

    // Loads the saved offset. Blank or invalid EEPROM bytes mean no offset.
    void load();

    // Raises or lowers the offset by one step of the last digit shown (1 degF
    // or 0.1 degC), up to config::OFFSET_LIMIT_C either way, and saves it.
    void step(bool up, TempUnit unit);

    // Returns the offset in degC, to add to a reading.
    float celsius() const;

    // Returns the offset in display steps: whole degF or tenths of a degC.
    int steps(TempUnit unit) const;

private:
    const int eepromAddress_;
    int16_t value_ = 0;  // 1/90 degC.
};
