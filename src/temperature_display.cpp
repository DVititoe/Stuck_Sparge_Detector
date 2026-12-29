#include "temperature_display.h"

#include <Wire.h>

#include "config.h"

namespace {
// Raw segment patterns (bit 0 = segment a ... bit 6 = segment g)
constexpr uint8_t SEG_BLANK = 0x00;  // All segments off.
constexpr uint8_t SEG_MINUS = 0x40;  // `-`
constexpr uint8_t SEG_F = 0x71;      // `F`
constexpr uint8_t SEG_C = 0x39;      // `C`

// Digit positions on the backpack (position 2 is the colon)
constexpr uint8_t POS_HUNDREDS = 0;  // Leftmost digit.
constexpr uint8_t POS_TENS = 1;      // Second digit.
constexpr uint8_t POS_ONES = 3;      // Third digit.
constexpr uint8_t POS_UNIT = 4;      // Rightmost digit: unit letter.

constexpr uint32_t I2C_TIMEOUT_US = 25000;  // I2C timeout, so a stuck bus can't hang the firmware.
}  // namespace

TemperatureDisplay::TemperatureDisplay(uint8_t i2cAddress) : i2cAddress_(i2cAddress) {}

bool TemperatureDisplay::begin() {
    Wire.begin();
    Wire.setWireTimeout(I2C_TIMEOUT_US, true);

    Wire.beginTransmission(i2cAddress_);
    if (Wire.endTransmission() != 0) {
        return false;  // no display fitted
    }

    display_.begin(i2cAddress_);
    display_.setBrightness(config::DISPLAY_BRIGHTNESS);
    showFault();  // "----" until the first reading
    return true;
}

void TemperatureDisplay::showTemperature(float temperatureC, TempUnit unit) {
    if (unit == TempUnit::Fahrenheit) {
        showWhole(lround(temperatureC * 9.0f / 5.0f + 32.0f), SEG_F);
    } else {
        showTenths(lround(temperatureC * 10.0f), SEG_C);
    }
}

void TemperatureDisplay::showOffset(int steps, TempUnit unit) {
    if (unit == TempUnit::Fahrenheit) {
        showWhole(steps, SEG_F);
    } else {
        showTenths(steps, SEG_C);
    }
}

void TemperatureDisplay::showFault() {
    static constexpr uint8_t positions[] = {POS_HUNDREDS, POS_TENS, POS_ONES, POS_UNIT};
    for (uint8_t pos : positions) {
        display_.writeDigitRaw(pos, SEG_MINUS);
    }
    display_.drawColon(false);
    display_.writeDisplay();
}

void TemperatureDisplay::showWhole(long value, uint8_t unitSegments) {
    if (value < -99 || value > 999) {
        showFault();
        return;
    }

    const bool negative = value < 0;
    const long magnitude = negative ? -value : value;

    display_.writeDigitNum(POS_ONES, magnitude % 10);

    if (magnitude >= 10) {
        display_.writeDigitNum(POS_TENS, (magnitude / 10) % 10);
    } else {
        display_.writeDigitRaw(POS_TENS, negative ? SEG_MINUS : SEG_BLANK);
    }

    if (magnitude >= 100) {
        display_.writeDigitNum(POS_HUNDREDS, magnitude / 100);
    } else {
        display_.writeDigitRaw(POS_HUNDREDS, negative && magnitude >= 10 ? SEG_MINUS : SEG_BLANK);
    }

    writeUnit(unitSegments);
}

void TemperatureDisplay::showTenths(long tenths, uint8_t unitSegments) {
    if (tenths < -99 || tenths > 999) {
        // Too wide for one decimal place: round to whole degrees instead.
        showWhole(lround(tenths / 10.0f), unitSegments);
        return;
    }

    const bool negative = tenths < 0;
    const long magnitude = negative ? -tenths : tenths;

    display_.writeDigitNum(POS_ONES, magnitude % 10);                   // tenths
    display_.writeDigitNum(POS_TENS, (magnitude / 10) % 10, true);      // ones, with decimal point

    if (magnitude >= 100) {
        display_.writeDigitNum(POS_HUNDREDS, magnitude / 100);          // tens
    } else {
        display_.writeDigitRaw(POS_HUNDREDS, negative ? SEG_MINUS : SEG_BLANK);
    }

    writeUnit(unitSegments);
}

void TemperatureDisplay::writeUnit(uint8_t unitSegments) {
    display_.writeDigitRaw(POS_UNIT, unitSegments);
    display_.drawColon(false);
    display_.writeDisplay();
}
