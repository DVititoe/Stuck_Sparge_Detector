// Tunable constants for the firmware.
// Values come from HW/ARDUINO_UPGRADE.md unless noted.
#pragma once

#include <Arduino.h>

// Firmware configuration constants.
namespace config {

// Float sensor (A0)
//
// A 10 kOhm pull-up to +5 V and a 10 kOhm EOL resistor in the probe plug give
// three voltages: ~0 V dry, ~2.5 V high water, ~5 V unplugged. The pull-up and
// the ADC reference share the +5 V net, so these thresholds don't depend on
// the supply voltage.
//
// Only a closed float switch reads near 0, so everything between the two
// limits counts as high water. A lifted float with a damp plug leaking across
// its pins reads low (5 kOhm of leakage gives ~256) and must still sound the
// alarm.
constexpr uint16_t ADC_DRY_MAX = 50;            // At or below: float down, switch closed (under ~510 Ohm).
constexpr uint16_t ADC_DISCONNECTED_MIN = 850;  // At or above: probe unplugged.
constexpr uint8_t FLOAT_SAMPLES_PER_READ = 4;   // ADC samples averaged on each read.

// Alarm timing
constexpr uint16_t ALARM_ON_DELAY_MS = 1500;   // High water, less any time without it, needed to sound the siren.
constexpr uint32_t ALARM_OFF_DELAY_MS = 1000;  // High water must be gone this long to silence it.

// Task periods
constexpr uint32_t FLOAT_SAMPLE_PERIOD_MS = 50;           // Float sensor sampling.
constexpr uint32_t ALARM_UPDATE_PERIOD_MS = 50;           // Siren alarm update.
constexpr uint32_t ARM_LAMP_PERIOD_MS = 250;              // ARM lamp toggle period: 250 ms gives a 2 Hz blink.
constexpr uint32_t BUZZER_BEEP_PERIOD_MS = 100;           // Buzzer toggle period: 100 ms on, 100 ms off.
constexpr uint32_t BUTTON_POLL_PERIOD_MS = 10;            // Offset rocker polling.
constexpr uint32_t TEMPERATURE_UPDATE_PERIOD_MS = 1000;   // Temperature reading and display update.
constexpr uint32_t OFFSET_TIMEOUT_POLL_PERIOD_MS = 50;    // Check for the end of offset setup.

// Offset rocker
constexpr uint32_t BUTTON_DEBOUNCE_MS = 30;  // A contact must be stable this long to count.

// Temperature probe (Adafruit MAX31865, product 3328)
constexpr float RTD_NOMINAL_OHMS = 100.0f;    // PT100: 100 Ohm at 0 degC.
constexpr float RTD_REFERENCE_OHMS = 430.0f;  // Reference resistor on the Adafruit PT100 board.
constexpr float TEMPERATURE_MIN_C = -40.0f;   // Readings below this are treated as a probe fault.
constexpr float TEMPERATURE_MAX_C = 200.0f;   // Readings above this are treated as a probe fault.

// Temperature offset (added to every reading before it is shown)
constexpr uint32_t OFFSET_SETUP_MS = 5000;  // The offset stays on the display this long after the last press.
constexpr int16_t OFFSET_LIMIT_C = 10;      // Largest offset either way, whole degC (18 degF).

// Temperature simulation (turned on or off in main.cpp)
//
// The simulated temperature ramps from the minimum to the maximum and back,
// changing by one step on each reading.
constexpr float SIMULATED_MIN_C = 20.0f;   // Bottom of the ramp, and the first reading.
constexpr float SIMULATED_MAX_C = 105.0f;  // Top of the ramp.
constexpr float SIMULATED_STEP_C = 0.5f;   // Change per reading.

// 7-segment display (HT16K33 backpack)
constexpr uint8_t DISPLAY_I2C_ADDRESS = 0x70;  // Default HT16K33 backpack address.
constexpr uint8_t DISPLAY_BRIGHTNESS = 8;      // 0-15; lower saves power on the 5 V supply.

// EEPROM layout
constexpr int EEPROM_OFFSET_ADDRESS = 0;  // Three bytes that store the temperature offset: a marker, then the value.

}  // namespace config
