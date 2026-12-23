#include "temperature_probe.h"

#include <SPI.h>

namespace {
// MAX31865 registers and configuration bits (from its datasheet)
constexpr uint8_t REG_CONFIG = 0x00;           // Configuration register.
constexpr uint8_t REG_RTD_MSB = 0x01;          // RTD result, MSB; the LSB register follows.
constexpr uint8_t CONFIG_BIAS = 0x80;          // Bias current on.
constexpr uint8_t CONFIG_AUTO_CONVERT = 0x40;  // Continuous conversion.
constexpr uint8_t CONFIG_3WIRE = 0x10;         // 3-wire RTD.
constexpr uint8_t CONFIG_FILTER_50HZ = 0x01;   // 50 Hz filter (clear = 60 Hz).
constexpr uint8_t RTD_FAULT_BIT = 0x01;        // Fault flag: bit 0 of the RTD LSB register.

// Same SPI settings the Adafruit library uses for this chip.
const SPISettings MAX31865_SPI(1000000, MSBFIRST, SPI_MODE1);
}  // namespace

TemperatureProbe::TemperatureProbe(uint8_t csPin) : csPin_(csPin), max31865_(csPin) {}

bool TemperatureProbe::begin(bool simulate) {
    simulate_ = simulate;
    if (simulate_) {
        return true;
    }

    max31865_.begin(MAX31865_3WIRE);
    max31865_.enable50Hz(false);  // 60 Hz mains filter (North America)
    max31865_.enableBias(true);
    max31865_.autoConvert(true);

    // The library can't tell whether the chip is there, so read back the
    // configuration we just wrote. With MISO pulled up, a missing board
    // reads 0xFF, which never matches.
    pinMode(MISO, INPUT_PULLUP);
    uint8_t configuration = 0;
    readRegisters(REG_CONFIG, &configuration, 1);
    constexpr uint8_t mask = CONFIG_BIAS | CONFIG_AUTO_CONVERT | CONFIG_3WIRE | CONFIG_FILTER_50HZ;
    constexpr uint8_t expected = CONFIG_BIAS | CONFIG_AUTO_CONVERT | CONFIG_3WIRE;
    return (configuration & mask) == expected;
}

bool TemperatureProbe::read(float& temperatureC) {
    if (simulate_) {
        temperatureC = nextSimulatedTemperature();
        return true;
    }

    uint8_t raw[2] = {0, 0};
    readRegisters(REG_RTD_MSB, raw, 2);

    if (raw[1] & RTD_FAULT_BIT) {
        max31865_.clearFault();
        return false;
    }

    const uint16_t rtd = ((static_cast<uint16_t>(raw[0]) << 8) | raw[1]) >> 1;
    temperatureC = max31865_.calculateTemperature(rtd, config::RTD_NOMINAL_OHMS, config::RTD_REFERENCE_OHMS);

    return temperatureC >= config::TEMPERATURE_MIN_C && temperatureC <= config::TEMPERATURE_MAX_C;
}

float TemperatureProbe::nextSimulatedTemperature() {
    const float temperatureC = simulatedC_;

    simulatedC_ += simulatedRising_ ? config::SIMULATED_STEP_C : -config::SIMULATED_STEP_C;
    if (simulatedC_ >= config::SIMULATED_MAX_C) {
        simulatedC_ = config::SIMULATED_MAX_C;
        simulatedRising_ = false;
    } else if (simulatedC_ <= config::SIMULATED_MIN_C) {
        simulatedC_ = config::SIMULATED_MIN_C;
        simulatedRising_ = true;
    }

    return temperatureC;
}

void TemperatureProbe::readRegisters(uint8_t address, uint8_t* buffer, uint8_t count) {
    SPI.beginTransaction(MAX31865_SPI);
    digitalWrite(csPin_, LOW);
    SPI.transfer(address & 0x7F);  // bit 7 clear = read
    for (uint8_t i = 0; i < count; ++i) {
        buffer[i] = SPI.transfer(0xFF);
    }
    digitalWrite(csPin_, HIGH);
    SPI.endTransaction();
}
