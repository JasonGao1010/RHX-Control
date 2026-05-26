#include "brainstim/protocol_validator.h"

#include <cmath>
#include <sstream>

namespace brainstim {

ProtocolValidator::ProtocolValidator(SafetyLimits limits, ValidationMode mode)
    : limits_(limits), mode_(mode)
{
}

ValidationResult ProtocolValidator::validate(const ElectrodeAddress& electrode, const StimProtocol& protocol) const
{
    ValidationResult result;

    if (electrode.row < 0 || electrode.row >= ElectrodeGrid::Rows ||
        electrode.col < 0 || electrode.col >= ElectrodeGrid::Cols) {
        result.errors.push_back("electrode address outside 4x8 grid");
    }
    if (electrode.stream < 0 || electrode.stream >= 8 || electrode.channel < 0 || electrode.channel >= 16) {
        result.errors.push_back("RHS stream/channel outside supported range");
    }

    if (!protocol.enabled) {
        result.warnings.push_back("protocol disabled");
    }

    if (mode_ == ValidationMode::LiveHardware && !limits_.approvedForLiveHardware) {
        result.errors.push_back("live hardware mode requires supervisor-approved safety limits");
    }

    if (protocol.numberOfPulses < 1 || protocol.numberOfPulses > 256) {
        result.errors.push_back("numberOfPulses must be in range 1..256");
    }

    if (protocol.firstPhaseDurationUs < 0.0 || protocol.secondPhaseDurationUs < 0.0 ||
        protocol.interphaseDelayUs < 0.0) {
        result.errors.push_back("phase durations must be non-negative");
    }

    if (protocol.firstPhaseDurationUs > limits_.maxPhaseDurationUs ||
        protocol.secondPhaseDurationUs > limits_.maxPhaseDurationUs) {
        result.errors.push_back("phase duration exceeds configured limit");
    }

    if (protocol.firstPhaseAmplitudeUa < 0.0 || protocol.secondPhaseAmplitudeUa < 0.0) {
        result.errors.push_back("phase amplitudes must be non-negative");
    }

    if (protocol.firstPhaseAmplitudeUa > limits_.maxAmplitudeUa ||
        protocol.secondPhaseAmplitudeUa > limits_.maxAmplitudeUa) {
        result.errors.push_back("phase amplitude exceeds configured limit");
    }

    if (phaseChargeNanoCoulombs(protocol.firstPhaseAmplitudeUa, protocol.firstPhaseDurationUs) >
        limits_.maxChargePerPhaseNanoCoulombs) {
        result.errors.push_back("first phase charge exceeds configured limit");
    }

    if (phaseChargeNanoCoulombs(protocol.secondPhaseAmplitudeUa, protocol.secondPhaseDurationUs) >
        limits_.maxChargePerPhaseNanoCoulombs) {
        result.errors.push_back("second phase charge exceeds configured limit");
    }

    const double pulseDuration = totalPulseDurationUs(protocol);
    if (protocol.pulseMode == PulseMode::PulseTrain) {
        if (protocol.pulseTrainPeriodUs < pulseDuration) {
            result.errors.push_back("pulse train period is shorter than pulse duration");
        }
        if (protocol.pulseTrainPeriodUs > 0.0) {
            const double frequencyHz = 1000000.0 / protocol.pulseTrainPeriodUs;
            if (frequencyHz > limits_.maxPulseTrainFrequencyHz) {
                result.errors.push_back("pulse train frequency exceeds configured limit");
            }
        }
    }

    if (protocol.postStimChargeRecoveryOffUs < protocol.postStimChargeRecoveryOnUs) {
        result.errors.push_back("charge recovery off time is earlier than on time");
    }

    if (protocol.refractoryPeriodUs < protocol.postStimAmpSettleUs) {
        result.errors.push_back("refractory period is shorter than post-stim amp settle");
    }

    if (protocol.refractoryPeriodUs < protocol.postStimChargeRecoveryOffUs) {
        result.errors.push_back("refractory period is shorter than charge recovery off time");
    }

    if (protocol.threshold.enabled && protocol.threshold.sourceElectrodeId.empty()) {
        result.errors.push_back("threshold trigger requires a source electrode id");
    }

    if (protocol.threshold.enabled && protocol.threshold.hysteresisMicrovolts < 0.0) {
        result.errors.push_back("threshold hysteresis must be non-negative");
    }

    switch (protocol.trigger.sourceType) {
    case TriggerSourceType::DigitalIn:
        if (protocol.trigger.sourceIndex < 0 || protocol.trigger.sourceIndex >= 16) {
            result.errors.push_back("digital trigger source index must be in range 0..15");
        }
        break;
    case TriggerSourceType::AnalogIn:
        if (protocol.trigger.sourceIndex < 0 || protocol.trigger.sourceIndex >= 8) {
            result.errors.push_back("analog trigger source index must be in range 0..7");
        }
        break;
    case TriggerSourceType::Manual:
    case TriggerSourceType::Threshold:
        break;
    }

    if (mode_ == ValidationMode::Simulation) {
        result.warnings.push_back("simulation mode does not prove hardware safety");
    }

    return result;
}

double ProtocolValidator::totalPulseDurationUs(const StimProtocol& protocol) const
{
    switch (protocol.shape) {
    case StimShape::Biphasic:
        return protocol.firstPhaseDurationUs + protocol.secondPhaseDurationUs;
    case StimShape::BiphasicWithInterphaseDelay:
        return protocol.firstPhaseDurationUs + protocol.interphaseDelayUs + protocol.secondPhaseDurationUs;
    case StimShape::Triphasic:
        return 2.0 * protocol.firstPhaseDurationUs + protocol.secondPhaseDurationUs;
    }
    return 0.0;
}

double ProtocolValidator::phaseChargeNanoCoulombs(double microamps, double microseconds) const
{
    return microamps * microseconds / 1000.0;
}

}  // namespace brainstim
