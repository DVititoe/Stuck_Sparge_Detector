// Shows temperatures on a 4-digit 7-segment display (Adafruit HT16K33 I2C
// backpack): three characters for the number, then the unit letter.
//
//   degF, whole degrees:      "152F", " 32F", " -4F"
//   degC, one decimal place:  "66.7C", " 0.0C", "-5.3C"
//   degC, whole if too wide:  "100C", "-12C"
//   Fault or out of range:    "----"
//
// The temperature offset uses the same layout: "  2F", " -2F", " 1.5C", "-0.3C".
#pragma once

#include <Adafruit_LEDBackpack.h>
#include <Arduino.h>

#include "unit_jumper.h"

class TemperatureDisplay {
public:
    // Stores the display's I2C address. Doesn't touch the hardware.
    explicit TemperatureDisplay(uint8_t i2cAddress);

    // Starts I2C, checks for the display and shows "----". Returns false if no
    // display answers.
    bool begin();

    // Shows a temperature, given in degC, converted to the chosen unit.
    void showTemperature(float temperatureC, TempUnit unit);

    // Shows the temperature offset, given in steps of the last digit shown:
    // whole degF or tenths of a degC.
    void showOffset(int steps, TempUnit unit);

    // Shows "----" (no probe, probe fault or out of range).
    void showFault();

private:
    // In these functions, unitSegments is the segment pattern of the unit
    // letter.

    // Shows a whole number from -99 to 999; anything else shows "----".
    void showWhole(long value, uint8_t unitSegments);

    // Shows a number with one decimal place, given in tenths (667 = 66.7).
    // Anything outside -9.9 to 99.9 is rounded and shown by showWhole().
    void showTenths(long tenths, uint8_t unitSegments);

    // Adds the unit letter and sends all the digits to the display.
    void writeUnit(uint8_t unitSegments);

    const uint8_t i2cAddress_;
    Adafruit_7segment display_;
};
