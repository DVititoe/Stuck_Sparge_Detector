/**
 * @file pins.h
 * @brief Arduino Nano pin assignments for the Stuck Sparge Detector control box.
 *
 * These must match the pin table and wiring diagram in HW/ARDUINO_UPGRADE.md.
 */
#pragma once

#include <Arduino.h>

/// @brief Pin assignments, grouped by subsystem.
namespace pins {

/// @name Stuck-mash alarm
/// @{
constexpr uint8_t FLOAT_SENSOR = A0;  ///< Float probe signal: 10 kOhm pull-up, 10 kOhm EOL resistor in the plug.
constexpr uint8_t SIREN = 3;          ///< Q1 gate: HIGH sounds the siren (when the ARM switch is on).
constexpr uint8_t ARM_LAMP = 5;       ///< Q2 gate: HIGH lights the ARM switch lamp (only while ARM is on).
constexpr uint8_t BUZZER = 6;         ///< Q3 gate: HIGH sounds the board buzzer.
/// @}

/// @name Optional temperature readout
/// The 7-segment display uses the hardware I2C pins: A4 (SDA) and A5 (SCL).
/// @{
constexpr uint8_t UNITS_SELECT_BUTTON = 4;  ///< Momentary button to GND, read with INPUT_PULLUP.
constexpr uint8_t RTD_CS = 10;         ///< MAX31865 chip select (hardware SPI: D11 MOSI, D12 MISO, D13 SCK).
/// @}

}  // namespace pins
