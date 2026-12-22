/**
 * @file app.h
 * @brief Application wiring: creates every module and schedules its task.
 */
#pragma once

/// @brief Application setup.
namespace app {

/**
 * @brief Initializes the hardware and schedules all tasks on TaskManagerIO.
 *
 * Call once from setup().
 */
void begin();

}  // namespace app
