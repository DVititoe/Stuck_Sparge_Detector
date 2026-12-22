// PT100 temperature probe read through an Adafruit MAX31865 breakout.
//
// The library's readRTD() waits about 75 ms with delay() on every reading,
// which would stall every other task. Instead, the MAX31865 runs in
// continuous (auto-convert) mode with the bias current always on, and
// read() just fetches the latest conversion over SPI, so it never waits.
// The extra self-heating of the PT100 from the constant bias is negligible
// for a sheathed probe in liquid.
#pragma once

#include <Adafruit_MAX31865.h>
#include <Arduino.h>

class TemperatureProbe {
public:
    explicit TemperatureProbe(uint8_t csPin);

    // Configures the MAX31865 for a 3-wire PT100 with 60 Hz filtering.
    // Returns false if the board doesn't answer.
    bool begin();

    // Reads the latest conversion. Returns false on a probe fault (unplugged,
    // open or shorted) or a reading outside the plausible range.
    bool read(float& temperatureC);

private:
    void readRegisters(uint8_t address, uint8_t* buffer, uint8_t count);

    const uint8_t csPin_;
    Adafruit_MAX31865 max31865_;
};
