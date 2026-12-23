// TaskManagerIO task: shows the PT100 temperature on the 7-segment display, in
// the brewer's chosen unit.
//
// Optional, and separate from the stuck-mash alarm: it never touches the
// siren, ARM lamp or buzzer.
#pragma once

#include <TaskManagerIO.h>

#include "temperature_display.h"
#include "temperature_probe.h"
#include "unit_setting.h"

class TemperatureReadout : public Executable {
public:
    // Stores the probe to read, the display to show it on and the saved
    // degF/degC choice. Doesn't touch the hardware.
    TemperatureReadout(TemperatureProbe& probe, TemperatureDisplay& display, UnitSetting& unitSetting);

    // Starts the display, loads the saved unit and starts the probe. Returns
    // false if no display is fitted; don't schedule the task in that case.
    // With a display but no RTD board, the display shows "----".
    // With simulateTemperature true, the probe gives simulated values and
    // needs no RTD board.
    bool begin(bool simulateTemperature);

    // Runs on each task tick: reads the probe and updates the display.
    void exec() override;

    // Switches between degF and degC, saves the choice and updates the display
    // at once.
    void toggleUnit();

private:
    // Shows the last reading, or "----" if there isn't a valid one.
    void refresh();

    TemperatureProbe& probe_;
    TemperatureDisplay& display_;
    UnitSetting& unitSetting_;
    bool probePresent_ = false;      // The RTD board answered at power-up.
    bool haveReading_ = false;       // lastTemperatureC_ is a valid reading.
    float lastTemperatureC_ = 0.0f;  // Latest temperature, degC.
};
