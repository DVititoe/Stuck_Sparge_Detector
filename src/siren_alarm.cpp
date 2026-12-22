/**
 * @file siren_alarm.cpp
 * @brief Stuck-mash alarm implementation.
 */
#include "siren_alarm.h"

#include "config.h"

SirenAlarm::SirenAlarm(const FloatSensor& sensor, uint8_t sirenPin)
    : sensor_(sensor), sirenPin_(sirenPin) {}

void SirenAlarm::begin() {
    digitalWrite(sirenPin_, LOW);
    pinMode(sirenPin_, OUTPUT);
    changedAtMs_ = millis();
}

void SirenAlarm::exec() {
    const uint32_t now = millis();
    const bool highWater = sensor_.state() == ProbeState::HighWater;

    if (highWater != highWater_) {
        highWater_ = highWater;
        changedAtMs_ = now;
    }

    // Unsigned subtraction stays correct when millis() wraps after ~49 days.
    const uint32_t heldMs = now - changedAtMs_;

    if (highWater_ && !sounding_ && heldMs >= config::ALARM_ON_DELAY_MS) {
        setSiren(true);
    } else if (!highWater_ && sounding_ && heldMs >= config::ALARM_OFF_DELAY_MS) {
        // Dry or disconnected: an unplugged probe never sounds the siren.
        setSiren(false);
    }
}

void SirenAlarm::setSiren(bool on) {
    sounding_ = on;
    digitalWrite(sirenPin_, on ? HIGH : LOW);
}
