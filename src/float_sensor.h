// Float probe input: classifies the A0 voltage into one of three states.
#pragma once

#include <Arduino.h>
#include <TaskManagerIO.h>

enum class ProbeState : uint8_t {
    Disconnected,  // probe unplugged, or wiring open on the box side of the EOL resistor
    Dry,           // float down, switch closed
    HighWater,     // float lifted (or a break between the plug and the float)
};

// Samples the float probe on each exec() and keeps the latest state.
class FloatSensor : public Executable {
public:
    explicit FloatSensor(uint8_t pin);

    // Takes a first reading so state() is valid before the first task runs.
    void begin();

    // Task body: read A0 and update the state.
    void exec() override;

    ProbeState state() const { return state_; }
    bool isConnected() const { return state_ != ProbeState::Disconnected; }

private:
    uint16_t readAverage() const;
    void classify(uint16_t reading);

    const uint8_t pin_;
    ProbeState state_ = ProbeState::Disconnected;
};
