/**
 * @file float_sensor.cpp
 * @brief Float probe input implementation.
 */
#include "float_sensor.h"

#include "config.h"

FloatSensor::FloatSensor(uint8_t pin) : pin_(pin) {}

void FloatSensor::begin() {
    pinMode(pin_, INPUT);  // the 10 kOhm pull-up is an external resistor
    classify(readAverage());
}

void FloatSensor::exec() {
    classify(readAverage());
}

uint16_t FloatSensor::readAverage() const {
    uint16_t sum = 0;
    for (uint8_t i = 0; i < config::FLOAT_SAMPLES_PER_READ; ++i) {
        sum += analogRead(pin_);
    }
    return sum / config::FLOAT_SAMPLES_PER_READ;
}

void FloatSensor::classify(uint16_t reading) {
    if (reading <= config::ADC_DRY_MAX) {
        state_ = ProbeState::Dry;
    } else if (reading >= config::ADC_HIGH_WATER_MIN && reading <= config::ADC_HIGH_WATER_MAX) {
        state_ = ProbeState::HighWater;
    } else if (reading >= config::ADC_DISCONNECTED_MIN) {
        state_ = ProbeState::Disconnected;
    }
    // Otherwise the reading is between ranges: keep the previous state.
}
