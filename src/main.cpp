/**
 * @file main.cpp
 * @brief Stuck Sparge Detector: Arduino Nano control box firmware entry point.
 *
 * Hardware: HW/ARDUINO_UPGRADE.md. All work is done by tasks that
 * app::begin() schedules on TaskManagerIO.
 */
#include <Arduino.h>
#include <TaskManagerIO.h>

#include "app.h"

/// @brief Arduino setup: initializes the hardware and schedules all tasks.
void setup() {
    app::begin();
}

/// @brief Arduino loop: runs whichever scheduled tasks are due.
void loop() {
    taskManager.runLoop();
}
