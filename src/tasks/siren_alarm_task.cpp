#include "siren_alarm_task.h"

#include "config.h"
#include "watchdog.h"

SirenAlarm::SirenAlarm(const FloatSensor& sensor, uint8_t sirenPin)
    : sensor_(sensor), sirenPin_(sirenPin) {}

void SirenAlarm::begin() {
    digitalWrite(sirenPin_, LOW);
    pinMode(sirenPin_, OUTPUT);
}

void SirenAlarm::exec() {
    // Fed only here, so the Nano also restarts if this task alone stops running.
    watchdog::feed();

    constexpr uint16_t STEP_MS = config::ALARM_UPDATE_PERIOD_MS;
    const uint32_t now = millis();

    if (sensor_.state() == ProbeState::HighWater) {
        lastHighWaterMs_ = now;
        if (highWaterMs_ < config::ALARM_ON_DELAY_MS) {
            highWaterMs_ += STEP_MS;
        }
        if (!sounding_ && highWaterMs_ >= config::ALARM_ON_DELAY_MS) {
            setSiren(true);
        }
        return;
    }

    // Dry or disconnected: an unplugged probe never sounds the siren.
    highWaterMs_ = highWaterMs_ > STEP_MS ? highWaterMs_ - STEP_MS : 0;
    // Unsigned subtraction stays correct when millis() wraps after ~49 days.
    if (sounding_ && now - lastHighWaterMs_ >= config::ALARM_OFF_DELAY_MS) {
        highWaterMs_ = 0;
        setSiren(false);
    }
}

void SirenAlarm::setSiren(bool on) {
    sounding_ = on;
    digitalWrite(sirenPin_, on ? HIGH : LOW);
}
