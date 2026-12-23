// TaskManagerIO task: reads the float probe on A0 and works out whether it is
// dry, in high water or disconnected.
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

enum class ProbeState : uint8_t {
    Disconnected,  // Probe unplugged, or wiring open on the box side of the EOL resistor.
    Dry,           // Float down, switch closed.
    HighWater,     // Float lifted, or a break between the plug and the float.
};

class FloatSensor : public Executable {
public:
    // Stores the analog input pin. Doesn't touch the hardware.
    explicit FloatSensor(uint8_t pin);

    // Sets up the pin and takes a first reading, so state() is valid before
    // the first task runs.
    void begin();

    // Runs on each task tick: reads A0 and updates the state.
    void exec() override;

    // Returns the probe state from the most recent reading.
    ProbeState state() const { return state_; }

    // Returns true if the probe is plugged in (dry or high water).
    bool isConnected() const { return state_ != ProbeState::Disconnected; }

private:
    // Reads A0 several times and returns the average, 0-1023.
    uint16_t readAverage() const;

    // Updates the state from an averaged reading, using the ADC ranges in
    // config.h. A reading between ranges keeps the previous state, which
    // stops the state from flickering.
    void classify(uint16_t reading);

    const uint8_t pin_;
    ProbeState state_ = ProbeState::Disconnected;
};
