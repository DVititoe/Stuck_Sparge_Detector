// Hardware watchdog: restarts the Nano if the firmware locks up.
//
// Without it, a lock-up would leave the ARM lamp lit and the siren off, which
// looks the same as a working box.
#pragma once

namespace watchdog {

// Starts the watchdog. Call at the end of setup().
void begin();

// Restarts the countdown. Must be called at least every 2 seconds.
void feed();

}  // namespace watchdog
