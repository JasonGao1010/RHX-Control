#include "brainstim/protocol_compiler.h"

#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace brainstim {

ProtocolCompiler::ProtocolCompiler(CompilerConfig config) : config_(config)
{
    if (config_.sampleRateHz <= 0.0) {
        throw std::invalid_argument("sampleRateHz must be positive");
    }
    if (config_.stimStepSizeUa <= 0.0) {
        throw std::invalid_argument("stimStepSizeUa must be positive");
    }
}

CompiledStimPlan ProtocolCompiler::compile(const ElectrodeAddress& electrode, const StimProtocol& protocol) const
{
    CompiledStimPlan plan;
    plan.electrode = electrode;
    plan.protocol = protocol;

    const int postTriggerDelay = ticks(protocol.postTriggerDelayUs);
    const int firstPhaseDuration = ticks(protocol.firstPhaseDurationUs);
    const int secondPhaseDuration = ticks(protocol.secondPhaseDurationUs);
    const int interphaseDelay = ticks(protocol.interphaseDelayUs);
    const int refractoryPeriod = ticks(protocol.refractoryPeriodUs);
    const int pulseTrainPeriod = ticks(protocol.pulseTrainPeriodUs);
    const int preStimAmpSettle = ticks(protocol.preStimAmpSettleUs);
    const int postStimAmpSettle = ticks(protocol.postStimAmpSettleUs);
    const int postStimChargeRecoveryOn = ticks(protocol.postStimChargeRecoveryOnUs);
    const int postStimChargeRecoveryOff = ticks(protocol.postStimChargeRecoveryOffUs);

    switch (protocol.shape) {
    case StimShape::Biphasic:
        plan.eventStartStim = postTriggerDelay;
        plan.eventStimPhase2 = plan.eventStartStim + firstPhaseDuration;
        plan.eventStimPhase3 = Never;
        plan.eventEndStim = plan.eventStimPhase2 + secondPhaseDuration;
        plan.eventEnd = plan.eventEndStim + refractoryPeriod;
        break;
    case StimShape::BiphasicWithInterphaseDelay:
        plan.eventStartStim = postTriggerDelay;
        plan.eventStimPhase2 = plan.eventStartStim + firstPhaseDuration;
        plan.eventStimPhase3 = plan.eventStimPhase2 + interphaseDelay;
        plan.eventEndStim = plan.eventStimPhase3 + secondPhaseDuration;
        plan.eventEnd = plan.eventEndStim + refractoryPeriod;
        break;
    case StimShape::Triphasic:
        plan.eventStartStim = postTriggerDelay;
        plan.eventStimPhase2 = plan.eventStartStim + firstPhaseDuration;
        plan.eventStimPhase3 = plan.eventStimPhase2 + secondPhaseDuration;
        plan.eventEndStim = plan.eventStimPhase3 + firstPhaseDuration;
        plan.eventEnd = plan.eventEndStim + refractoryPeriod;
        break;
    }

    if (protocol.pulseMode == PulseMode::PulseTrain) {
        plan.eventRepeatStim = plan.eventStartStim + pulseTrainPeriod;
    }

    if (protocol.enableAmpSettle) {
        plan.eventAmpSettleOn = std::max(0, plan.eventStartStim - preStimAmpSettle);
        plan.eventAmpSettleOff = plan.eventEndStim + postStimAmpSettle;
        if (!protocol.maintainAmpSettle && plan.eventRepeatStim != Never) {
            plan.eventAmpSettleOnRepeat = std::max(0, plan.eventRepeatStim - preStimAmpSettle);
            plan.eventAmpSettleOffRepeat = plan.eventAmpSettleOff;
        }
    }

    if (protocol.enableChargeRecovery) {
        plan.eventChargeRecoveryOn = plan.eventEndStim + postStimChargeRecoveryOn;
        plan.eventChargeRecoveryOff = plan.eventEndStim + postStimChargeRecoveryOff;
    }

    const int firstMagnitude = magnitudeSteps(protocol.firstPhaseAmplitudeUa);
    const int secondMagnitude = magnitudeSteps(protocol.secondPhaseAmplitudeUa);
    if (protocol.polarity == StimPolarity::PositiveFirst) {
        plan.positiveMagnitudeSteps = firstMagnitude;
        plan.negativeMagnitudeSteps = secondMagnitude;
    } else {
        plan.negativeMagnitudeSteps = firstMagnitude;
        plan.positiveMagnitudeSteps = secondMagnitude;
    }

    return plan;
}

int ProtocolCompiler::ticks(double microseconds) const
{
    const double timestepUs = 1000000.0 / config_.sampleRateHz;
    return static_cast<int>(std::llround(microseconds / timestepUs));
}

int ProtocolCompiler::magnitudeSteps(double microamps) const
{
    return static_cast<int>(std::llround(microamps / config_.stimStepSizeUa));
}

}  // namespace brainstim
