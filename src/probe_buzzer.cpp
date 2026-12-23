/**
 * @file probe_buzzer.cpp
 * @brief Board buzzer implementation.
 */
#include "probe_buzzer.h"

ProbeBuzzer::ProbeBuzzer(const FloatSensor& sensor, uint8_t buzzerPin)
    : sensor_(sensor), buzzerPin_(buzzerPin) {}

void ProbeBuzzer::begin() {
    digitalWrite(buzzerPin_, LOW);
    pinMode(buzzerPin_, OUTPUT);
}

void ProbeBuzzer::exec() {
    if (sensor_.isConnected()) {
        setBuzzer(false);
    } else {
        setBuzzer(!sounding_);  // toggle: rapid beeps while disconnected
    }
}

void ProbeBuzzer::setBuzzer(bool on) {
    sounding_ = on;
    digitalWrite(buzzerPin_, on ? HIGH : LOW);
}
