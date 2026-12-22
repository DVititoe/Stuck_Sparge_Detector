/**
 * @file temperature_probe.h
 * @brief PT100 temperature probe read through an Adafruit MAX31865 breakout.
 */
#pragma once

#include <Adafruit_MAX31865.h>
#include <Arduino.h>

/**
 * @brief Reads a 3-wire PT100 through a MAX31865 without blocking.
 *
 * The library's readRTD() waits about 75 ms with delay() on every reading,
 * which would stall every other task. Instead, the MAX31865 runs in
 * continuous (auto-convert) mode with the bias current always on, and read()
 * just fetches the latest conversion over SPI, so it never waits. The library
 * still handles setup, fault clearing and the resistance-to-temperature
 * conversion. The extra self-heating of the PT100 from the constant bias is
 * negligible for a sheathed probe in liquid.
 */
class TemperatureProbe {
public:
    /**
     * @brief Creates the probe. Doesn't touch the hardware.
     * @param csPin MAX31865 chip select (hardware SPI).
     */
    explicit TemperatureProbe(uint8_t csPin);

    /**
     * @brief Configures the MAX31865 for a 3-wire PT100 with 60 Hz filtering.
     * @return false if the board doesn't answer (not fitted).
     */
    bool begin();

    /**
     * @brief Reads the latest conversion.
     * @param[out] temperatureC Temperature in degC; only meaningful if the call returns true.
     * @return false on a probe fault (unplugged, open or shorted) or a reading
     *         outside config::TEMPERATURE_MIN_C to config::TEMPERATURE_MAX_C.
     */
    bool read(float& temperatureC);

private:
    /**
     * @brief Reads consecutive MAX31865 registers over SPI.
     * @param address    First register address.
     * @param[out] buffer Receives the register values.
     * @param count      Number of registers to read.
     */
    void readRegisters(uint8_t address, uint8_t* buffer, uint8_t count);

    const uint8_t csPin_;           ///< Chip select pin.
    Adafruit_MAX31865 max31865_;    ///< Library driver, used for setup, faults and conversion.
};
