// Arduino Nano pin assignments.
// These must match the pin table and wiring diagram in HW/ARDUINO_UPGRADE.md.
#pragma once

#include <Arduino.h>

// Pin assignments, grouped by subsystem.
namespace pins {

// Stuck-mash alarm
constexpr uint8_t FLOAT_SENSOR = A0;  // Float probe signal: 10 kOhm pull-up, 10 kOhm EOL resistor in the plug.
constexpr uint8_t SIREN = 3;          // Q1 gate: HIGH sounds the siren (when the ARM switch is on).
constexpr uint8_t ARM_LAMP = 5;       // Q2 gate: HIGH lights the ARM switch lamp (only while ARM is on).
constexpr uint8_t BUZZER = 6;         // Q3 gate: HIGH sounds the board buzzer.

// Optional temperature readout
// The 7-segment display uses the hardware I2C pins: A4 (SDA) and A5 (SCL).
constexpr uint8_t UNITS_JUMPER = 4;    // JP1, to GND when fitted: fitted = degC, open = degF.
constexpr uint8_t OFFSET_UP = A2;      // Offset rocker, up side: to GND while pressed.
constexpr uint8_t OFFSET_DOWN = A3;    // Offset rocker, down side: to GND while pressed.
constexpr uint8_t RTD_CS = 10;         // MAX31865 chip select (hardware SPI: D11 MOSI, D12 MISO, D13 SCK).

}  // namespace pins
