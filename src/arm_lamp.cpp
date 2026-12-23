/**
 * @file arm_lamp.cpp
 * @brief ARM switch lamp implementation.
 */
#include "arm_lamp.h"

ArmLamp::ArmLamp(const FloatSensor& sensor, uint8_t lampPin)
    : sensor_(sensor), lampPin_(lampPin) {}

void ArmLamp::begin() {
    digitalWrite(lampPin_, LOW);
    pinMode(lampPin_, OUTPUT);
}

void ArmLamp::exec() {
    if (sensor_.isConnected()) {
        setLamp(true);
    } else {
        setLamp(!lit_);  // toggle: blink while disconnected
    }
}

void ArmLamp::setLamp(bool on) {
    lit_ = on;
    digitalWrite(lampPin_, on ? HIGH : LOW);
}
