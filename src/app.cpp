#include "app.h"

#include <TaskManagerIO.h>

#include "config.h"
#include "pins.h"
#include "temperature_display.h"
#include "temperature_probe.h"
#include "unit_setting.h"
#include "watchdog.h"

#include "tasks/arm_lamp_task.h"
#include "tasks/button_task.h"
#include "tasks/float_sensor_task.h"
#include "tasks/probe_buzzer_task.h"
#include "tasks/siren_alarm_task.h"
#include "tasks/temperature_readout_task.h"

namespace {

// Stuck-mash alarm
FloatSensor floatSensor(pins::FLOAT_SENSOR);                        // Float probe input.
SirenAlarm sirenAlarm(floatSensor, pins::SIREN);                    // Siren with on/off delays.
ArmLamp armLamp(floatSensor, pins::ARM_LAMP);                       // ARM switch lamp: probe connected.
ProbeBuzzer probeBuzzer(floatSensor, pins::BUZZER);                 // Board buzzer: probe unplugged.

// Optional temperature readout
TemperatureProbe temperatureProbe(pins::RTD_CS);                    // PT100 via MAX31865.
TemperatureDisplay temperatureDisplay(config::DISPLAY_I2C_ADDRESS); // 7-segment display.
UnitSetting unitSetting(config::EEPROM_UNIT_ADDRESS);               // Saved degF/degC choice.
TemperatureReadout temperatureReadout(temperatureProbe, temperatureDisplay, unitSetting);  // Ties them together.

// Units select button handler: switches between degF and degC.
void onUnitsSelectPressed() {
    temperatureReadout.toggleUnit();
}

Button unitsSelectButton(pins::UNITS_SELECT_BUTTON, onUnitsSelectPressed);  // Units select button.

}  // namespace

void app::begin(bool simulateTemperature) {
    // The alarm comes first, so the siren output is driven low straight away.
    sirenAlarm.begin();
    armLamp.begin();
    probeBuzzer.begin();
    floatSensor.begin();

    taskManager.scheduleFixedRate(config::FLOAT_SAMPLE_PERIOD_MS, &floatSensor);
    taskManager.scheduleFixedRate(config::ALARM_UPDATE_PERIOD_MS, &sirenAlarm);
    taskManager.scheduleFixedRate(config::ARM_LAMP_PERIOD_MS, &armLamp);
    taskManager.scheduleFixedRate(config::BUZZER_BEEP_PERIOD_MS, &probeBuzzer);

    // The temperature readout is optional. Without a display, none of its
    // tasks run and the alarm works exactly the same.
    if (temperatureReadout.begin(simulateTemperature)) {
        unitsSelectButton.begin();
        taskManager.scheduleFixedRate(config::BUTTON_POLL_PERIOD_MS, &unitsSelectButton);
        taskManager.scheduleFixedRate(config::TEMPERATURE_UPDATE_PERIOD_MS, &temperatureReadout);
    }

    // Last, so that slow setup can't trip it.
    watchdog::begin();
}
