// Stuck Sparge Detector: Arduino Nano control box firmware.
// Hardware: HW/ARDUINO_UPGRADE.md. All work is done by tasks that app::begin()
// schedules on TaskManagerIO.
#include <Arduino.h>
#include <TaskManagerIO.h>

#include "app.h"

void setup() {
    app::begin();
}

void loop() {
    taskManager.runLoop();
}
