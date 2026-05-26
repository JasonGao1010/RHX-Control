#include "brainstim/closed_loop_controller.h"

#include <algorithm>
#include <stdexcept>
#include <utility>

namespace brainstim {

ClosedLoopController::ClosedLoopController(SpatialHotspotAnalyzer analyzer, ClosedLoopConfig config)
    : analyzer_(std::move(analyzer)), config_(config)
{
    if (config_.quietStableSeconds < 0.0 || config_.stimOnSeconds <= 0.0 || config_.stimOffSeconds <= 0.0) {
        throw std::invalid_argument("invalid closed-loop timing config");
    }
}

ClosedLoopDecision ClosedLoopController::update(
    double timeSeconds,
    const HotspotRegion& detectedRegion,
    const std::vector<BandPowerSample>& samples)
{
    ClosedLoopDecision decision;

    if (detectedRegion.detected) {
        const bool sameRegion = trackedRegion_.detected &&
            trackedRegion_.row == detectedRegion.row &&
            trackedRegion_.col == detectedRegion.col;
        if (!sameRegion) {
            trackRegion(detectedRegion, timeSeconds, decision);
        }
    }

    if (!trackedRegion_.detected) {
        decision.state = state_;
        return decision;
    }

    if (analyzer_.coreAboveStopThreshold(trackedRegion_, samples)) {
        stopAll(decision);
        quietSinceSeconds_ = -1.0;
        state_ = ClosedLoopState::Monitoring;
        stateSinceSeconds_ = timeSeconds;
        decision.safetyStop = true;
        decision.state = state_;
        return decision;
    }

    decision.quiet = analyzer_.quiet(trackedRegion_, samples);
    if (!decision.quiet) {
        quietSinceSeconds_ = -1.0;
    } else if (quietSinceSeconds_ < 0.0) {
        quietSinceSeconds_ = timeSeconds;
    }

    if (state_ == ClosedLoopState::Monitoring &&
        quietSinceSeconds_ >= 0.0 &&
        timeSeconds - quietSinceSeconds_ >= config_.quietStableSeconds) {
        enterStimOn(timeSeconds, decision);
    } else if (state_ == ClosedLoopState::StimOn &&
        timeSeconds - stateSinceSeconds_ >= config_.stimOnSeconds) {
        enterStimOff(timeSeconds, decision);
    } else if (state_ == ClosedLoopState::StimOff &&
        timeSeconds - stateSinceSeconds_ >= config_.stimOffSeconds) {
        enterStimOn(timeSeconds, decision);
    }

    decision.state = state_;
    return decision;
}

void ClosedLoopController::trackRegion(
    const HotspotRegion& region,
    double timeSeconds,
    ClosedLoopDecision& decision)
{
    stopAll(decision);
    trackedRegion_ = region;
    quietSinceSeconds_ = -1.0;
    state_ = ClosedLoopState::Monitoring;
    stateSinceSeconds_ = timeSeconds;
    decision.regionChanged = true;
}

void ClosedLoopController::enterStimOn(double timeSeconds, ClosedLoopDecision& decision)
{
    activeTargets_.clear();
    for (const auto& electrodeId : trackedRegion_.coreIds) {
        activeTargets_.push_back(StimTarget{electrodeId, "A"});
    }
    for (const auto& electrodeId : trackedRegion_.subcoreIds) {
        activeTargets_.push_back(StimTarget{electrodeId, "B"});
    }

    decision.startTargets = activeTargets_;
    state_ = ClosedLoopState::StimOn;
    stateSinceSeconds_ = timeSeconds;
}

void ClosedLoopController::enterStimOff(double timeSeconds, ClosedLoopDecision& decision)
{
    stopAll(decision);
    state_ = ClosedLoopState::StimOff;
    stateSinceSeconds_ = timeSeconds;
}

void ClosedLoopController::stopAll(ClosedLoopDecision& decision)
{
    for (const auto& target : activeTargets_) {
        decision.stopTargets.push_back(target.electrodeId);
    }
    activeTargets_.clear();
}

const char* toString(ClosedLoopState state)
{
    switch (state) {
    case ClosedLoopState::Monitoring:
        return "Monitoring";
    case ClosedLoopState::StimOn:
        return "StimOn";
    case ClosedLoopState::StimOff:
        return "StimOff";
    }
    return "Unknown";
}

}  // namespace brainstim
