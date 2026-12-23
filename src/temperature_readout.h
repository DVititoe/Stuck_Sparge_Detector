/**
 * @file temperature_readout.h
 * @brief Optional temperature readout: probe, display and unit setting together.
 */
#pragma once

#include <TaskManagerIO.h>

#include "temperature_display.h"
#include "temperature_probe.h"
#include "unit_setting.h"

/**
 * @brief Shows the PT100 reading on the 7-segment display in the chosen unit.
 *
 * Completely separate from the stuck-mash alarm: it never touches the siren,
 * ARM lamp or buzzer. Runs as a TaskManagerIO task about once a second.
 */
class TemperatureReadout : public Executable {
public:
    /**
     * @brief Creates the readout. Doesn't touch the hardware.
     * @param probe       Temperature probe to read.
     * @param display     Display to show the reading on.
     * @param unitSetting Saved degF/degC choice.
     */
    TemperatureReadout(TemperatureProbe& probe, TemperatureDisplay& display, UnitSetting& unitSetting);

    /**
     * @brief Starts the display, loads the unit and starts the probe.
     *
     * If the display is fitted but the RTD board isn't, the display shows `----`.
     * @return false if no display is fitted; the readout should then not be scheduled.
     */
    bool begin();

    /// @brief Task body: reads the probe and updates the display.
    void exec() override;

    /// @brief Switches between degF and degC, saves the choice and updates the display at once.
    void toggleUnit();

private:
    /// @brief Shows the last reading, or `----` if there isn't a valid one.
    void refresh();

    TemperatureProbe& probe_;          ///< Temperature probe.
    TemperatureDisplay& display_;      ///< 7-segment display.
    UnitSetting& unitSetting_;         ///< Saved degF/degC choice.
    bool probePresent_ = false;        ///< RTD board answered at power-up.
    bool haveReading_ = false;         ///< lastTemperatureC_ is a valid reading.
    float lastTemperatureC_ = 0.0f;    ///< Latest temperature, degC.
};
