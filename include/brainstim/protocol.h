#pragma once

#include <string>

namespace brainstim {

enum class StimShape {
    Biphasic,
    BiphasicWithInterphaseDelay,
    Triphasic
};

enum class StimPolarity {
    NegativeFirst,
    PositiveFirst
};

enum class PulseMode {
    SinglePulse,
    PulseTrain
};

enum class TriggerSourceType {
    Manual,
    DigitalIn,
    AnalogIn,
    Threshold
};

enum class ThresholdDirection {
    Above,
    Below
};

struct TriggerRule {
    TriggerSourceType sourceType = TriggerSourceType::Manual;
    int sourceIndex = 0;
    bool edgeTriggered = true;
    bool triggerOnLow = false;
};

struct ThresholdRule {
    bool enabled = false;
    std::string sourceElectrodeId;
    double thresholdMicrovolts = 0.0;
    double hysteresisMicrovolts = 0.0;
    ThresholdDirection direction = ThresholdDirection::Above;
};

struct StimProtocol {
    bool enabled = false;
    StimShape shape = StimShape::Biphasic;
    StimPolarity polarity = StimPolarity::NegativeFirst;

    double firstPhaseDurationUs = 100.0;
    double secondPhaseDurationUs = 100.0;
    double interphaseDelayUs = 0.0;
    double firstPhaseAmplitudeUa = 0.0;
    double secondPhaseAmplitudeUa = 0.0;

    PulseMode pulseMode = PulseMode::SinglePulse;
    int numberOfPulses = 1;
    double postTriggerDelayUs = 0.0;
    double pulseTrainPeriodUs = 10000.0;
    double refractoryPeriodUs = 1000.0;

    bool enableAmpSettle = true;
    bool maintainAmpSettle = false;
    double preStimAmpSettleUs = 0.0;
    double postStimAmpSettleUs = 1000.0;

    bool enableChargeRecovery = false;
    double postStimChargeRecoveryOnUs = 0.0;
    double postStimChargeRecoveryOffUs = 0.0;

    TriggerRule trigger;
    ThresholdRule threshold;
};

std::string toString(StimShape shape);
std::string toString(StimPolarity polarity);
std::string toString(PulseMode mode);

}  // namespace brainstim
