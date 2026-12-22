/**
 * @file status_light.cpp
 * @brief Status light implementation.
 */
#include "status_light.h"

StatusLight::StatusLight(const FloatSensor& sensor, uint8_t lightPin)
    : sensor_(sensor), lightPin_(lightPin) {}

void StatusLight::begin() {
    digitalWrite(lightPin_, LOW);
    pinMode(lightPin_, OUTPUT);
}

void StatusLight::exec() {
    if (sensor_.isConnected()) {
        setLight(true);
    } else {
        setLight(!lit_);  // toggle: blink while disconnected
    }
}

void StatusLight::setLight(bool on) {
    lit_ = on;
    digitalWrite(lightPin_, on ? HIGH : LOW);
}
