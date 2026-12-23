// Stuck Sparge Detector: Arduino Nano control box firmware.
//
// Hardware: HW/ARDUINO_UPGRADE.md. All work is done by tasks that
// app::begin() schedules on TaskManagerIO.
#include <Arduino.h>
#include <TaskManagerIO.h>

#include "app.h"

// Arduino setup: initializes the hardware and schedules all tasks.
void setup() {
    app::begin();
}

// Arduino loop: runs whichever scheduled tasks are due.
void loop() {
    taskManager.runLoop();
}
