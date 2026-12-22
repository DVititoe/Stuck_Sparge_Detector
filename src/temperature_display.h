// 4-digit 7-segment temperature display (Adafruit HT16K33 I2C backpack).
//
// Layout: three characters for the number, then the unit letter.
//   degF: whole degrees            "152F", " 32F", " -4F"
//   degC: one decimal place        "66.7C", " 0.0C", "-5.3C"
//         whole degrees if needed  "100C", "-12C"
//   fault or out of range:         "----"
#pragma once

#include <Adafruit_LEDBackpack.h>
#include <Arduino.h>

#include "unit_setting.h"

class TemperatureDisplay {
public:
    explicit TemperatureDisplay(uint8_t i2cAddress);

    // Returns false if no display answers at the I2C address.
    bool begin();

    void showTemperature(float temperatureC, TempUnit unit);
    void showFault();

private:
    // Shows -99..999 in the three number positions; otherwise "----".
    void showWhole(long value, uint8_t unitSegments);
    // Shows -9.9..99.9 (value in tenths); otherwise falls back to whole degrees.
    void showTenths(long tenths, uint8_t unitSegments);
    void writeUnit(uint8_t unitSegments);

    const uint8_t i2cAddress_;
    Adafruit_7segment display_;
};
