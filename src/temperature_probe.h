// Reads a 3-wire PT100 temperature probe through an Adafruit MAX31865 board.
//
// The library's readRTD() waits about 75 ms on every reading, which would
// stall every task. Instead, the MAX31865 converts continuously with its bias
// current always on, and read() just fetches the latest result. The bias
// current warms the PT100 slightly, which is negligible for a sheathed probe
// in liquid.
//
// It can also simulate temperatures, for testing without the RTD hardware.
#pragma once

#include <Adafruit_MAX31865.h>
#include <Arduino.h>

#include "config.h"

class TemperatureProbe {
public:
    // Stores the MAX31865 chip select pin. Doesn't touch the hardware.
    explicit TemperatureProbe(uint8_t csPin);

    // Sets up the MAX31865 for a 3-wire PT100 with 60 Hz filtering, reading
    // continuously. Returns false if the board doesn't answer (not fitted).
    // With simulate true, leaves the hardware alone and always returns true;
    // read() then gives simulated temperatures.
    bool begin(bool simulate);

    // Puts the latest temperature, in degC, in temperatureC. Returns false on
    // a probe fault (unplugged, open or shorted) or a reading outside the
    // limits in config.h; ignore temperatureC in that case.
    bool read(float& temperatureC);

private:
    // Returns the next temperature, in degC, of the simulated ramp (see
    // config.h).
    float nextSimulatedTemperature();

    // Reads count consecutive MAX31865 registers into buffer, starting at
    // address.
    void readRegisters(uint8_t address, uint8_t* buffer, uint8_t count);

    const uint8_t csPin_;
    Adafruit_MAX31865 max31865_;  // Used for setup, faults and conversion to degC.

    bool simulate_ = false;         // read() gives simulated temperatures.
    bool simulatedRising_ = true;   // Direction of the simulated ramp.
    float simulatedC_ = config::SIMULATED_MIN_C;  // Next simulated temperature, degC.
};
