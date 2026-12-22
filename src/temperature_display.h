/**
 * @file temperature_display.h
 * @brief 4-digit 7-segment temperature display (Adafruit HT16K33 I2C backpack).
 */
#pragma once

#include <Adafruit_LEDBackpack.h>
#include <Arduino.h>

#include "unit_setting.h"

/**
 * @brief Formats temperatures on the 7-segment display.
 *
 * Layout: three characters for the number, then the unit letter.
 *
 * | Case                     | Examples                    |
 * | :----------------------- | :-------------------------- |
 * | degF: whole degrees      | `152F`, ` 32F`, ` -4F`      |
 * | degC: one decimal place  | `66.7C`, ` 0.0C`, `-5.3C`   |
 * | degC: whole if too wide  | `100C`, `-12C`              |
 * | Fault or out of range    | `----`                      |
 */
class TemperatureDisplay {
public:
    /**
     * @brief Creates the display. Doesn't touch the hardware.
     * @param i2cAddress HT16K33 I2C address.
     */
    explicit TemperatureDisplay(uint8_t i2cAddress);

    /**
     * @brief Starts I2C, checks for the display and shows `----`.
     * @return false if no display answers at the I2C address.
     */
    bool begin();

    /**
     * @brief Shows a temperature.
     * @param temperatureC Temperature in degC.
     * @param unit         Unit to show it in.
     */
    void showTemperature(float temperatureC, TempUnit unit);

    /// @brief Shows `----` (no probe, probe fault or out of range).
    void showFault();

private:
    /**
     * @brief Shows a whole number in the three number positions.
     * @param value        -99 to 999; anything else shows `----`.
     * @param unitSegments Raw segment pattern for the unit letter.
     */
    void showWhole(long value, uint8_t unitSegments);

    /**
     * @brief Shows a number with one decimal place.
     * @param tenths       Value in tenths, -99 to 999 (-9.9 to 99.9);
     *                     anything else falls back to whole degrees.
     * @param unitSegments Raw segment pattern for the unit letter.
     */
    void showTenths(long tenths, uint8_t unitSegments);

    /**
     * @brief Writes the unit letter and sends the buffer to the display.
     * @param unitSegments Raw segment pattern for the unit letter.
     */
    void writeUnit(uint8_t unitSegments);

    const uint8_t i2cAddress_;      ///< HT16K33 I2C address.
    Adafruit_7segment display_;     ///< Library driver.
};
