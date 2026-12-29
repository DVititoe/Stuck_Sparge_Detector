// TaskManagerIO task: shows the PT100 temperature on the 7-segment display, in
// the unit set by the units jumper and with the brewer's offset added.
//
// The offset rocker puts the display in setup mode: it shows the offset
// instead of the temperature until the rocker has been left alone for
// config::OFFSET_SETUP_MS.
//
// Optional, and separate from the stuck-mash alarm: it never touches the
// siren, ARM lamp or buzzer.
#pragma once

#include <TaskManagerIO.h>

#include "temperature_display.h"
#include "temperature_offset.h"
#include "temperature_probe.h"
#include "unit_jumper.h"

class TemperatureReadout : public Executable {
public:
    // Stores the probe to read, the display to show it on, the units
    // jumper and the saved offset. Doesn't touch the hardware.
    TemperatureReadout(TemperatureProbe& probe, TemperatureDisplay& display, UnitJumper& unitJumper,
                       TemperatureOffset& offset);

    // Starts the display, reads the units jumper, loads the saved offset and
    // starts the probe.
    // Returns false if no display is fitted; don't schedule the task in that case.
    // With a display but no RTD board, the display shows "----".
    // With simulateTemperature true, the probe gives simulated values and
    // needs no RTD board.
    bool begin(bool simulateTemperature);

    // Runs on each task tick: reads the probe and updates the display.
    void exec() override;

    // Handles one press of the offset rocker. The first press only enters
    // setup mode; each one after that changes the offset by one step. Every
    // press restarts the setup time.
    void pressOffset(bool up);

    // Leaves setup mode once its time is up. Call often.
    void endOffsetSetupIfDue();

private:
    // Shows the offset in setup mode. Otherwise shows the last reading with the
    // offset added, or "----" if there isn't a valid one.
    void refresh();

    TemperatureProbe& probe_;
    TemperatureDisplay& display_;
    UnitJumper& unitJumper_;
    TemperatureOffset& offset_;
    bool probePresent_ = false;      // The RTD board answered at power-up.
    bool haveReading_ = false;       // lastTemperatureC_ is a valid reading.
    float lastTemperatureC_ = 0.0f;  // Latest temperature, degC, without the offset.
    bool inOffsetSetup_ = false;     // The display shows the offset.
    uint32_t offsetPressedAtMs_ = 0; // millis() at the last rocker press.
};
