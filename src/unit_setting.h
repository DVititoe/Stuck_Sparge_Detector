/**
 * @file unit_setting.h
 * @brief Temperature unit (degF or degC), saved in EEPROM so it survives a power cycle.
 */
#pragma once

#include <Arduino.h>

/// @brief Unit for the temperature display.
enum class TempUnit : uint8_t {
    Fahrenheit,  ///< Degrees Fahrenheit (the default).
    Celsius,     ///< Degrees Celsius.
};

/// @brief Holds the temperature unit and saves it in EEPROM.
class UnitSetting {
public:
    /**
     * @brief Creates the setting. Doesn't read EEPROM until load().
     * @param eepromAddress EEPROM byte that stores the unit.
     */
    explicit UnitSetting(int eepromAddress);

    /// @brief Loads the saved unit. A blank or invalid EEPROM byte means Fahrenheit.
    void load();

    /**
     * @brief Current unit.
     * @return The unit last loaded or chosen.
     */
    TempUnit unit() const { return unit_; }

    /// @brief Switches between degF and degC and saves the new choice.
    void toggle();

private:
    /// @brief Writes the current unit to EEPROM (only if it changed).
    void save() const;

    const int eepromAddress_;                 ///< EEPROM byte that stores the unit.
    TempUnit unit_ = TempUnit::Fahrenheit;    ///< Current unit.
};
