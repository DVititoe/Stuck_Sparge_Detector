// Application wiring: creates every module and schedules its task.
#pragma once

namespace app {

// Initializes the hardware and schedules all tasks on TaskManagerIO.
// Call once from setup().
void begin();

}  // namespace app
