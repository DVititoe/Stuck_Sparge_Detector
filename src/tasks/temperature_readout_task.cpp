#include "temperature_readout_task.h"

TemperatureReadout::TemperatureReadout(TemperatureProbe& probe, TemperatureDisplay& display,
                                       UnitSetting& unitSetting)
    : probe_(probe), display_(display), unitSetting_(unitSetting) {}

bool TemperatureReadout::begin(bool simulateTemperature) {
    if (!display_.begin()) {
        return false;
    }
    unitSetting_.load();
    probePresent_ = probe_.begin(simulateTemperature);
    return true;
}

void TemperatureReadout::exec() {
    haveReading_ = probePresent_ && probe_.read(lastTemperatureC_);
    refresh();
}

void TemperatureReadout::toggleUnit() {
    unitSetting_.toggle();
    refresh();
}

void TemperatureReadout::refresh() {
    if (haveReading_) {
        display_.showTemperature(lastTemperatureC_, unitSetting_.unit());
    } else {
        display_.showFault();
    }
}
