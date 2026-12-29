#include "temperature_offset.h"

#include <EEPROM.h>

#include "config.h"

namespace {
constexpr int16_t VALUE_PER_DEGREE_C = 90;
constexpr int16_t VALUE_PER_STEP_F = 50;  // 1 degF
constexpr int16_t VALUE_PER_STEP_C = 9;   // 0.1 degC
constexpr int16_t VALUE_LIMIT = config::OFFSET_LIMIT_C * VALUE_PER_DEGREE_C;

// Marks the two bytes after it as a saved offset. A fresh EEPROM reads 0xFF.
constexpr uint8_t STORED_MARKER = 0xA5;

int16_t valuePerStep(TempUnit unit) {
    return unit == TempUnit::Fahrenheit ? VALUE_PER_STEP_F : VALUE_PER_STEP_C;
}
}  // namespace

TemperatureOffset::TemperatureOffset(int eepromAddress) : eepromAddress_(eepromAddress) {}

void TemperatureOffset::load() {
    value_ = 0;
    if (EEPROM.read(eepromAddress_) != STORED_MARKER) {
        return;
    }
    int16_t stored = 0;
    EEPROM.get(eepromAddress_ + 1, stored);
    if (stored >= -VALUE_LIMIT && stored <= VALUE_LIMIT) {
        value_ = stored;
    }
}

void TemperatureOffset::step(bool up, TempUnit unit) {
    // Step from the number on the display, so that it always moves by one.
    const int16_t next = (steps(unit) + (up ? 1 : -1)) * valuePerStep(unit);
    value_ = constrain(next, -VALUE_LIMIT, VALUE_LIMIT);

    // Both only write bytes that changed, which spares EEPROM wear.
    EEPROM.put(eepromAddress_ + 1, value_);
    EEPROM.update(eepromAddress_, STORED_MARKER);
}

float TemperatureOffset::celsius() const {
    return static_cast<float>(value_) / VALUE_PER_DEGREE_C;
}

int TemperatureOffset::steps(TempUnit unit) const {
    // Rounds to the nearest step, halves away from zero.
    const int16_t perStep = valuePerStep(unit);
    const int16_t half = perStep / 2;
    return (value_ + (value_ < 0 ? -half : half)) / perStep;
}
