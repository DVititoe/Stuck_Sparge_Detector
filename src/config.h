// Tunable constants for the Stuck Sparge Detector firmware.
// Values come from HW/ARDUINO_UPGRADE.md unless noted.
#pragma once

#include <Arduino.h>

namespace config {

// ---- Float sensor (A0) -----------------------------------------------------
// 10 kOhm pull-up to +5 V and a 10 kOhm EOL resistor in the probe plug give
// three voltages. The pull-up and the ADC reference share the +5 V net, so
// these thresholds don't depend on the supply voltage.
constexpr uint16_t ADC_DRY_MAX = 200;           // ~0 V: float down, switch closed
constexpr uint16_t ADC_HIGH_WATER_MIN = 300;    // ~2.5 V: float lifted, EOL only
constexpr uint16_t ADC_HIGH_WATER_MAX = 720;
constexpr uint16_t ADC_DISCONNECTED_MIN = 850;  // ~5 V: probe unplugged
// Readings in the gaps between ranges keep the previous state.

constexpr uint8_t FLOAT_SAMPLES_PER_READ = 4;  // averaged on each read

// ---- Alarm timing ----------------------------------------------------------
constexpr uint32_t ALARM_ON_DELAY_MS = 1500;   // high water must last this long to sound the siren
constexpr uint32_t ALARM_OFF_DELAY_MS = 1000;  // and must be gone this long to silence it

// ---- Task periods ----------------------------------------------------------
constexpr uint32_t FLOAT_SAMPLE_PERIOD_MS = 50;
constexpr uint32_t ALARM_UPDATE_PERIOD_MS = 50;
constexpr uint32_t STATUS_LIGHT_PERIOD_MS = 250;  // toggle period: 250 ms gives a 2 Hz blink
constexpr uint32_t BUTTON_POLL_PERIOD_MS = 10;
constexpr uint32_t TEMPERATURE_UPDATE_PERIOD_MS = 1000;

// ---- Display button --------------------------------------------------------
constexpr uint32_t BUTTON_DEBOUNCE_MS = 30;

// ---- Temperature probe (Adafruit MAX31865, product 3328) -------------------
constexpr float RTD_NOMINAL_OHMS = 100.0f;   // PT100
constexpr float RTD_REFERENCE_OHMS = 430.0f;  // reference resistor on the PT100 board
// Readings outside this range are treated as a probe fault and shown as "----".
constexpr float TEMPERATURE_MIN_C = -40.0f;
constexpr float TEMPERATURE_MAX_C = 200.0f;

// ---- 7-segment display (HT16K33 backpack) ----------------------------------
constexpr uint8_t DISPLAY_I2C_ADDRESS = 0x70;
constexpr uint8_t DISPLAY_BRIGHTNESS = 8;  // 0-15; lower saves power on the 5 V supply

// ---- EEPROM layout ---------------------------------------------------------
constexpr int EEPROM_UNIT_ADDRESS = 0;

}  // namespace config
