#include "watchdog.h"

#include <avr/io.h>
#include <avr/wdt.h>

// The watchdog stays on, with its shortest timeout, after it resets the chip.
// Turn it off before the rest of the startup code runs, in case the bootloader
// didn't.
void disableWatchdogAtStartup() __attribute__((naked, used, section(".init3")));
void disableWatchdogAtStartup() {
    MCUSR = 0;
    wdt_disable();
}

void watchdog::begin() {
    wdt_enable(WDTO_2S);
}

void watchdog::feed() {
    wdt_reset();
}
