// Application setup: creates every module and schedules the tasks.
#pragma once

namespace app {

// Initializes the hardware and schedules all tasks on TaskManagerIO.
// Call once from setup(). With simulateTemperature true, the temperature
// readout shows simulated values instead of reading the RTD.
void begin(bool simulateTemperature);

}  // namespace app
