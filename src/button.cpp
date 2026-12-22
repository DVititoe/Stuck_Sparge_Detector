/**
 * @file button.cpp
 * @brief Debounced push button implementation.
 */
#include "button.h"

#include "config.h"

Button::Button(uint8_t pin, PressHandler onPress) : pin_(pin), onPress_(onPress) {}

void Button::begin() {
    pinMode(pin_, INPUT_PULLUP);
    rawPressed_ = stablePressed_ = digitalRead(pin_) == LOW;
    rawChangedAtMs_ = millis();
}

void Button::exec() {
    const uint32_t now = millis();
    const bool pressed = digitalRead(pin_) == LOW;

    if (pressed != rawPressed_) {
        rawPressed_ = pressed;
        rawChangedAtMs_ = now;
        return;
    }

    if (pressed != stablePressed_ && now - rawChangedAtMs_ >= config::BUTTON_DEBOUNCE_MS) {
        stablePressed_ = pressed;
        if (pressed && onPress_ != nullptr) {
            onPress_();
        }
    }
}
