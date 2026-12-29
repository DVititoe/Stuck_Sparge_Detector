#include "temperature_readout_task.h"

#include "config.h"

TemperatureReadout::TemperatureReadout(TemperatureProbe& probe, TemperatureDisplay& display,
                                       UnitJumper& unitJumper, TemperatureOffset& offset)
    : probe_(probe), display_(display), unitJumper_(unitJumper), offset_(offset) {}

bool TemperatureReadout::begin(bool simulateTemperature) {
    if (!display_.begin()) {
        return false;
    }
    unitJumper_.begin();
    offset_.load();
    probePresent_ = probe_.begin(simulateTemperature);
    return true;
}

void TemperatureReadout::exec() {
    haveReading_ = probePresent_ && probe_.read(lastTemperatureC_);
    refresh();
}

void TemperatureReadout::pressOffset(bool up) {
    if (inOffsetSetup_) {
        offset_.step(up, unitJumper_.unit());
    }
    inOffsetSetup_ = true;
    offsetPressedAtMs_ = millis();
    refresh();
}

void TemperatureReadout::endOffsetSetupIfDue() {
    if (inOffsetSetup_ && millis() - offsetPressedAtMs_ >= config::OFFSET_SETUP_MS) {
        inOffsetSetup_ = false;
        refresh();
    }
}

void TemperatureReadout::refresh() {
    if (inOffsetSetup_) {
        display_.showOffset(offset_.steps(unitJumper_.unit()), unitJumper_.unit());
    } else if (haveReading_) {
        display_.showTemperature(lastTemperatureC_ + offset_.celsius(), unitJumper_.unit());
    } else {
        display_.showFault();
    }
}
