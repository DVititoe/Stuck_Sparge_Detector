// Stuck Sparge Detector: Arduino Nano control box firmware.
//
// Hardware: HW/ARDUINO_UPGRADE.md. All work is done by tasks that
// app::begin() schedules on TaskManagerIO.
#include <Arduino.h>
#include <TaskManagerIO.h>

#include "app.h"

// Temperature simulation, for testing the software without the RTD connected.
//   true:  the display shows made-up temperatures that ramp up and down. The
//          RTD board is never accessed. Set the range in config.h.
//   false: the display shows the real PT100 temperature.
// Set to false before using the box to brew.
constexpr bool SIMULATE_TEMPERATURE = true;

// Arduino setup: initializes the hardware and schedules all tasks.
void setup() {
    app::begin(SIMULATE_TEMPERATURE);
}

// Arduino loop: runs whichever scheduled tasks are due.
void loop() {
    taskManager.runLoop();
}
