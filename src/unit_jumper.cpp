#include "unit_jumper.h"

namespace {
constexpr uint8_t PULLUP_SETTLE_US = 50;  // Lets the pull-up raise an open pin before it is read.
}  // namespace

UnitJumper::UnitJumper(uint8_t pin) : pin_(pin) {}

void UnitJumper::begin() {
    pinMode(pin_, INPUT_PULLUP);
    delayMicroseconds(PULLUP_SETTLE_US);
    unit_ = digitalRead(pin_) == LOW ? TempUnit::Celsius : TempUnit::Fahrenheit;
}
