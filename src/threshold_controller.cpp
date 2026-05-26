#include "brainstim/threshold_controller.h"

#include <stdexcept>

namespace brainstim {

ThresholdController::ThresholdController(std::vector<CompiledStimPlan> plans)
{
    for (const auto& plan : plans) {
        plans_[plan.electrode.id] = plan;
        active_[plan.electrode.id] = false;

        const auto& threshold = plan.protocol.threshold;
        const std::string sourceId =
            threshold.enabled && !threshold.sourceElectrodeId.empty()
                ? threshold.sourceElectrodeId
                : plan.electrode.id;
        targetIdsBySource_[sourceId].push_back(plan.electrode.id);
    }
}

std::vector<ThresholdDecision> ThresholdController::update(
    const std::vector<ThresholdSample>& samples,
    MockBackend& backend)
{
    std::vector<ThresholdDecision> decisions;
    for (const auto& sample : samples) {
        auto sourceIt = targetIdsBySource_.find(sample.electrodeId);
        if (sourceIt == targetIdsBySource_.end()) continue;

        for (const auto& targetId : sourceIt->second) {
            auto planIt = plans_.find(targetId);
            if (planIt == plans_.end()) continue;

            const bool wasActive = active_[targetId];
            const bool nowActive = shouldActivate(planIt->second, sample.valueMicrovolts, wasActive);

            if (nowActive && !wasActive) {
                backend.triggerOn(targetId);
            } else if (!nowActive && wasActive) {
                backend.triggerOff(targetId);
            }

            active_[targetId] = nowActive;
            decisions.push_back(ThresholdDecision{targetId, nowActive});
        }
    }
    return decisions;
}

bool ThresholdController::active(const std::string& electrodeId) const
{
    auto it = active_.find(electrodeId);
    if (it == active_.end()) {
        throw std::out_of_range("unknown electrode id: " + electrodeId);
    }
    return it->second;
}

bool ThresholdController::shouldActivate(
    const CompiledStimPlan& plan,
    double value,
    bool currentlyActive) const
{
    const auto& rule = plan.protocol.threshold;
    if (!plan.protocol.enabled || !rule.enabled) return false;

    if (rule.direction == ThresholdDirection::Above) {
        if (currentlyActive) {
            return value >= rule.thresholdMicrovolts - rule.hysteresisMicrovolts;
        }
        return value >= rule.thresholdMicrovolts;
    }

    if (currentlyActive) {
        return value <= rule.thresholdMicrovolts + rule.hysteresisMicrovolts;
    }
    return value <= rule.thresholdMicrovolts;
}

}  // namespace brainstim
