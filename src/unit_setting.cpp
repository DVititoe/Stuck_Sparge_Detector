/**
 * @file unit_setting.cpp
 * @brief Temperature unit setting implementation.
 */
#include "unit_setting.h"

#include <EEPROM.h>

namespace {
/// @name Stored markers
/// Anything else (such as a fresh 0xFF byte) means the default, Fahrenheit.
/// @{
constexpr uint8_t STORED_FAHRENHEIT = 'F';  ///< EEPROM value for degF.
constexpr uint8_t STORED_CELSIUS = 'C';     ///< EEPROM value for degC.
/// @}
}  // namespace

UnitSetting::UnitSetting(int eepromAddress) : eepromAddress_(eepromAddress) {}

void UnitSetting::load() {
    unit_ = EEPROM.read(eepromAddress_) == STORED_CELSIUS ? TempUnit::Celsius : TempUnit::Fahrenheit;
}

void UnitSetting::toggle() {
    unit_ = unit_ == TempUnit::Fahrenheit ? TempUnit::Celsius : TempUnit::Fahrenheit;
    save();
}

void UnitSetting::save() const {
    // update() only writes when the value changes, which spares EEPROM wear.
    EEPROM.update(eepromAddress_, unit_ == TempUnit::Celsius ? STORED_CELSIUS : STORED_FAHRENHEIT);
}
