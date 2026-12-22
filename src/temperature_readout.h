// Optional temperature readout: shows the PT100 reading on the 7-segment
// display in the unit chosen with the display button. Completely separate
// from the stuck-mash alarm: it never touches the siren or status light.
#pragma once

#include <TaskManagerIO.h>

#include "temperature_display.h"
#include "temperature_probe.h"
#include "unit_setting.h"

class TemperatureReadout : public Executable {
public:
    TemperatureReadout(TemperatureProbe& probe, TemperatureDisplay& display, UnitSetting& unitSetting);

    // Returns false if no display is fitted, in which case the readout
    // should not be scheduled. If the display is fitted but the RTD board
    // isn't, the display shows "----".
    bool begin();

    // Task body: read the probe and update the display. Run about once a second.
    void exec() override;

    // Switches between degF and degC, saves the choice and updates the display at once.
    void toggleUnit();

private:
    void refresh();

    TemperatureProbe& probe_;
    TemperatureDisplay& display_;
    UnitSetting& unitSetting_;
    bool probePresent_ = false;
    bool haveReading_ = false;
    float lastTemperatureC_ = 0.0f;
};
